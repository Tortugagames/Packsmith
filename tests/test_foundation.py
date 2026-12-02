import json, os, tempfile, unittest, uuid, subprocess, sys
from pathlib import Path
from unittest.mock import patch
from packsmith import credentials as c, updater as u
from packsmith.usage import Usage, number
from packsmith.services import Assistant, SafeRedirect
from test_updates import bundle

class CredentialTests(unittest.TestCase):
    def test_scope_and_url(self):
        a='https://api.openai.com/v1';b='https://example.test/v1'
        self.assertEqual(c.target(a),c.target(a+'/'));self.assertNotEqual(c.target(a),c.target(b));self.assertNotEqual(c.target(a),c.target(a,'curseforge'))
        for bad in ('http://remote.test/v1','https://user:pass@example.test','https://a.test?q=secret','https://a.test#frag','file:///etc/passwd','https://foo.test\\evil'):
            with self.subTest(bad=bad),self.assertRaises(ValueError):c.api_base(bad)
        self.assertEqual(c.api_base('http://127.0.0.1:1234/v1'),'http://127.0.0.1:1234/v1')
    def test_scrub_and_block_prompt(self):
        self.assertEqual(c.scrub('test SECRET','SECRET'),'test [API-Schlüssel entfernt]')
        self.assertNotIn('sk-testabcdefghijkl',c.scrub('sk-testabcdefghijkl'))
        a=Assistant(None,None,'https://api.example.test/v1','SECRET','test')
        with patch('packsmith.services.api') as api,self.assertRaises(ValueError):a.ask('my SECRET');api.assert_not_called()
    def test_cross_origin_redirect(self):
        import urllib.request
        req=urllib.request.Request('https://api.openai.com/v1/models',headers={'Authorization':'Bearer demo'})
        with self.assertRaises(ValueError):SafeRedirect().redirect_request(req,None,302,'',{},'https://example.test/other')
    @unittest.skipUnless(os.name=='nt','Windows Credential Manager benötigt Windows')
    def test_native_credential_roundtrip(self):
        base='https://packsmith-test-'+uuid.uuid4().hex+'.invalid/v1'; other=base+'/other'; key='dummy-'+uuid.uuid4().hex
        try:
            c.write(base,key);self.assertEqual(c.read(base),key);self.assertEqual(c.read(other),'');c.write(base,key+'-new');self.assertEqual(c.read(base),key+'-new')
            c.delete(base);self.assertEqual(c.read(base),'')
        finally:c.delete(base)
    @unittest.skipIf(os.name=='nt','Nicht-Windows-Fallback')
    def test_no_plaintext_fallback(self):
        self.assertEqual(c.read('https://example.test'),'')
        with self.assertRaises(RuntimeError):c.write('https://example.test','test')

class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.p=Path(self.temp.name)/'usage.json'
    def usage(self,*args,**kwargs):return Usage('https://a.test','model',*args,path=self.p,**kwargs)
    def test_persistence_limit(self):
        x=self.usage(1,1,2); x.before(); x.record({'usage':{'prompt_tokens':500000,'completion_tokens':250000}});self.assertEqual(x.row['usd'],1)
        y=self.usage(1,1,2);self.assertEqual(y.row['usd'],1)
        with self.assertRaises(ValueError):y.before()
    def test_retroactive_prices_and_forecast(self):
        x=self.usage();x.record({'usage':{'prompt_tokens':10000,'completion_tokens':10000}});self.assertEqual(x.row['unknown'],1)
        y=self.usage(.05,1,2);self.assertAlmostEqual(y.row['usd'],.03);self.assertEqual(y.row['unknown'],0);y.before()
        with self.assertRaises(ValueError):y.before({'text':'a'*50000})
    def test_missing_usage(self):
        x=self.usage(5,1,2);x.record({})
        with self.assertRaises(ValueError):x.before()
    def test_invalid_budget(self):
        for val in ('nan','inf','-1'):
            with self.assertRaises(ValueError):number(val)
    def test_model_tool_calls_recorded(self):
        x=self.usage(5,1,2); a=Assistant(None,None,'https://a.test','SECRET','model',usage=x)
        resp={'choices':[{'message':{'content':'Hello SECRET'}}],'usage':{'prompt_tokens':20,'completion_tokens':10}}
        with patch('packsmith.services.api',return_value=resp):self.assertNotIn('SECRET',a.ask('hello'))
        self.assertEqual(x.row['requests'],1);self.assertEqual(x.row['input'],20)
    def test_failed_call_unknown(self):
        x=self.usage(5,1,2);a=Assistant(None,None,'https://a.test','SECRET','model',usage=x)
        with patch('packsmith.services.api',side_effect=TimeoutError),self.assertRaises(TimeoutError):a.ask('hello')
        self.assertEqual(x.row['unknown'],1)

class UpdateFoundationTests(unittest.TestCase):
    def test_lock(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'app.lock'
            with u.app_lock(path):
                with self.assertRaises(RuntimeError):
                    with u.app_lock(path):pass
            with u.app_lock(path):pass
    def test_failed_smoke_rolls_back(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'app';root.mkdir();(root/'Packsmith.py').write_text('old');(root/'personal.txt').write_text('private')
            def broken(_):raise RuntimeError('broken')
            with self.assertRaises(RuntimeError):u.install(root,bundle('1.3.0'),'1.2.0','1.3.0',Path(d)/'backup',validate=broken)
            self.assertEqual((root/'Packsmith.py').read_text(),'old');self.assertEqual((root/'personal.txt').read_text(),'private');self.assertFalse((root/u.MANIFEST).exists())
    def test_real_distribution_upgrade(self):
        from packsmith import __version__ as v
        source=Path(__file__).resolve().parents[1]
        subprocess.run([sys.executable,str(source/'build_release.py')],cwd=source,check=True,capture_output=True)
        data=(source/'dist'/f'Packsmith-{v}.zip').read_bytes()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'app';root.mkdir();(root/'Packsmith.py').write_text('old');(root/'chats').mkdir();(root/'chats'/'test.json').write_text('personal');(root/'saves').mkdir();(root/'saves'/'world').write_text('world')
            u.install(root,data,'1.1.1',v,Path(d)/'backup',validate=u.smoke)
            self.assertEqual((root/'chats'/'test.json').read_text(),'personal');self.assertEqual((root/'saves'/'world').read_text(),'world');self.assertTrue((root/'packsmith'/'credentials.py').exists())
            self.assertEqual(json.loads((root/u.MANIFEST).read_text())['version'],v)
