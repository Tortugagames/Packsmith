import os, tempfile, unittest, struct, sys, json, uuid
from pathlib import Path
from unittest.mock import patch
from packsmith import desktop, core
from packsmith.services import Assistant
from packsmith.chatgpt import Session

class DesktopTests(unittest.TestCase):
    def test_icon_structure(self):
        blob=desktop.icon_bytes()
        self.assertEqual(struct.unpack_from('<HHH',blob),(0,1,1))
        self.assertEqual(struct.unpack_from('<BB',blob,6),(48,48))
        n,offset=struct.unpack_from('<II',blob,14)
        self.assertEqual(offset,22);self.assertEqual(len(blob),offset+n)
    def test_icon_persistent(self):
        with tempfile.TemporaryDirectory() as d,patch.object(desktop,'APP_DIR',Path(d)):
            p=desktop.icon_path(); self.assertEqual(p.read_bytes(),desktop.icon_bytes());self.assertEqual(desktop.icon_path(),p)
    @unittest.skipUnless(os.name=='nt','Windows benötigt pythonw.exe')
    def test_windowless_python(self):
        self.assertEqual(desktop.pythonw().name.lower(),'pythonw.exe');self.assertTrue(desktop.pythonw().is_file())
    @unittest.skipUnless(os.name=='nt','Windows Startmenü benötigt Windows')
    def test_native_shortcut(self):
        with tempfile.TemporaryDirectory() as d,patch.object(desktop,'APP_DIR',Path(d)/'data'):
            root=Path(d); (root/'Packsmith.py').write_text('# test')
            link=None
            try:
                link=desktop.shortcut(root,'Packsmith-test-'+uuid.uuid4().hex)
                self.assertEqual(link.suffix.lower(),'.lnk');self.assertTrue(link.stat().st_size>100)
            finally:
                if link:link.unlink(missing_ok=True)
    def test_ai_stages_removal(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'mods').mkdir();p=root/'mods'/'demo.jar';p.write_bytes(b'jar')
            w=core.Workspace(root); a=Assistant(w,None,Session(root/'session.bin'),'model')
            with patch('packsmith.services.inventory',return_value=[{'file':'demo.jar'}]):
                a.execute('stage_remove',{'filename':'demo.jar'});self.assertTrue(p.exists());self.assertIsNone(w.pending['mods/demo.jar'].data)
                with self.assertRaises(ValueError):a.execute('stage_remove',{'filename':'../demo.jar'})

class InterfaceTests(unittest.TestCase):
    def test_navigation_and_consent(self):
        import tkinter as tk
        from packsmith import ui
        with tempfile.TemporaryDirectory() as d, patch.object(ui,'settings',return_value={}),patch.object(ui,'save_settings'),patch.object(ui,'known_instances',return_value=[]),patch.object(ui.App,'setup_desktop'),patch.object(ui,'Session',side_effect=lambda:Session(Path(d)/'session.bin')):
            try:
                app=ui.App();app.prism_loaded=True
            except tk.TclError as e:
                if 'display' in str(e).lower():self.skipTest('GUI benötigt Display')
                raise
            try:
                app.update();self.assertEqual([app.nb.tab(x,'text') for x in app.nb.tabs()],['Assistent','Mods','Änderungen','Verlauf','Einstellungen','Modpacks','Erstellen']);self.assertEqual(app.theme.get(),'Ivory');self.assertEqual(app.nb.select(),str(app.prism_tab));self.assertFalse(app.project_nav.winfo_manager());self.assertFalse(hasattr(app,'rootcombo'))
                app.nav_buttons[str(app.settings_tab)].invoke();app.update();self.assertEqual(app.nb.select(),str(app.settings_tab));self.assertEqual(app.nav_buttons[str(app.settings_tab)].cget('style'),'Selected.Nav.TButton')
                app.theme.set('Midnight');app.apply_theme();self.assertEqual(app.bg,'#1c222c')
                app.ws=core.Workspace(d);app.rootvar.set(d);app.session.data['profiles']={'a':{'client_id':'a','subject':'one'},'b':{'client_id':'b','subject':'two'}};app.session.data['active']='a';app.sync_share();self.assertFalse(app.share.get())
                with patch.object(ui.messagebox,'askyesno',return_value=True) as consent:app.ensure_share();app.ensure_share();self.assertEqual(consent.call_count,1)
                self.assertTrue(app.share.get());app.session.data['active']='b';app.sync_share();self.assertFalse(app.share.get());app.session.data['active']='a';app.sync_share();self.assertTrue(app.share.get());app.set_share(False);self.assertFalse(app.share.get());self.assertFalse(hasattr(app,'key'));self.assertFalse(hasattr(app,'base'))
                app.suggest_prompt('Test');self.assertEqual(app.prompt.get('1.0','end-1c'),'Test');self.assertEqual(app.nb.select(),str(app.chat_tab))
            finally:app.destroy()
