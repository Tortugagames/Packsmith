import json,tempfile,unittest,struct,zlib
from pathlib import Path
from unittest.mock import patch
from packsmith import curseforge,prism

def png():
    def chunk(t,d):
        return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b'\x00\xff\x00\x00'))+chunk(b'IEND',b'')

class CurseForgeTests(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup)
        self.root=Path(td.name).resolve()/'Instances';self.root.mkdir()
        self.pack=self.root/'Pack';self.pack.mkdir()
        self.meta=self.pack/'minecraftinstance.json'
        self.meta.write_text(json.dumps({'name':'Pack','gameVersion':'1.20.1','baseModLoader':{'name':'forge-47.4.3'}}))
        (self.pack/'mods').mkdir();(self.pack/'mods'/'demo.jar').write_bytes(b'local')
        self.conn=curseforge.discover({'curseforge_instances':str(self.root)})
    def test_discovery_and_icon(self):
        (self.root/'unrelated').mkdir()
        (self.pack/'icon.png').write_bytes(png())
        i,=curseforge.instances(self.conn)
        self.assertEqual((i.game,i.minecraft,i.loader,i.loader_version,i.mods),(self.pack,'1.20.1','forge','47.4.3',1))
        self.assertEqual(curseforge.local_icon(i,self.conn),png())
        self.assertEqual(curseforge.verify_instance(self.conn,i),i)
        with self.assertRaises(ValueError):curseforge.verify_instance(curseforge.Connection(str(self.pack)),i)
    def test_no_external_icon_or_unknown_metadata(self):
        other=self.root/'outside.png';other.write_bytes(png())
        self.meta.write_text(json.dumps({'profileImagePath':str(other),'baseModLoader':None}))
        i,=curseforge.instances(self.conn)
        self.assertEqual((i.minecraft,i.loader),('unbekannt','unbekannt'))
        self.assertIsNone(curseforge.local_icon(i,self.conn))
    def test_prism_icon_and_search(self):
        folder=self.root/'Prism';folder.mkdir()
        (folder/'instance.cfg').write_text('iconKey=pack')
        (folder/'mmc-pack.json').write_text(json.dumps({'components':[{'uid':'net.minecraft','version':'1.20.1'}]}))
        data=self.root/'data';data.mkdir();(data/'icons').mkdir();(data/'icons'/'pack.png').write_bytes(png())
        i=prism.inspect_instance(folder)
        self.assertEqual(curseforge.local_icon(i,prism.Connection('',str(data),str(self.root))),png())
        self.assertEqual(curseforge.search_url('A & B'),'https://www.curseforge.com/minecraft/search?class=mc-mods&search=A+%26+B')
        with self.assertRaises(ValueError):curseforge.search_url('')
    def test_link_protection(self):
        target=self.root/'link'
        try:target.symlink_to(self.pack,target_is_directory=True)
        except (OSError,NotImplementedError):self.skipTest('Symlinks not available')
        self.assertEqual([i.id for i in curseforge.instances(self.conn)],['Pack'])
    def test_gui_cards(self):
        import tkinter as tk
        from packsmith import ui,design
        from packsmith.chatgpt import Session
        with patch.object(ui,'settings',return_value={}),patch.object(ui,'save_settings'),patch.object(ui,'known_instances',return_value=[]),patch.object(ui.App,'setup_desktop'),patch.object(ui,'Session',side_effect=lambda:Session(self.root/'session.bin')):
            try:app=ui.App();app.prism_loaded=True
            except tk.TclError as e:
                if 'display' in str(e).lower():self.skipTest('GUI requires display')
                raise
            try:
                app.update()
                app.prism_loaded=True;app.cf_connection=self.conn;app.cf_rows=curseforge.instances(self.conn);app.prism_rows=[]
                app.manual_instances=[str(self.pack)];app.launcher_icons={str(self.pack):png()}
                for theme in design.THEMES:
                    app.theme.set(theme);app.apply_theme();app.prism_render();app.update_idletasks()
                    row,=app.prism_cards.rows
                    self.assertEqual(row.badge,'CurseForge');self.assertIsNotNone(row.image)
                    self.assertFalse(row.actions[1].enabled);self.assertEqual(row.actions[2].text,'Mods finden…')
                    self.assertEqual(app.prism_cards.winfo_children(),[])
            finally:app.destroy()
