import io, json, hashlib, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch
from packsmith.core import Workspace, inventory, diagnose, detect, log_report, redact
from packsmith.services import Catalog, Assistant
from packsmith.chatgpt import Session, DIRECT

def mod_bytes(mid='example',dep=None):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        z.writestr('fabric.mod.json',json.dumps({'id':mid,'version':'1.0','depends':{dep:'*'} if dep else {}}))
    return buf.getvalue()

class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.base=Path(self.tmp.name); self.root=self.base/'instance'; self.root.mkdir(); (self.root/'config').mkdir(); (self.root/'mods').mkdir(); self.w=Workspace(self.root,self.base/'backup'); self.p=self.root/'config/settings.json'; self.p.write_text('{"a":1}')

class LocalTests(Fixture):
    def test_apply_and_restore(self):
        self.w.stage_text('config/settings.json','{"a":2}'); self.w.stage_text('kubejs/server_scripts/test.js','// new'); self.assertIn('+{"a":2}',self.w.preview()); self.assertEqual(self.p.read_text(),'{"a":1}'); ident=self.w.apply(); self.assertEqual(self.p.read_text(),'{"a":2}'); self.assertTrue((self.root/'kubejs/server_scripts/test.js').exists()); self.w.restore(ident); self.assertEqual(self.p.read_text(),'{"a":1}'); self.assertFalse((self.root/'kubejs/server_scripts/test.js').exists())
    def test_invalid_path(self):
        for p in ('../outside.json','saves/world/test.json','config/../outside.json','C:/secret.json','config/NUL.json','config/.hidden.json'):
            with self.subTest(p=p), self.assertRaises(ValueError): self.w.stage_text(p,'{}')
    def test_symlink(self):
        outside=self.base/'out'; outside.mkdir()
        try:(self.root/'config/link').symlink_to(outside,target_is_directory=True)
        except OSError as e:self.skipTest('Symlink nicht verfügbar: '+str(e))
        with self.assertRaises(ValueError): self.w.stage_text('config/link/x.json','{}')
    def test_json_validation(self):
        with self.assertRaises(ValueError): self.w.stage_text('config/settings.json','{')
    def test_concurrent_edit(self):
        self.w.stage_text('config/settings.json','{"a":2}'); self.p.write_text('{"external":true}')
        with self.assertRaises(ValueError): self.w.apply()
        self.assertIn('external',self.p.read_text())
    def test_restore_refuses_overwrite(self):
        self.w.stage_text('config/settings.json','{"a":2}'); ident=self.w.apply(); self.p.write_text('{"external":true}')
        with self.assertRaises(ValueError): self.w.restore(ident)
    def test_toggle(self):
        p=self.root/'mods/a.jar'; p.write_bytes(mod_bytes()); self.w.toggle('a.jar'); self.assertTrue(p.exists()); ident=self.w.apply(); self.assertFalse(p.exists()); self.assertTrue((self.root/'mods/a.jar.disabled').exists()); self.w.restore(ident); self.assertTrue(p.exists())
    def test_diagnose(self):
        (self.root/'mods/a.jar').write_bytes(mod_bytes('a','dep')); (self.root/'mods/b.jar').write_bytes(mod_bytes('a')); self.assertEqual(len(inventory(self.root)),2); output=' '.join(diagnose(self.root,'forge')); self.assertIn('Doppelte Mod-ID',output); self.assertIn('dep',output); self.assertIn('Loader prüfen',output)
    def test_detect(self):
        (self.root/'manifest.json').write_text(json.dumps({'minecraft':{'version':'1.21.1','modLoaders':[{'id':'neoforge-21.1'}]}})); self.assertEqual(detect(self.root),('1.21.1','neoforge'))
    def test_log(self):
        self.assertIn('Mixin-Konflikt',log_report('Caused by: MixinApplyError')); self.assertNotIn('secret123',redact('accessToken=secret123'))
    def test_rollback_on_write_error(self):
        self.w.stage_text('config/settings.json','{"a":2}'); self.w.stage_text('config/b.json','{}')
        from packsmith import core
        original=core.atomic_write
        def fail(path,data):
            if path.name=='b.json':raise OSError('synthetic failure')
            return original(path,data)
        with patch('packsmith.core.atomic_write',side_effect=fail), self.assertRaises(OSError): self.w.apply()
        self.assertEqual(self.p.read_text(),'{"a":1}'); self.assertFalse((self.root/'config/b.json').exists())

