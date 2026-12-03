import tempfile,unittest,zipfile,io,json
from pathlib import Path
from unittest.mock import patch
from packsmith import core,knowledge
from packsmith.services import Assistant
from packsmith.chatgpt import Session

class ReviewTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.root=Path(d.name);(self.root/'mods').mkdir();(self.root/'config').mkdir()
        self.w=core.Workspace(self.root,self.root/'backups')
    def test_partial_apply_and_discard(self):
        for name in ('a','b','c'):self.w.stage_text('config/'+name+'.json','{}')
        self.assertEqual(self.w.discard_selected(['config/b.json']),1)
        ident=self.w.apply(['config/a.json'])
        self.assertTrue((self.root/'config/a.json').is_file());self.assertFalse((self.root/'config/c.json').exists())
        self.assertEqual(set(self.w.pending),{'config/c.json'})
        self.w.discard_selected(['config/c.json']);self.w.restore(ident)
        self.assertFalse((self.root/'config/a.json').exists())
    def test_toggle_is_indivisible(self):
        p=self.root/'mods/example.jar'
        with zipfile.ZipFile(p,'w') as z:z.writestr('example','x')
        self.w.toggle(p.name)
        self.assertEqual(len(self.w.expanded_selection(['mods/example.jar'])),2)
        self.w.discard_selected(['mods/example.jar.disabled'])
        self.assertFalse(self.w.pending);self.assertTrue(p.exists())
        self.w.toggle(p.name);self.w.apply(['mods/example.jar'])
        self.assertFalse(p.exists());self.assertTrue((self.root/'mods/example.jar.disabled').exists())
    def test_metadata_in_history(self):
        self.w.stage_text('config/a.json','{}');c=self.w.pending['config/a.json'];c.meta={'name':'Example','action':'Bearbeiten'}
        n=self.w.apply()
        m=json.loads((self.w.backups/n/'manifest.json').read_text())
        self.assertEqual(m['changes'][0]['meta']['name'],'Example')
    def test_apply_rejects_external_changes(self):
        self.w.stage_text('config/a.json','{}');(self.root/'config/a.json').write_text('external')
        with self.assertRaises(ValueError):self.w.apply(['config/a.json'])
        self.assertIn('config/a.json',self.w.pending)
    def test_reference_and_no_reddit_scraping(self):
        a=Assistant(self.w,None,Session(self.root/'session.bin'),'model')
        self.assertIn('kubejs.com',a.execute('knowledge_reference',{'topic':'kubejs'})[0]['url'])
        with patch.object(knowledge,'fetch') as req:
            result=a.execute('reddit_research_link',{'query':'sodium stutter'});self.assertIn('reddit.com',result['url']);req.assert_not_called()
        with self.assertRaises(ValueError):knowledge.read_doc('https://localhost/config')
    def test_issue_query_and_document(self):
        with patch.object(knowledge,'fetch',return_value=b'{"items":[{"title":"Test","body":"details","html_url":"https://github.com/x/y/issues/1"}]}'):
            self.assertEqual(knowledge.issues('x/y','mixin')[0]['title'],'Test')
        with patch.object(knowledge,'fetch',return_value=b'<html><script>hidden</script><p>Example</p></html>'):
            doc=knowledge.read_doc('https://kubejs.com/wiki/tutorials/recipes');self.assertIn('Example',doc['text']);self.assertNotIn('hidden',doc['text'])
    def test_gui_review_selection(self):
        import tkinter as tk
        from packsmith import ui
        with patch.object(ui,'settings',return_value={}),patch.object(ui,'save_settings'),patch.object(ui.App,'setup_desktop'),patch.object(ui,'Session',side_effect=lambda:Session(self.root/'session.bin')):
            try:
                app=ui.App();app.prism_loaded=True
            except tk.TclError as e:
                if 'display' in str(e).lower():self.skipTest('GUI benötigt Display')
                raise
            try:
                app.ws=self.w;self.w.stage_text('config/a.json','{}');self.w.stage_text('config/b.json','{}')
                app.review();app.mark_change('config/a.json');self.assertEqual(app.marked,{'config/a.json'})
                with patch.object(ui.messagebox,'askyesno',return_value=True):app.discard_selected()
                self.assertEqual(set(self.w.pending),{'config/b.json'})
                app.offered=app.snapshot();app.render_chat_actions()
                buttons=[w.cget('text') for row in app.chat_actions.winfo_children() for w in row.winfo_children() if isinstance(w,ui.ttk.Button)]
                self.assertIn('Ja, anwenden & sichern',buttons)
                self.w.stage_text('config/c.json','{}');app.review()
                self.assertFalse(any(isinstance(w,ui.ttk.Button) and w.cget('text')=='Ja, anwenden & sichern' for row in app.chat_actions.winfo_children() for w in row.winfo_children()))
            finally:app.destroy()

    def test_dependency_selection_is_safe(self):
        for name in ('a','b'):
            data=io.BytesIO()
            with zipfile.ZipFile(data,'w') as z:z.writestr('example',name)
            self.w.stage_asset('mods/'+name+'.jar',data.getvalue(),'Test')
        self.w.pending['mods/a.jar'].meta={'required_paths':['mods/b.jar']}
        self.assertEqual(self.w.expanded_selection(['mods/a.jar']),{'mods/a.jar'})
        with self.assertRaisesRegex(ValueError,'Pflichtabhängigkeit'):self.w.apply(['mods/a.jar'])
        self.w.apply(['mods/b.jar']);self.w.apply(['mods/a.jar'])
        self.assertTrue((self.root/'mods/a.jar').exists())
    def test_web_search_uses_plan_and_citations(self):
        from packsmith.chatgpt import DIRECT, PlanError
        session=Session(self.root/'session.bin')
        session.data['active']='test';session.data['profiles']['test']={'access_token':'oauth-test','scopes':[DIRECT],'credits_confirmed':True}
        a=Assistant(self.w,None,session,'model')
        end={'output':[{'type':'message','content':[{'type':'output_text','text':'Ein Erfahrungsbericht.','annotations':[{'type':'url_citation','url':'https://www.reddit.com/r/feedthebeast/comments/example/'}]}]}]}
        with patch.object(session,'response',return_value=end) as request:
            self.assertIn('reddit.com',a.ask('Community'))
            self.assertIn({'type':'web_search'},request.call_args.args[3])
        with patch.object(session,'response',side_effect=[PlanError(400,'subscription_sharing_unsupported_capability'),end]) as request:
            self.assertIn('Websuche für dieses Modell',a.ask('Community'))
            self.assertNotIn({'type':'web_search'},request.call_args.args[3])
        with patch.object(session,'response',side_effect=PlanError(429,'subscription_sharing_usage_limit_exceeded')) as request:
            with self.assertRaises(PlanError):a.ask('Community')
            self.assertEqual(request.call_count,1)
