import hashlib, io, json, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch
from packsmith import updater as u
from packsmith.chats import Chats

def bundle(v='1.2.0',extra=None,malicious=None):
    files={k:b'# test\n' if k.endswith('.py') else b'new' for k in u.REQUIRED}
    files['packsmith/__init__.py']=f"__version__ = '{v}'\n".encode()
    files.update(extra or {})
    m={'version':v,'files':{k:hashlib.sha256(b).hexdigest() for k,b in files.items()}}
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w') as z:
        for k,b in files.items():z.writestr('Packsmith/'+k,b)
        z.writestr('Packsmith/'+u.MANIFEST,json.dumps(m))
        if malicious:z.writestr(malicious,b'bad')
    return out.getvalue()

class Updates(unittest.TestCase):
    def test_compare(self):self.assertGreater(u.version('v1.10.0'),u.version('1.9.9'))
    def test_invalid_repo(self):
        for s in ('https://evil.example/x/y','a/../b','a/.','a/b?x=1'):
            with self.assertRaises(ValueError):u.repo_name(s)
        self.assertEqual(u.repo_name('https://github.com/Test/Packsmith/'),'Test/Packsmith')
    def test_latest_and_download(self):
        data=bundle(); url='https://github.com/a/b/releases/download/v1.2.0/Packsmith-1.2.0.zip'; release={'tag_name':'v1.2.0','assets':[{'name':'Packsmith-1.2.0.zip','state':'uploaded','digest':'sha256:'+hashlib.sha256(data).hexdigest(),'browser_download_url':url}]}
        with patch.object(u,'request',side_effect=[json.dumps(release).encode(),data]):
            r=u.latest('a/b','1.1.0');self.assertEqual(u.download(r),data)
        with patch.object(u,'request',return_value=json.dumps(release).encode()):self.assertIsNone(u.latest('a/b','1.2.0'))
        with patch.object(u,'request',return_value=b'wrong'):
            with self.assertRaises(ValueError):u.download(r)
    def test_unsafe_archive(self):
        for name in ('Packsmith/../settings.json','Packsmith/config/foo.json','Packsmith/packsmith/../../evil.py'):
            with self.assertRaises(ValueError):u.unpack(bundle(malicious=name),'1.1.0')
        with self.assertRaises(ValueError):u.unpack(bundle('1.0.0'),'1.1.0')
    def test_install_and_preserve(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d)/'app'; r.mkdir(); (r/'Packsmith.py').write_text('old'); (r/'settings.json').write_text('private'); (r/'saves').mkdir(); (r/'saves'/'world').write_text('world'); (r/'README.md').write_text('old docs')
            self.assertEqual(u.install(r,bundle(),'1.1.0','1.2.0',Path(d)/'backup'),'1.2.0')
            self.assertEqual((r/'settings.json').read_text(),'private'); self.assertEqual((r/'saves'/'world').read_text(),'world'); self.assertFalse((r/'README.md').exists()); self.assertTrue((r/u.MANIFEST).exists())
    def test_rollback(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d)/'app'; r.mkdir(); (r/'Packsmith.py').write_text('old'); real=u.replace_file; count=[0]
            def fail(p,b):
                count[0]+=1
                if count[0]==3:raise OSError('simulated')
                real(p,b)
            with patch.object(u,'replace_file',side_effect=fail):
                with self.assertRaises(OSError):u.install(r,bundle(),'1.1.0','1.2.0',Path(d)/'backup')
            self.assertEqual((r/'Packsmith.py').read_text(),'old'); self.assertFalse((r/u.MANIFEST).exists()); self.assertFalse((r/'START-WINDOWS.bat').exists())
    def test_unmanaged_file(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d)/'app'; r.mkdir(); (r/'Packsmith.py').write_text('old'); (r/'packsmith').mkdir(); (r/'packsmith'/'custom.py').write_text('private')
            with self.assertRaises(ValueError):u.install(r,bundle(extra={'packsmith/custom.py':b'# replacement'}),'1.1.0','1.2.0',Path(d)/'backup')
            self.assertEqual((r/'packsmith'/'custom.py').read_text(),'private')
    def test_chat_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d)/'instance'; c=Chats(r,d); first=c.active()['id']; c.append('user','Hallo'); c.append('assistant','Antwort'); c.new(); c.append('user','Offen'); c=Chats(r,d); self.assertEqual(c.context(),[]); c.select(first); self.assertEqual(len(c.context()),2); self.assertEqual(Chats(Path(d)/'other',d).messages(),[])

class Profiles(unittest.TestCase):
    def test_remember_multiple_instances(self):
        from packsmith.core import remember_instance, known_instances
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a'; b=Path(d)/'b'; a.mkdir(); b.mkdir(); cfg={}
            remember_instance(cfg,a,'1.7.10','forge'); remember_instance(cfg,b,'1.21.1','neoforge')
            with patch('packsmith.core.discover',return_value=[]):
                self.assertEqual(known_instances(cfg),[str(a.resolve()),str(b.resolve())]); self.assertEqual(cfg['instances'][str(a.resolve())]['version'],'1.7.10')
                a.rmdir(); self.assertEqual(known_instances(cfg),[str(b.resolve())])
    def test_default_repository(self):
        self.assertEqual(u.repo_name(u.DEFAULT_REPO),'Tortugagames/Packsmith')
