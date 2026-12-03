"""Rich chat, seven themes and concept handoff regressions."""
import json,struct,zlib,tempfile,unittest
from pathlib import Path
from unittest.mock import patch,Mock
from packsmith import knowledge,chat_format,design,prism,chatgpt as cg,core
from packsmith.chats import Chats

URL='https://cdn.modrinth.com/data/demo/images/image.png'
def png():
    def chunk(name,data):return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',4,4,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\x00'+b'\x88\xaa\x66'*4)*4))+chunk(b'IEND',b'')

class PolishTests(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.root=Path(td.name).resolve()
    def test_public_image_cache_and_url_safety(self):
        with patch.object(knowledge,'APP_DIR',self.root),patch.object(knowledge,'fetch',return_value=png()) as fetch:
            p=knowledge.chat_image_file(URL)
            self.assertEqual(p.read_bytes(),png());self.assertEqual(knowledge.chat_image_file(URL),p)
            for url in ('http://cdn.modrinth.com/a.png','https://127.0.0.1/a.png','https://cdn.modrinth.com/a.png?secret=x','https://cdn.modrinth.com.evil/a.png'):
                self.assertIsNone(knowledge.chat_image_file(url))
            fetch.assert_called_once()
            self.assertEqual(knowledge.answer_images('![Screenshot]('+URL+')\n'+URL),[URL])
    def test_bounded_visual_formats(self):
        fence=chr(96)*3
        text='  | Mod | Zweck |\n  | --- | --- |\n  | Test | Technik |\n'+fence+'chart\nA | 10\nB | 2\n'+fence+'\n'+fence+'flow\nErz\nMaschine\n'+fence+'\n![Bild]('+URL+')'
        blocks=list(chat_format.blocks(text))
        self.assertEqual([x[0] for x in blocks],['table','chart','flow','image'])
        self.assertEqual(blocks[1][1][0],('A',10.,'10'))
        self.assertEqual(list(chat_format.blocks(fence+'chart\nA | -10\n'+fence))[0][0],'code')
    def test_concept_followup_and_cancel(self):
        s=Mock();s.ready=True;s.response.return_value={'output':[{'type':'message','content':[{'type':'output_text','text':json.dumps({'name':'Pack','concept':'Tech','mods':['create']})}]}]}
        history=[{'role':'user','content':'Technik'},{'role':'assistant','content':'Create und Quests'}]
        result=prism.concept(s,'selected','Mehr Quests',history)
        self.assertEqual(result['mods'],['create']);self.assertEqual(s.response.call_args.args[1],history+[{'role':'user','content':'Mehr Quests'}])
        token=cg.CancelToken();token.set()
        with self.assertRaises(cg.Cancelled):prism.concept(s,'selected','Test',history,token)
        s.response.assert_called_once()
    def test_concept_first_chat_and_existing_preserved(self):
        data=self.root/'data';game=self.root/'minecraft';game.mkdir()
        c=Chats(game,data)
        rows=[{'role':'user','content':'Technik'},{'role':'assistant','content':'Create'}]
        c.seed_concept(rows,'Minecraft 1.20.1')
        reopened=Chats(game,data)
        self.assertEqual(len(reopened.data['sessions']),1);self.assertEqual(reopened.active()['title'],'Modpack-Konzept')
        self.assertIn('Minecraft 1.20.1',reopened.context()[-1]['content'])
        old=reopened.active()['id']
        reopened.seed_concept(rows,'Zweiter Plan')
        self.assertEqual(len(reopened.data['sessions']),2)
        self.assertTrue(any(s['id']==old and 'Minecraft 1.20.1' in s['messages'][-1]['content'] for s in reopened.data['sessions']))
    def test_rich_gui_all_themes_and_footer(self):
        import tkinter as tk
        from packsmith import ui
        with patch.object(ui,'settings',return_value={}),patch.object(ui,'save_settings'),patch.object(ui,'known_instances',return_value=[]),patch.object(ui.App,'setup_desktop'),patch.object(ui,'Session',side_effect=lambda:cg.Session(self.root/'session.bin')),patch.object(knowledge,'APP_DIR',self.root):
            try:
                app=ui.App();app.prism_loaded=True
            except tk.TclError as e:
                if 'display' in str(e).lower():self.skipTest('GUI requires display')
                raise
            try:
                app.update()
                app.prism_loaded=True
                path=knowledge.chat_image_path(URL);path.parent.mkdir();path.write_bytes(png())
                app.ws=core.Workspace(self.root);app.chats=Chats(self.root,self.root/'data')
                fence=chr(96)*3
                answer='| Mod | Status |\n| --- | --- |\n| Test | Aktiv |\n'+fence+'chart\nA | 10\nB | 2\n'+fence+'\n'+fence+'flow\nErz\nMaschine\n'+fence+'\n![Bild]('+URL+')'
                app.chats.append('assistant',answer,media=[{'name':'Bild','icon_url':URL}])
                app.prism_messages=[{'role':'user','content':'Test'},{'role':'assistant','content':answer}]
                app.details_window('Mod-Info','Beschreibung')
                dialogs=[w for w in app.winfo_children() if isinstance(w,tk.Toplevel)]
                self.assertTrue(dialogs)
                for theme in design.THEMES:
                    app.theme.set(theme);app.apply_theme();app.render_chat();app.update_idletasks()
                    self.assertEqual(app.cget('bg'),app.bg)
                    self.assertEqual(app.chat.cget('bg'),app.panel)
                    self.assertEqual(app.prism_prompt.cget('bg'),app.panel)
                    self.assertEqual(app.prism_conversation.cget('bg'),app.panel)
                    self.assertEqual(dialogs[0].cget('bg'),app.bg)
                    self.assertTrue(app.chat.tag_ranges('md_chart'))
                    self.assertTrue(app.chat.tag_ranges('md_flow'))
                    self.assertTrue(app.chat.tag_ranges('md_table_header'))
                    self.assertTrue(app.chat.image_names());self.assertGreaterEqual(len(app.chat._visual_refs),5)
                    self.assertEqual(app.chat.window_names(),())
                    self.assertTrue(app.prism_conversation.image_names())
                    self.assertEqual(app.prism_conversation.window_names(),())
                    for tab in app.nb.tabs():app.nb.select(tab);app.update_idletasks()
                app.nb.select(app.prism_tab);app.prism_show_form();app.update_idletasks()
                self.assertTrue(app.prism_conversation.winfo_ismapped())
                self.assertTrue(app.prism_prompt.winfo_ismapped())
                self.assertEqual(app.step_bar.master.master,app.progress_row)
                app.busy=True;app.prism_cancel=cg.CancelToken();app.work_nav_tick(0)
                self.assertNotEqual(app.nav_buttons[str(app.create_tab)].cget('text'),'Erstellen')
                app.busy=False;app.prism_cancel=None;app.work_nav_tick(0)
                self.assertEqual(app.nav_buttons[str(app.create_tab)].cget('text'),'Erstellen')
            finally:app.destroy()
