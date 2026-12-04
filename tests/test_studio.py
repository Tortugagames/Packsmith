import tempfile,unittest,zipfile,json,base64,hashlib
from pathlib import Path
from unittest.mock import patch
from packsmith import core,artwork,chat_format,knowledge
from packsmith.chats import Chats
from packsmith.services import Catalog,Assistant
from packsmith.chatgpt import Session

PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jR9sAAAAASUVORK5CYII=')

class StudioTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.root=Path(d.name);(self.root/'mods').mkdir();(self.root/'config').mkdir()
    def mod(self,name='a',enabled=True):
        p=self.root/'mods'/(name+'.jar'+('' if enabled else '.disabled'))
        with zipfile.ZipFile(p,'w') as z:
            z.writestr('fabric.mod.json',json.dumps({'id':name,'name':'Friendly '+name,'version':'1.0','icon':'assets/icon.png'}))
            z.writestr('assets/icon.png',PNG)
        return p
    def test_chat_delete_persists(self):
        c=Chats(self.root,self.root/'data');first=c.active()['id'];c.append('user','First')
        second=c.new()['id'];c.append('user','Second');c.delete(first)
        self.assertEqual(c.active()['id'],second)
        c.delete(second);self.assertEqual(c.messages(),[])
        self.assertEqual(len(Chats(self.root,self.root/'data').choices()),1)
        with self.assertRaises(ValueError):c.delete('missing')
    def test_markdown_parser(self):
        blocks=list(chat_format.blocks('# Titel\n\n**Fett**\n1. Schritt\n- Item\n| Mod | Status |\n| --- | --- |\n| A | Aktiv |\n'+chr(96)*3+'\n# raw\n'+chr(96)*3))
        self.assertEqual([x[0] for x in blocks],['heading','space','body','list','list','table','code'])
        self.assertEqual(blocks[-2][1],[['Mod','Status'],['A','Aktiv']])
        self.assertEqual(blocks[-1][1],'# raw')
        self.assertEqual(chat_format.INLINE.search('**Fett**').group(),'**Fett**')
    def test_artwork_and_name(self):
        p=self.mod()
        self.assertEqual(core.jar_info(p)['name'],'Friendly a')
        with patch.object(artwork,'APP_DIR',self.root/'data'):
            icon=artwork.mod_icon(p)
            self.assertTrue(icon);self.assertEqual(Path(icon).read_bytes(),PNG)
        (self.root/'icon.png').write_bytes(PNG)
        self.assertEqual(artwork.instance_icon(self.root),str(self.root/'icon.png'))
        self.assertFalse(artwork.valid_png(b'bad'))
    def test_prism_curseforge_modrinth_detection(self):
        (self.root/'mmc-pack.json').write_text(json.dumps({'components':[{'uid':'net.minecraft','version':'1.21.1'},{'uid':'net.neoforged','version':'21.1'}]}))
        self.assertEqual(core.detect(self.root),('1.21.1','neoforge'))
        (self.root/'mmc-pack.json').unlink()
        (self.root/'minecraftinstance.json').write_text(json.dumps({'gameVersion':'1.20.1','baseModLoader':{'name':'forge-47.4.0'}}))
        self.assertEqual(core.detect(self.root),('1.20.1','forge'))
        (self.root/'minecraftinstance.json').unlink()
        (self.root/'modrinth.index.json').write_text(json.dumps({'dependencies':{'minecraft':'1.21.1','fabric-loader':'0.16'}}))
        self.assertEqual(core.detect(self.root),('1.21.1','fabric'))
    def test_pack_research(self):
        c=Catalog('1.21.1','fabric')
        with patch.object(c,'mr',return_value={'hits':[{'project_id':'abc','title':'Example','slug':'example'}]}) as request:
            self.assertEqual(c.pack_search('Example')[0]['name'],'Example')
            facets=json.loads(request.call_args.kwargs['params']['facets']);self.assertEqual(facets,[['project_type:modpack']])
        w=core.Workspace(self.root)
        a=Assistant(w,c,Session(self.root/'session.bin'),'model')
        self.assertIn('GregTech New Horizons',[p['name'] for p in a.execute('modpack_reference',{'topic':'expert'})['packs']])
    def test_exact_hash_artwork(self):
        p=self.mod();h=hashlib.sha1(p.read_bytes()).hexdigest();c=Catalog('unknown','forge')
        with patch.object(c,'mr',side_effect=[{h:{'project_id':'abc'}},[{'id':'abc','title':'Exact Mod','icon_url':None}]]) as req:
            result=c.installed_art(self.root,[core.jar_info(p)])
            self.assertEqual(result[p.name]['name'],'Exact Mod')
            self.assertEqual(req.call_args_list[0].kwargs['data'],{'hashes':[h],'algorithm':'sha1'})
    def test_gui_workflow(self):
        import tkinter as tk
        from packsmith import ui
        a=self.mod('a');b=self.mod('b',False)
        with patch.object(ui,'settings',return_value={'font':11}),patch.object(ui,'save_settings'),patch.object(ui,'known_instances',return_value=[]),patch.object(ui.App,'setup_desktop'),patch.object(ui,'Session',side_effect=lambda:Session(self.root/'session.bin')),patch.object(artwork,'APP_DIR',self.root/'data'),patch.object(ui,'APP_DIR',self.root/'data'):
            try:
                app=ui.App();app.prism_loaded=True
            except tk.TclError as e:
                if 'display' in str(e).lower():self.skipTest('GUI benötigt Display')
                raise
            try:
                app.update()
                self.assertEqual(app.scale.get(),'13')
                self.assertEqual([app.sub.tab(x,'text') for x in app.sub.tabs()],['KI & Quellen','Darstellung','Launcher'])
                self.assertTrue(callable(app.selected_index))
                app.ws=core.Workspace(self.root,self.root/'backups');app.got_mods(core.inventory(self.root))
                app.mark_mod(a.name);app.mark_mod(b.name);app.toggle()
                self.assertEqual(len(app.ws.pending),4)
                self.assertTrue(a.exists());self.assertTrue(b.exists())
                app.ws.apply();app.got_mods(core.inventory(self.root))
                self.assertTrue((self.root/'mods/a.jar.disabled').exists());self.assertTrue((self.root/'mods/b.jar').exists())
                app.mark_mod('b.jar');app.remove_mod()
                self.assertIsNone(app.ws.pending['mods/b.jar'].data)
                app.ws.apply();self.assertFalse((self.root/'mods/b.jar').exists())
                app.chats=Chats(self.root,self.root/'data');app.chats.append('assistant','# Titel\n**Fett**\n| Mod | Status |\n| --- | --- |\n| A | Aktiv |')
                app.render_chat()
                self.assertIn('Fett',app.chat.get('1.0','end'));self.assertNotIn('**Fett**',app.chat.get('1.0','end'))
                self.assertEqual(len(app.chat_tables),0);self.assertTrue(app.chat.tag_ranges('md_bold'));self.assertTrue(app.chat.tag_ranges('md_table_header'))
                with patch.object(app,'send') as send:
                    self.assertEqual(app.send_enter(),'break');send.assert_called_once()
                app.prompt.delete('1.0','end');app.prompt.insert('1.0','line');app.prompt.mark_set('insert','end-1c')
                self.assertEqual(app.prompt_newline(),'break');self.assertEqual(app.prompt.get('1.0','end-1c'),'line\n')
                self.assertFalse(hasattr(app,'editorpath'))
            finally:app.destroy()