class NetworkTests(Fixture):
    def test_modrinth_plan_and_hash(self):
        data={'a':mod_bytes('a','b'),'b':mod_bytes('b')}; c=Catalog('1.21.1','fabric')
        def versions(pid,provider,kind):
            return [{'id':pid+'-v','project_id':pid,'game_versions':['1.21.1'],'loaders':['fabric'],'version_type':'release','dependencies':[{'project_id':'b','dependency_type':'required'}] if pid=='a' else [],'files':[{'filename':pid+'.jar','primary':True,'url':'https://example.test/'+pid,'hashes':{'sha512':hashlib.sha512(data[pid]).hexdigest()}}]}]
        with patch.object(c,'versions',side_effect=versions): plan=c.plan('a')
        self.assertEqual([x['project'] for x in plan],['b','a'])
        with patch('packsmith.services.request',side_effect=lambda url,**kw:data[url[-1]]):self.assertEqual(c.stage(self.w,plan),2)
        self.assertEqual(len(self.w.pending),2); self.w.apply(); self.assertEqual(len(inventory(self.root)),2)
    def test_bad_hash_no_partial_plan(self):
        c=Catalog('1.21.1','fabric'); a=mod_bytes('a'); b=mod_bytes('b'); plan=[{'path':'mods/a.jar','hashes':{'sha1':hashlib.sha1(a).hexdigest()},'url':'https://example.test/a','project':'a','provider':'Modrinth'},{'path':'mods/b.jar','hashes':{'sha1':'bad'},'url':'https://example.test/b','project':'b','provider':'Modrinth'}]
        with patch('packsmith.services.request',side_effect=lambda url,**kw:a if url.endswith('a') else b),self.assertRaises(ValueError):c.stage(self.w,plan)
        self.assertFalse(self.w.pending)
    def test_curseforge_plan(self):
        c=Catalog('1.20.1','forge','fake'); dat=mod_bytes(); v={'id':12,'modId':3,'gameVersions':['1.20.1','Forge'],'releaseType':1,'dependencies':[],'fileName':'a.jar','downloadUrl':'https://example.test/a','hashes':[{'algo':1,'value':hashlib.sha1(dat).hexdigest()}]}
        with patch.object(c,'versions',return_value=[v]):p=c.plan('3','CurseForge')
        self.assertEqual(p[0]['hashes']['sha1'],hashlib.sha1(dat).hexdigest())
    def test_ai_tool_loop(self):
        session=Session(self.base/'session.bin')
        session.data['active']='test';session.data['profiles']['test']={'access_token':'oauth-test','scopes':[DIRECT],'credits_confirmed':True}
        a=Assistant(self.w,None,session,'test',True)
        call={'output':[{'type':'function_call','call_id':'call1','namespace':'packsmith','name':'stage_file','arguments':json.dumps({'path':'config/settings.json','content':'{"a":2}','reason':'test'})}]}
        end={'output':[{'type':'message','content':[{'type':'output_text','text':'Vorgemerkt.'}]}]}
        with patch.object(session,'response',side_effect=[call,end]) as req:
            self.assertEqual(a.ask('ändern'),'Vorgemerkt.')
            self.assertEqual(req.call_count,2);self.assertEqual(req.call_args.args[1][-1]['type'],'function_call_output')
            self.assertEqual(req.call_args.args[3][0]['type'],'namespace')
        self.assertEqual(self.p.read_text(),'{"a":1}'); self.assertIn('config/settings.json',self.w.pending)
    def test_ai_no_file_permission(self):
        a=Assistant(self.w,None,Session(self.base/'session.bin'),'test',False)
        with self.assertRaises(ValueError):a.execute('read_file',{'path':'config/settings.json'})
        with self.assertRaises(ValueError):a.execute('stage_file',{'path':'config/settings.json','content':'{}','reason':'test'})

if __name__=='__main__':unittest.main()
