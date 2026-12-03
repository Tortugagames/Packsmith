import io,json,tempfile,unittest,threading,base64
from pathlib import Path
from unittest.mock import patch,Mock
from packsmith import core,design,attachments,chat_format,chatgpt as cg,services
from packsmith.chats import Chats

def stream(*events):
    return io.BytesIO(b''.join(b'data: '+json.dumps(e).encode()+b'\n\n' for e in events))

class ExperienceTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.root=Path(d.name);(self.root/'config').mkdir()
    def test_themes_migrate_and_are_complete(self):
        self.assertEqual(len(design.THEMES),7);self.assertEqual(list(design.THEMES)[-2:],['Obsidian','Deep Ocean']);self.assertEqual(design.normalize('Forest'),'Midnight')
        self.assertEqual(design.normalize('unknown'),'Ivory')
        for values in design.THEMES.values():self.assertEqual(len(values),9)
    def test_cancel_stream_and_text(self):
        cancel=cg.CancelToken();received=[]
        event={'type':'response.output_text.delta','output_index':0,'content_index':0,'delta':'Hallo'}
        completed={'type':'response.completed','response':{'status':'completed','output':[]}}
        def emit(text):received.append(text);cancel.set()
        with self.assertRaises(cg.Cancelled):cg.parse_stream(stream(event,completed),cancel,emit)
        self.assertEqual(received,['Hallo'])
    def test_cancel_rolls_back_old_pending_and_new_changes(self):
        w=core.Workspace(self.root)
        w.stage_text('config/old.json','{}','existing');w.pending['config/old.json'].meta={'name':'old'}
        cancel=cg.CancelToken();session=Mock();session.ready=True;session.redact.side_effect=lambda v,*a:v
        session.response.return_value={'output':[{'type':'function_call','name':'stage_file','call_id':'1','arguments':'{}','status':'completed'}]}
        a=services.Assistant(w,None,session,'model',True)
        def execute(name,args):
            w.stage_text('config/old.json','{"changed":1}');w.pending['config/old.json'].meta={'name':'new'}
            w.stage_text('config/new.json','{}');cancel.set();return 'staged'
        with patch.object(a,'execute',side_effect=execute),self.assertRaises(cg.Cancelled):a.ask('test',cancel=cancel)
        self.assertEqual(set(w.pending),{'config/old.json'})
        self.assertEqual(w.pending['config/old.json'].data,b'{}')
        self.assertEqual(w.pending['config/old.json'].meta,{'name':'old'})
        session.response.assert_called_once();self.assertFalse((self.root/'config/new.json').exists())
    def test_stopped_before_request(self):
        cancel=cg.CancelToken();cancel.set();session=Mock();session.ready=True;session.redact.side_effect=lambda v,*a:v
        a=services.Assistant(core.Workspace(self.root),None,session,'model')
        with self.assertRaises(cg.Cancelled):a.ask('test',cancel=cancel)
        session.response.assert_not_called()
    def test_attachments(self):
        text=self.root/'crash.log';text.write_text('mod error',encoding='utf-8')
        image=self.root/'shot.png';image.write_bytes(b'\x89PNG\r\n\x1a\nabc')
        payload=attachments.prepare([text,image],lambda v:v)
        self.assertEqual(payload[0]['type'],'input_text');self.assertIn('mod error',payload[0]['text'])
        self.assertEqual(payload[1]['type'],'input_image');self.assertTrue(payload[1]['image_url'].startswith('data:image/png;base64,'))
        self.assertNotIn(str(self.root),str(payload))
        text.write_bytes(b'x'*(attachments.MAX_TEXT+1))
        with self.assertRaises(ValueError):attachments.prepare([text],lambda v:v)
    def test_rename_persists(self):
        c=Chats(self.root,self.root/'data');ident=c.active()['id'];c.rename(ident,'Expert Pack')
        self.assertIn('Expert Pack',Chats(self.root,self.root/'data').choices()[0][1])
    def test_gui_experience(self):
        import tkinter as tk
        from packsmith import ui
        with patch.object(ui,'settings',return_value={}),patch.object(ui,'save_settings'),patch.object(ui,'known_instances',return_value=[]),patch.object(ui.App,'setup_desktop'),patch.object(ui.App,'setup_drop'),patch.object(ui,'Session',side_effect=lambda:cg.Session(self.root/'session.bin')):
            try:
                app=ui.App();app.prism_loaded=True
            except tk.TclError as e:
                if 'display' in str(e).lower():self.skipTest('GUI benötigt Display')
                raise
            try:
                app.update()
                for name in design.THEMES:
                    app.theme.set(name);app.apply_theme();app.update_idletasks()
                app.chats=Chats(self.root,self.root/'data');app.chats.append('user','Meine Nachricht');app.chats.append('assistant','| Mod | Status |\n| --- | --- |\n| Test | Aktiv |')
                app.render_chat();app.update_idletasks()
                content=app.chat.get('1.0','end');self.assertIn('Meine Nachricht',content);self.assertIn('Mod',content);self.assertIn('Status',content)
                self.assertEqual(app.chat.window_names(),())
                self.assertFalse(app.simple_ui.get())
                self.assertTrue(app.style.layout('TButton')[0][0].startswith('PacksmithV182.'))
                im=app.round_assets['TButtonnormal'];rgb=lambda c:tuple(int(c[i:i+2],16) for i in (1,3,5))
                self.assertEqual(im.get(0,0),rgb(app.bg));self.assertEqual(im.get(14,14),rgb(app.panel))
                self.assertTrue(app.chat.image_names());self.assertEqual(app.chat.window_names(),())
                self.assertEqual(app.chat_shell.radius,26);self.assertEqual(app.composer_shell.radius,26)
                start=app.chat.tag_ranges('user_message')[0]
                app.chat.tag_add('sel',start,str(start)+'+5c');self.assertEqual(app.chat.get('sel.first','sel.last'),'Meine')
                self.assertTrue(app.chat.tag_ranges('md_table_header'))
                self.assertTrue(any(x[0]=='table' and x[3]=='Mod\tStatus\nTest\tAktiv' for x in app.copy_regions))
                app.simple_ui.set(True);app.apply_theme();app.render_chat()
                self.assertIn('Mod  │  Status',app.chat.get('1.0','end'))
                self.assertEqual(app.table_tags,[]);self.assertFalse(app.chat.image_names())
                app.simple_ui.set(False);app.apply_theme();app.render_chat()
                for n in range(80):app.chats.append('assistant',f'Older {n}\n| Mod | Status |\n| --- | --- |\n| Test | Aktiv |')
                app.chat.yview_moveto(0)
                app.render_chat()
                self.assertEqual(app.chat_first,66)
                self.assertNotIn('Older 0\n',app.chat.get('1.0','end'))
                self.assertIn('Older 79',app.chat.get('1.0','end'))
                self.assertEqual(app.chat.window_names(),())
                app.older_chat();self.assertIn('Older 55',app.chat.get('1.0','end'))
                app.update_idletasks();app.chat.yview_moveto(0);app.update_idletasks()
                first=app.chat_first;anchor=app.chat.index('@0,0')
                app.chats.append('assistant','Incremental arrival');app.render_chat();app.update_idletasks()
                self.assertEqual(app.chat_first,first);self.assertEqual(app.chat.index('@0,0'),anchor)
                app.toggle_sidebar();self.assertTrue(app.chat_sidebar.winfo_manager())
                app.ws=core.Workspace(self.root);app.ws.stage_text('config/old.json','{}');app.job_pending=dict(app.ws.pending)
                app.job_cancel=cg.CancelToken();app.begin_work();app.update_work('Download',5,10);self.assertEqual(app.work_percent.get(),'50 %')
                app.stop_chat();self.assertTrue(app.job_cancel.is_set())
                app.ws.stage_text('config/new.json','{}');app.events.put(('done',lambda v:self.fail('cancelled callback'),None));app.poll()
                self.assertEqual(set(app.ws.pending),{'config/old.json'});self.assertIsNone(app.job_cancel)
                app.chat.yview_moveto(0);app.update_idletasks();anchor=app.chat.index('@0,0')
                app.show_live('live text');app.update_idletasks();self.assertIn('live text',app.chat.get('1.0','end'));self.assertEqual(app.chat.index('@0,0'),anchor)
            finally:app.destroy()


    def test_table_layout_wraps_and_aligns(self):
        rows=[['Mod','Beschreibung'],['VeryLongModName'*5,'Viele Wörter für die Beschreibung'],['A','B']]
        stops,lines=chat_format.table_layout(rows,len,160)
        self.assertEqual(len(stops),2)
        self.assertLess(stops[0],stops[1])
        self.assertTrue(all('\t│\t' in line for row in lines for line in row))
        self.assertEqual(''.join(line.split('\t│\t')[0] for line in lines[1]),rows[1][0])


    def test_user_lines_preserve_text(self):
        for text in ['  mehrere   Leerzeichen bleiben  ','x'*120,'a b c d e f g','Zeile eins\n\nZeile zwei']:
            wrapped=chat_format.user_lines(text,len,12)
            self.assertTrue(all(len(line)<=12 for line in wrapped))
            self.assertEqual(''.join(wrapped),text.replace('\n',''))
