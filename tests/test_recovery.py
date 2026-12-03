import hashlib,io,json,os,tempfile,unittest,zipfile,subprocess
from pathlib import Path
from unittest.mock import patch
from packsmith import recovery as r
from test_updates import bundle

class RecoveryTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.base=Path(d.name).resolve();self.root=self.base/'app';self.root.mkdir()
        (self.root/'Packsmith.py').write_text('# initial')
        self.patches=[patch.object(r,'DATA_DIR',self.base/'data'),patch.object(r,'RECOVERY_DIR',self.base/'recovery')]
        for p in self.patches:p.start();self.addCleanup(p.stop)
        r.DATA_DIR.mkdir();(r.DATA_DIR/'settings.json').write_text('private')
    def put(self,rel,b):
        p=self.root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);return p
    def install(self,data,**kw):
        return r.install(self.root,data,validate=None,**kw)
    def first(self,v='1.7.1',extra=None):
        self.install(bundle(v,extra=extra),allow_conflicts=True)
    def test_same_version_downgrade_and_upgrade(self):
        self.first(extra={'packsmith/design.py':b'# old design'})
        self.put('packsmith/custom.py',b'# private');self.put('saves/world.dat',b'world')
        self.install(bundle('1.6.1'))
        self.assertFalse((self.root/'packsmith/design.py').exists())
        self.assertEqual(r.inspect(self.root)['version'],'1.6.1')
        self.install(bundle('1.7.1',extra={'packsmith/design.py':b'# old design'}))
        self.assertEqual(r.inspect(self.root)['problems'],[])
        self.install(bundle('1.7.1',extra={'packsmith/design.py':b'# old design'}))
        self.assertEqual((self.root/'packsmith/custom.py').read_bytes(),b'# private')
        self.assertEqual((self.root/'saves/world.dat').read_bytes(),b'world')
        self.assertEqual((r.DATA_DIR/'settings.json').read_text(),'private')
        self.assertFalse(r.transaction_path(self.root).exists())
    def test_mixed_version_residue(self):
        self.first('1.6.1')
        stale=b'# actual official residue'
        key=hashlib.sha1(('blob '+str(len(stale))+'\0').encode()+stale).hexdigest()
        with patch.dict(r.KNOWN,{'packsmith/attachments.py':[key]}):
            p=self.put('packsmith/attachments.py',stale)
            self.assertIn('packsmith/attachments.py',r.preview(self.root,bundle('1.6.1'))['remove'])
            self.install(bundle('1.6.1'));self.assertFalse(p.exists())
            self.put('packsmith/attachments.py',stale)
            self.install(bundle('1.7.1',extra={'packsmith/attachments.py':b'# new'}))
            self.assertEqual(p.read_bytes(),b'# new')
    def test_modified_file_needs_approval(self):
        self.first()
        p=self.put('packsmith/ui.py',b'# broken')
        plan=r.preview(self.root,bundle('1.7.1'))
        self.assertIn('packsmith/ui.py',plan['conflicts'])
        with self.assertRaises(ValueError):self.install(bundle('1.7.1'))
        self.assertEqual(p.read_bytes(),b'# broken')
        p.write_bytes(b'# changed since preview')
        with self.assertRaises(RuntimeError):self.install(bundle('1.7.1'),allow_conflicts=True,approved=plan)
        self.install(bundle('1.7.1'),allow_conflicts=True)
        self.assertEqual(r.inspect(self.root)['problems'],[])
    def test_wrong_version_manifest_and_corruption(self):
        self.first()
        self.put('packsmith/__init__.py',b"__version__ = '1.6.1'\n")
        self.assertTrue(r.inspect(self.root)['problems'])
        self.install(bundle('1.7.1'),allow_conflicts=True)
        self.put(r.MANIFEST,b'broken')
        self.assertEqual(r.inspect(self.root)['manifest'],'unbekannt')
        self.install(bundle('1.7.1'),allow_conflicts=True)
        self.assertEqual(r.inspect(self.root)['problems'],[])
    def test_failed_validation_rolls_back(self):
        self.first('1.6.1')
        original=(self.root/r.MANIFEST).read_bytes()
        with self.assertRaisesRegex(RuntimeError,'^simulated$'):
            r.install(self.root,bundle('1.7.1',extra={'packsmith/design.py':b'# new'}),validate=lambda _:(_ for _ in ()).throw(RuntimeError('simulated')))
        self.assertEqual((self.root/r.MANIFEST).read_bytes(),original)
        self.assertFalse((self.root/'packsmith/design.py').exists())
        self.assertFalse(r.transaction_path(self.root).exists())
    def test_interrupted_journal(self):
        self.first('1.6.1')
        p=self.root/'packsmith/ui.py';b=p.read_bytes()
        journal=r.transaction_path(self.root);backup=journal/'backup'/'packsmith'/'ui.py';backup.parent.mkdir(parents=True);backup.write_bytes(b)
        (journal/'journal.json').write_text(json.dumps({'root':str(self.root),'files':{'packsmith/ui.py':r.sha(b),'packsmith/design.py':None}}))
        p.write_bytes(b'bad');self.put('packsmith/design.py',b'# new')
        with self.assertRaises(RuntimeError):self.install(bundle('1.7.1'))
        r.rollback(self.root,journal)
        self.assertEqual(p.read_bytes(),b);self.assertFalse((self.root/'packsmith/design.py').exists())
    def test_unmanaged_and_links(self):
        self.first()
        self.put('packsmith/custom.py',b'# private')
        with self.assertRaises(ValueError):self.install(bundle('1.7.1',extra={'packsmith/custom.py':b'# official replacement'}))
        self.assertEqual((self.root/'packsmith/custom.py').read_bytes(),b'# private')
        with self.assertRaises(ValueError):self.install(bundle(malicious='Packsmith/../settings.json'))
        with self.assertRaises(ValueError):r.root_path(r.DATA_DIR)
    def test_offline_checksum(self):
        p=self.base/'Packsmith.zip';p.write_bytes(bundle())
        with self.assertRaises(ValueError):r.offline(p)
        side=Path(str(p)+'.sha256');side.write_text(r.sha(p.read_bytes())+'  Packsmith.zip\n')
        self.assertEqual(r.offline(p),p.read_bytes());p.write_bytes(b'changed')
        with self.assertRaises(ValueError):r.offline(p)
    def test_release_filter_and_pagination(self):
        def row(v):return {'tag_name':'v'+v,'assets':[{'name':f'Packsmith-{v}.zip','state':'uploaded','digest':'sha256:'+'1'*64,'browser_download_url':f'https://github.com/Tortugagames/Packsmith/releases/download/v{v}/Packsmith-{v}.zip'}]}
        with patch.object(r,'request',return_value=json.dumps([row('1.6.1'),row('1.7.1'),{**row('1.8.0'),'draft':True}]).encode()):
            self.assertEqual([x['version'] for x in r.releases()],['1.7.1','1.6.1'])
        bad=row('1.7.1');bad['assets'][0]['browser_download_url']='https://evil.example/zip'
        with self.assertRaises(ValueError):r.release_info(bad)
    def test_lock(self):
        p=self.base/'lock'
        with r.app_lock(p):
            with self.assertRaises(RuntimeError):
                with r.app_lock(p):pass
    def test_archive_version_launch_blocked(self):
        self.first('1.3.0')
        with patch.object(r.subprocess,'Popen') as launch,self.assertRaises(ValueError):r.launch(self.root)
        launch.assert_not_called()

    def test_remember_folder(self):
        r.remember_root(self.root)
        self.assertEqual(r.remembered_root(),str(self.root.resolve()))
        self.assertFalse((r.DATA_DIR/'recovery-settings.json').exists())
    def test_gui_opens_without_packsmith(self):
        import tkinter as tk
        try:app=r.gui(test=True)
        except tk.TclError as e:
            if 'display' in str(e).lower():self.skipTest('GUI requires display')
            raise
        try:
            app.update_idletasks()
            self.assertIn('Recovery',app.title())
        finally:app.destroy()
    @unittest.skipUnless(os.environ.get('PACKSMITH_RECOVERY_REAL_TEST'),'requires release download')
    def test_real_archives_mixed_install(self):
        archives=self.base/'archives';archives.mkdir()
        for v in ('1.6.1','1.7.1'):
            subprocess.run(['gh','release','download','v'+v,'--repo',r.DEFAULT_REPO,'--pattern',f'Packsmith-{v}.zip*','--dir',str(archives)],check=True,capture_output=True,timeout=90)
        older=r.offline(archives/'Packsmith-1.6.1.zip');newer=r.offline(archives/'Packsmith-1.7.1.zip')
        r.install(self.root,newer,allow_conflicts=True)
        _,files=r.unpack(older,'0.0.0')
        # Reproduce manual downgrade by overlaying the old archive, leaving 1.7 files.
        for name,b in files.items():self.put(name,b)
        plan=r.preview(self.root,newer,'1.7.1')
        self.assertNotIn('packsmith/attachments.py',plan['conflicts'])
        r.install(self.root,newer,'1.7.1')
        r.install(self.root,older,'1.6.1')
        self.assertFalse((self.root/'packsmith/attachments.py').exists())
        r.install(self.root,newer,'1.7.1')
        self.assertEqual(r.inspect(self.root)['problems'],[])
        self.assertEqual((r.DATA_DIR/'settings.json').read_text(),'private')
):
            r.install(self.root,bundle('1.7.1',extra={'packsmith/design.py':b'# new'}),validate=lambda _:(_ for _ in ()).throw(RuntimeError('simulated')))
        self.assertEqual((self.root/r.MANIFEST).read_bytes(),original)
        self.assertFalse((self.root/'packsmith/design.py').exists())
        self.assertFalse(r.transaction_path(self.root).exists())
    def test_interrupted_journal(self):
        self.first('1.6.1')
        p=self.root/'packsmith/ui.py';b=p.read_bytes()
        journal=r.transaction_path(self.root);backup=journal/'backup'/'packsmith'/'ui.py';backup.parent.mkdir(parents=True);backup.write_bytes(b)
        (journal/'journal.json').write_text(json.dumps({'root':str(self.root),'files':{'packsmith/ui.py':r.sha(b),'packsmith/design.py':None}}))
        p.write_bytes(b'bad');self.put('packsmith/design.py',b'# new')
        with self.assertRaises(RuntimeError):self.install(bundle('1.7.1'))
        r.rollback(self.root,journal)
        self.assertEqual(p.read_bytes(),b);self.assertFalse((self.root/'packsmith/design.py').exists())
    def test_unmanaged_and_links(self):
        self.first()
        self.put('packsmith/custom.py',b'# private')
        with self.assertRaises(ValueError):self.install(bundle('1.7.1',extra={'packsmith/custom.py':b'# official replacement'}))
        self.assertEqual((self.root/'packsmith/custom.py').read_bytes(),b'# private')
        with self.assertRaises(ValueError):self.install(bundle(malicious='Packsmith/../settings.json'))
        with self.assertRaises(ValueError):r.root_path(r.DATA_DIR)
    def test_offline_checksum(self):
        p=self.base/'Packsmith.zip';p.write_bytes(bundle())
        with self.assertRaises(ValueError):r.offline(p)
        side=Path(str(p)+'.sha256');side.write_text(r.sha(p.read_bytes())+'  Packsmith.zip\n')
        self.assertEqual(r.offline(p),p.read_bytes());p.write_bytes(b'changed')
        with self.assertRaises(ValueError):r.offline(p)
    def test_release_filter_and_pagination(self):
        def row(v):return {'tag_name':'v'+v,'assets':[{'name':f'Packsmith-{v}.zip','state':'uploaded','digest':'sha256:'+'1'*64,'browser_download_url':f'https://github.com/Tortugagames/Packsmith/releases/download/v{v}/Packsmith-{v}.zip'}]}
        with patch.object(r,'request',return_value=json.dumps([row('1.6.1'),row('1.7.1'),{**row('1.8.0'),'draft':True}]).encode()):
            self.assertEqual([x['version'] for x in r.releases()],['1.7.1','1.6.1'])
        bad=row('1.7.1');bad['assets'][0]['browser_download_url']='https://evil.example/zip'
        with self.assertRaises(ValueError):r.release_info(bad)
    def test_lock(self):
        p=self.base/'lock'
        with r.app_lock(p):
            with self.assertRaises(RuntimeError):
                with r.app_lock(p):pass
    def test_archive_version_launch_blocked(self):
        self.first('1.3.0')
        with patch.object(r.subprocess,'Popen') as launch,self.assertRaises(ValueError):r.launch(self.root)
        launch.assert_not_called()

    def test_remember_folder(self):
        r.remember_root(self.root)
        self.assertEqual(r.remembered_root(),str(self.root.resolve()))
        self.assertFalse((r.DATA_DIR/'recovery-settings.json').exists())
    def test_gui_opens_without_packsmith(self):
        import tkinter as tk
        try:app=r.gui(test=True)
        except tk.TclError as e:
            if 'display' in str(e).lower():self.skipTest('GUI requires display')
            raise
        try:
            app.update_idletasks()
            self.assertIn('Recovery',app.title())
        finally:app.destroy()
    @unittest.skipUnless(os.environ.get('PACKSMITH_RECOVERY_REAL_TEST'),'requires release download')
    def test_real_archives_mixed_install(self):
        archives=self.base/'archives';archives.mkdir()
        for v in ('1.6.1','1.7.1'):
            subprocess.run(['gh','release','download','v'+v,'--repo',r.DEFAULT_REPO,'--pattern',f'Packsmith-{v}.zip*','--dir',str(archives)],check=True,capture_output=True,timeout=90)
        older=r.offline(archives/'Packsmith-1.6.1.zip');newer=r.offline(archives/'Packsmith-1.7.1.zip')
        r.install(self.root,newer,allow_conflicts=True)
        _,files=r.unpack(older,'0.0.0')
        # Reproduce manual downgrade by overlaying the old archive, leaving 1.7 files.
        for name,b in files.items():self.put(name,b)
        plan=r.preview(self.root,newer,'1.7.1')
        self.assertNotIn('packsmith/attachments.py',plan['conflicts'])
        r.install(self.root,newer,'1.7.1')
        r.install(self.root,older,'1.6.1')
        self.assertFalse((self.root/'packsmith/attachments.py').exists())
        r.install(self.root,newer,'1.7.1')
        self.assertEqual(r.inspect(self.root)['problems'],[])
        self.assertEqual((r.DATA_DIR/'settings.json').read_text(),'private')
