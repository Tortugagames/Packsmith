"""Workspace, draft, catalog failure and native graphic regressions."""
import copy,json,tempfile,unittest,os,urllib.error
from pathlib import Path
from unittest.mock import patch,Mock
from packsmith import core,prism,services,chat_format,visuals,design,chatgpt as cg
from packsmith.chats import Chats

class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.root=Path(td.name).resolve()
    def test_http_source_and_missing_projects(self):
        url='https://api.modrinth.com/v2/project/missing'
        with patch.object(services.urllib.request,'build_opener') as opener:
            opener.return_value.open.side_effect=urllib.error.HTTPError(url,404,'Not Found',{},None)
            with self.assertRaises(services.CatalogHTTPError) as cm:services.request(url)
            self.assertEqual(cm.exception.status,404);self.assertIn('Modrinth',str(cm.exception));self.assertNotIn('Modell',str(cm.exception))
        def mr(path,**kwargs):
            if path=='project/missing':raise services.CatalogHTTPError(404,'api.modrinth.com')
            if path.endswith('/version'):return [{'version_type':'release','game_versions':['1.20.1'],'loaders':['forge']}]
            pid=path.split('/')[1];return {'id':pid,'title':pid.upper(),'project_type':'mod'}
        report=[];fetch=Mock()
        with patch.object(prism.Catalog,'mr',side_effect=mr),self.assertRaises(prism.PlanCheckError) as exc:
            prism.recommend([('Modrinth','a'),('Modrinth','missing'),('Modrinth','b')],fetch=fetch,report=report)
        self.assertIn('missing',str(exc.exception));self.assertIn('nicht gefunden',str(exc.exception));self.assertEqual([r['ok'] for r in report],[True,False,True]);fetch.assert_not_called()
    def test_prism_metadata_error_context(self):
        with patch.object(prism,'api',side_effect=services.CatalogHTTPError(404,'meta.prismlauncher.org')):
            with self.assertRaisesRegex(ValueError,'net.minecraft'):prism.metadata('net.minecraft')
    def test_large_concept_and_sources(self):
        mods=['mod'+str(i) for i in range(80)]+['cf:289412','https://bad','mod0']
        s=Mock();s.ready=True;s.response.return_value={'output':[{'type':'message','content':[{'type':'output_text','text':json.dumps({'name':'Pack','concept':'Tech','mods':mods})}]}]}
        result=prism.concept(s,'model','Tech')
        self.assertEqual(len(result['mods']),81)
        self.assertEqual(len(prism.parse_projects(' '.join(result['mods']))),81)
        self.assertIn(('CurseForge','289412'),prism.parse_projects(' '.join(result['mods'])))
        self.assertGreaterEqual(prism.MAX_PLAN_FILES,512)
        with patch.object(prism.Catalog,'mr',return_value={'hits':[{'project_id':'abc','title':'Example'}]}),patch.object(prism.Catalog,'cf',return_value=[{'id':289412,'name':'FTB Quests'}]) as cf:
            rows,warnings=prism.catalog_search('quests','1.20.1','forge','test-key')
            self.assertEqual([x['token'] for x in rows],['abc','cf:289412']);self.assertFalse(warnings)
            self.assertEqual(cf.call_args.kwargs['params']['modLoaderType'],1)
            rows,warnings=prism.catalog_search('quests')
            self.assertEqual(len(rows),1);self.assertIn('Prism',warnings[0]);self.assertNotIn('API-Key',warnings[0])
            self.assertEqual(cf.call_count,1)
        with patch.object(prism.Catalog,'mr',return_value={'project_type':'mod','title':'Create','icon_url':'https://cdn.modrinth.com/test.png'}):
            row=prism.catalog_card('create')
            self.assertEqual(row['name'],'Create');self.assertIsNone(row['ok'])
            self.assertIn('cdn.modrinth.com',row['icon_url'])
    def test_keyless_legacy_cards_and_names(self):
        with patch.object(prism.Catalog,'cf',side_effect=AssertionError('No CurseForge API')) as cf,patch.object(prism.Catalog,'mr',side_effect=AssertionError('No network needed')):
            for pid,name in prism.LEGACY_CF_NAMES.items():
                row=prism.catalog_card('cf:'+pid)
                self.assertEqual(row['name'],name);self.assertIsNone(row['ok']);self.assertIn('Prism',row['status'])
            row=prism.catalog_card('cf:987654',names={'cf:987654':'Example Mod'})
            self.assertEqual(row['name'],'Example Mod');self.assertIsNone(row['ok'])
            self.assertEqual(prism.catalog_card('cf:987654')['name'],prism.UNKNOWN_CF)
            cf.assert_not_called()
        self.assertEqual(prism.clean_project_names({'cf:123':'123','cf:456':'Example','absent':'Other'},['cf:123','cf:456']),{'cf:456':'Example'})
        session=Mock();session.ready=True;session.response.return_value={'output':[{'type':'message','content':[{'type':'output_text','text':json.dumps({'name':'Pack','concept':'Tech','mods':['cf:123','create'],'mod_names':{'cf:123':'Example Mod','create':'Create'}})}]}]}
        result=prism.concept(session,'model','Tech')
        self.assertEqual(result['mod_names'],{'cf:123':'Example Mod','create':'Create'})
        session.response.assert_called_once()
    def test_numeric_graphics_and_limits(self):
        rows=[('A',1.,'1'),('B',2.,'2'),('C',3.,'3')]
        for theme in design.THEMES.values():
            bg,panel,fg,muted,accent,sel,line,ink,dark=theme
            for kind in ('chart','pie','line'):
                r=visuals.raster_chart(rows,kind,320,panel,line,fg,accent)
                self.assertEqual(len(r.data),r.w*r.h*3);self.assertTrue(r.ppm().startswith(b'P6\n'))
                self.assertNotEqual(r.data,bytearray(visuals.rgb(panel)*(r.w*r.h)))
        self.assertIsNone(visuals.raster_chart([('A',0.,'0')],'pie',320,'#ffffff','#aaaaaa','#111111','#558855'))
        self.assertIsNone(visuals.graph_layout([('A','B'),('B','A')]))
        self.assertEqual(visuals.graph_layout([('Ore','Dust'),('Ore','Slag'),('Dust','Ingot')])[1],[['Ore'],['Dust','Slag'],['Ingot']])
        fence=chr(96)*3
        blocks=list(chat_format.blocks(fence+'pie\nA | 10\nB | 2\n'+fence+'\n'+fence+'line\nA | 3\nB | 5\n'+fence+'\n'+fence+'graph\nOre | Dust\nOre | Slag\n'+fence))
        self.assertEqual([x[0] for x in blocks],['pie','line','graph'])
        self.assertIn('immer auf Englisch',services.SYSTEM)
    def test_workspace_draft_restart_and_reset(self):
        import tkinter as tk
        from packsmith import ui
        data=self.root/'data';game=self.root/'testpack';(game/'config').mkdir(parents=True)
        with patch.object(core,'APP_DIR',data),patch.object(ui,'APP_DIR',data),patch.object(ui,'known_instances',return_value=[]),patch.object(ui.App,'setup_desktop'),patch.object(ui.App,'start_saved_instance'),patch.object(ui,'Session',side_effect=lambda:cg.Session(data/'session.bin')):
            try:app=ui.App()
            except tk.TclError as e:
                if 'display' in str(e).lower():self.skipTest('GUI requires display')
                raise
            try:
                app.prism_loaded=True;app.update()
                self.assertEqual(app.nb.select(),str(app.prism_tab));self.assertFalse(app.project_nav.winfo_manager())
                app.nb.select(app.chat_tab);app.update();self.assertEqual(app.nb.select(),str(app.prism_tab))
                app.prism_show_form();app.update()
                self.assertEqual(app.nb.select(),str(app.create_tab));self.assertEqual(app.prism_chat_shell.radius,26);self.assertEqual(app.prism_composer_shell.radius,26)
                self.assertFalse(hasattr(app,'prism_advanced'));self.assertFalse(hasattr(app,'prism_mc_combo'))
                self.assertIn('Launcher',[app.sub.tab(tab,'text') for tab in app.sub.tabs()])
                self.assertGreaterEqual(app.prism_send_button.winfo_reqheight(),35)
                self.assertFalse(hasattr(app,'steps_text'))
                self.assertEqual(app.nav_buttons[str(app.create_tab)].cget('style'),'Selected.Create.Nav.TButton')
                self.assertTrue(app.nav_buttons[str(app.create_tab)].cget('image'))
                self.assertEqual(app.update_button.cget('style'),'Update.TButton')
                fake=Mock();fake.ready=True;fake.redact.side_effect=app.session.redact;app.model.set('test-model');app.prism_prompt.insert('1.0','Concept')
                with patch.object(app,'session',fake),patch.object(app,'task') as task,patch.object(ui.messagebox,'askyesno') as ask,patch.object(ui.messagebox,'showerror') as error:
                    app.prism_concept();error.assert_not_called();task.assert_called_once();ask.assert_not_called()
                app.prism_cancel=None;app.prism_concept_finished();app.prism_prompt.delete('1.0','end')
                app.prism_name.set('Expert Pack');app.prism_projects.set('create');app.prism_names={'create':'Create'};app.prism_mc.set('1.20.1');app.prism_loader.set('forge');app.prism_lv.set('47.3.0')
                app.prism_messages=[{'role':'user','content':'Technik'},{'role':'assistant','content':'Create und Quests'}]
                app.prism_prompt.insert('1.0','Noch mehr Quests');app.prism_schedule_draft()
                signal=tk.BooleanVar(master=app);app.after(500,lambda:signal.set(True));app.wait_variable(signal)
                saved=core.settings()['prism_draft'];self.assertEqual(saved['name'],'Expert Pack');self.assertEqual(saved['messages'][-1]['content'],'Create und Quests')
                self.assertNotIn('plan',saved);self.assertEqual(saved['mod_names'],{'create':'Create'})
                def descendants(widget):
                    for child in widget.winfo_children():
                        yield child;yield from descendants(child)
                labels=[str(x.cget('text')) for x in descendants(app.prism_form) if 'text' in x.keys()]
                self.assertNotIn('Manifest aus Export…',labels);self.assertNotIn('Manifest in Prism…',labels)
                self.assertTrue(callable(app.prism_manifest))
            finally:app.destroy()
            app=ui.App()
            try:
                app.prism_loaded=True;app.update();app.prism_show_form();app.update()
                self.assertEqual(app.prism_inputs(),('Expert Pack','create','1.20.1','forge','47.3.0'));self.assertEqual(app.prism_names,{'create':'Create'})
                self.assertEqual(app.prism_prompt.get('1.0','end-1c'),'Noch mehr Quests');self.assertEqual(len(app.prism_messages),2)
                self.assertIsNone(app.prism_plan);self.assertTrue(app.prism_create_button.instate(['disabled']))
                with patch.object(ui.messagebox,'askyesno',return_value=False):app.prism_reset_concept()
                self.assertEqual(app.prism_name.get(),'Expert Pack')
                with patch.object(ui.messagebox,'askyesno',return_value=True):app.prism_reset_concept()
                self.assertEqual(app.prism_inputs(),('Mein Modpack','','','Automatisch',''));self.assertEqual(app.prism_messages,[]);self.assertEqual(app.prism_names,{})
                self.assertEqual(app.prism_prompt.get('1.0','end-1c'),'');self.assertEqual(core.settings()['prism_draft']['projects'],'')
                with patch.object(app,'task',side_effect=lambda title,work,done:done(work())),patch.object(ui,'Chats',side_effect=lambda root:Chats(root,data)):
                    app.open_root(game)
                app.update()
                self.assertEqual(app.ws.root,game);self.assertEqual(app.nb.select(),str(app.chat_tab));self.assertTrue(app.project_nav.winfo_manager())
                app.nb.select(app.prism_tab);app.update();self.assertFalse(app.project_nav.winfo_manager());self.assertEqual(app.ws.root,game)
            finally:app.destroy()
    def test_card_viewport_wheel_drag_resize_and_rebuild(self):
        import tkinter as tk
        from packsmith import ui
        data=self.root/'data'
        with patch.object(ui,'settings',return_value={}),patch.object(ui,'save_settings'),patch.object(ui.App,'setup_desktop'),patch.object(ui.App,'start_saved_instance'),patch.object(ui,'Session',side_effect=lambda:cg.Session(data/'session.bin')):
            try:app=ui.App()
            except tk.TclError as e:
                if 'display' in str(e).lower():self.skipTest('GUI requires display')
                raise
            try:
                app.prism_loaded=True
                dialog=tk.Toplevel(app);dialog.geometry('640x420')
                view,cards=app.card_area(dialog);called=[]
                image=tk.PhotoImage(master=app,width=20,height=20);image.put('#447755',to=(0,0,20,20))
                rows=[design.CardRow(str(i),f'Mod {i}',('Forge · Aktiv',),[design.CardAction('Details',lambda n=i:called.append(n))],image) for i in range(600)]
                view.set_rows(rows);app.update()
                self.assertIs(view,cards);self.assertEqual(view.winfo_children(),[])
                self.assertEqual(len(view.rows),600);self.assertEqual(view.yview()[0],0.0)
                self.assertLess(view.yview()[1],1.0);self.assertLess(len(view.visible_rows),12)
                self.assertTrue(any(view.type(item)=='image' for item in view.find_all()))
                self.assertFalse(any(view.type(item)=='window' for item in view.find_all()))
                self.assertLess(len(view.find_all()),100)
                view.event_generate('<MouseWheel>',delta=-120);app.update()
                self.assertGreater(view.offset,0)
                view.scroll.event_generate('<MouseWheel>',delta=120);app.update()
                self.assertEqual(view.offset,0)
                view.event_generate('<MouseWheel>',delta=-30);app.update()
                self.assertGreater(view.offset,0);self.assertLess(view.offset,48)
                if app.tk.call('tk','windowingsystem')=='x11':
                    view.event_generate('<Button-5>');app.update();self.assertGreater(view.offset,48)
                    view.event_generate('<Button-4>');app.update();self.assertLess(view.offset,48)
                command=view.scroll.cget('command')
                for fraction in (.3,.8,.1,1.0):
                    app.tk.call(command,'moveto',fraction);app.update()
                    self.assertEqual(view.rows,rows)
                    self.assertEqual(tuple(map(float,view.scroll.get())),view.yview())
                    self.assertLess(len(view.find_all()),100)
                    self.assertTrue(all(view.starts[i+1]>view.offset and view.starts[i]<view.offset+view.extent for i in view.visible_rows))
                self.assertAlmostEqual(view.yview()[1],1.0)
                dialog.geometry('490x310');app.update();app.tk.call(command,'moveto',1.0);app.update()
                self.assertAlmostEqual(view.yview()[1],1.0)
                for theme in design.THEMES:
                    app.theme.set(theme);app.apply_theme();app.update()
                    app.tk.call(command,'moveto',.25);app.update()
                    self.assertGreater(view.offset,0);self.assertEqual(view.rows,rows)
                    self.assertEqual(view.cget('bg'),app.bg)
                    self.assertLess(len(view.find_all()),100)
                app.simple_ui.set(True);app.apply_theme();app.update()
                self.assertFalse(any(view.type(item)=='polygon' for item in view.find_all()))
                view.yview_moveto(0);app.update()
                i,j,x1,y1,x2,y2=view.hitboxes[0]
                view.event_generate('<Button-1>',x=int((x1+x2)/2),y=int((y1+y2)/2))
                view.event_generate('<ButtonRelease-1>',x=int((x1+x2)/2),y=int((y1+y2)/2));app.update()
                self.assertEqual(called,[0])
                app.busy=True;view.invoke(0,0);self.assertEqual(called,[0]);app.busy=False
                rows[0].actions[0].enabled=False;view.invoke(0,0);self.assertEqual(called,[0])
                view.select_row(599);app.update();self.assertAlmostEqual(view.yview()[1],1.0)
                with patch.object(app,'copy') as copy:view.copy_selected();copy.assert_called_once_with('Mod 599\nForge · Aktiv')
                view.set_rows([],'Keine Mods');app.update();self.assertEqual(view.yview(),(0.0,1.0))
                view.set_rows(rows[:20]);view.yview_moveto(1);app.update();self.assertAlmostEqual(view.yview()[1],1.0)
                for size in ('890x620','1240x780','950x640','1280x800'):
                    app.geometry(size);app.update()
                    self.assertEqual(app.nav_shell.winfo_children(),[app.nav_shell.body])
                view.request_render();dialog.destroy();app.update()
            finally:app.destroy()
    def test_raster_in_chat_all_themes(self):
        import tkinter as tk
        from packsmith import ui
        data=self.root/'data'
        with patch.object(ui,'settings',return_value={}),patch.object(ui,'save_settings'),patch.object(ui.App,'setup_desktop'),patch.object(ui.App,'start_saved_instance'),patch.object(ui,'Session',side_effect=lambda:cg.Session(data/'session.bin')):
            try:app=ui.App()
            except tk.TclError as e:
                if 'display' in str(e).lower():self.skipTest('GUI requires display')
                raise
            try:
                app.prism_loaded=True;app.ws=core.Workspace(self.root);app.chats=Chats(self.root,data)
                fence=chr(96)*3
                answer='\n'.join([fence+'chart\nA | 10\nB | 5\n'+fence,fence+'pie\nA | 10\nB | 5\n'+fence,fence+'line\nA | 10\nB | 5\n'+fence,fence+'graph\nOre | Dust\nOre | Slag\n'+fence,'| Mod | Status |\n| --- | --- |\n| Create | OK |'])
                app.chats.append('assistant',answer);app.prism_messages=[{'role':'assistant','content':answer}]
                app.nb.select(app.chat_tab);app.update()
                for theme in design.THEMES:
                    app.theme.set(theme);app.apply_theme();app.render_chat();app.update_idletasks()
                    self.assertGreaterEqual(len(app.chat._visual_refs),5);self.assertTrue(app.chat.image_names());self.assertEqual(app.chat.window_names(),())
                    self.assertTrue(any(x[3]=='A\t10\nB\t5' for x in app.copy_regions))
                    self.assertTrue(any(x[3]=='Ore\tDust\nOre\tSlag' for x in app.copy_regions))
                    self.assertGreaterEqual(len(app.prism_conversation._visual_refs),5)
                    self.assertEqual(app.prism_conversation.window_names(),());self.assertEqual(app.prism_conversation.cget('bg'),app.panel)
                app.simple_ui.set(True);app.apply_theme();app.render_chat();self.assertEqual(app.chat._visual_refs,[]);self.assertIn('Ore → Dust',app.chat.get('1.0','end'))
            finally:app.destroy()

    @unittest.skipUnless(os.environ.get('PACKSMITH_LIVE_CATALOG_TEST')=='1','Public catalog smoke test only in designated CI')
    def test_live_public_catalog(self):
        # Public, metadata-only; no user credentials, AI, JAR download or launcher execution.
        report=[]
        plan=prism.make_plan('CI Create Test',[('Modrinth','create')],'1.20.1','forge',report=report)
        self.assertEqual(plan.minecraft,'1.20.1');self.assertEqual(plan.loader,'forge');self.assertTrue(plan.files);self.assertTrue(all(r['ok'] for r in report))
        with self.assertRaises(services.CatalogHTTPError) as cm:
            services.Catalog('1.20.1','forge').mr('project/packsmith-ci-missing-project-6b4f1d8ae')
        self.assertEqual(cm.exception.status,404)
        print('LIVE CATALOG: Create 1.20.1 Forge plan and controlled HTTP 404 verified')
