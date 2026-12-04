"""Prism Studio regression tests. Network and launcher execution are simulated."""
import hashlib,io,json,os,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch,Mock
from packsmith import prism,core
from packsmith.chatgpt import Session

def jar(modid='demo'):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:z.writestr('fabric.mod.json',json.dumps({'id':modid,'name':modid,'version':'1.0','depends':{}}))
    return buf.getvalue()

def entry(blob,name='demo.jar',pid='demo'):
    return {'path':'mods/'+name,'project':pid,'version':'ver-'+pid,'display_version':'1.0','provider':'Modrinth','url':'https://cdn.modrinth.com/test/'+name,'hashes':{'sha512':hashlib.sha512(blob).hexdigest()},'depends':[],'required_paths':[]}

def meta(uid):
    return {'net.minecraft':[{'version':'1.21.1','type':'release'},{'version':'1.20.1','type':'release'},{'version':'snapshot','type':'snapshot'}],
            'net.fabricmc.intermediary':[{'version':'1.20.1'},{'version':'1.21.1'}],
            'net.fabricmc.fabric-loader':[{'version':'0.16.0','type':'release','recommended':True,'requires':[{'uid':'net.fabricmc.intermediary'}]}],
            'net.minecraftforge':[{'version':'47.3.0','recommended':True,'requires':[{'uid':'net.minecraft','equals':'1.20.1'}]},{'version':'51.0.0','requires':[{'uid':'net.minecraft','equals':'1.21.1'}]}],
            'net.neoforged':[], 'org.quiltmc.quilt-loader':[]}[uid]

class PrismTests(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup)
        self.data=Path(td.name).resolve();self.root=self.data/'instances';self.root.mkdir()
        (self.data/'prismlauncher.cfg').write_text('InstanceDir=instances\n',encoding='utf-8')
        self.conn=prism.Connection('',str(self.data),str(self.root))
    def existing(self,name='old',game=True):
        p=self.root/name;p.mkdir();(p/'instance.cfg').write_text('name=Old Pack\nInstanceType=OneSix\n')
        (p/'mmc-pack.json').write_text(json.dumps({'formatVersion':1,'components':[{'uid':'net.minecraft','version':'1.20.1'},{'uid':'net.minecraftforge','version':'47.3.0'}]}))
        if game:
            (p/'.minecraft'/'mods').mkdir(parents=True);(p/'.minecraft'/'mods'/'old.jar.disabled').write_bytes(b'old')
            (p/'.minecraft'/'saves').mkdir();(p/'.minecraft'/'saves'/'world.txt').write_text('keep')
        return p
    def plan(self,files=()):
        return prism.Plan('New Pack','1.20.1','fabric','0.16.0',(),tuple(files))
    def test_discovery_and_start_id(self):
        old=self.existing();empty=self.existing('empty',False)
        (self.root/'invalid').mkdir()
        c=prism.discover({'prism_data':str(self.data)})
        self.assertEqual(Path(c.instances),self.root)
        items=prism.instances(c);self.assertEqual({i.id for i in items},{'old','empty'})
        i=next(i for i in items if i.id=='old');self.assertEqual((i.name,i.minecraft,i.loader,i.loader_version,i.mods),('Old Pack','1.20.1','forge','47.3.0',1))
        self.assertEqual(i.game,old/'.minecraft')
        with patch.object(prism.Connection,'command',return_value=['prism','--dir',str(self.data)]),patch.object(prism.subprocess,'Popen') as launch:
            prism.launch(c,i);launch.assert_called_once_with(['prism','--dir',str(self.data),'--launch','old'],shell=False)
        self.assertEqual(prism.log_snapshot(empty/'minecraft'),{})
    def test_custom_path_and_wrong_root(self):
        other=self.data/'custom instances';other.mkdir()
        (self.data/'prismlauncher.cfg').write_text('InstanceDir='+str(other)+'\n',encoding='utf-8')
        c=prism.discover({'prism_data':str(self.data)})
        self.assertEqual(prism.checked_root(c),other)
        with self.assertRaises(ValueError):prism.create(self.conn,self.plan())
        self.assertEqual(list(self.root.iterdir()),[])
    def test_recommend_common_versions(self):
        rows={'a':[{'version_type':'release','game_versions':['1.20.1','1.21.1'],'loaders':['fabric','forge']}],
              'b':[{'version_type':'release','game_versions':['1.20.1'],'loaders':['fabric']}]}
        def mr(path,**kwargs):
            parts=path.split('/');p=parts[1]
            return rows[p] if len(parts)==3 else {'id':p,'title':p.upper(),'project_type':'mod'}
        with patch.object(prism.Catalog,'mr',side_effect=mr):
            g,l,lv,projects=prism.recommend([('Modrinth','a'),('Modrinth','b')],fetch=meta)
            self.assertEqual((g,l,lv),('1.20.1','fabric',['0.16.0']))
            with self.assertRaises(ValueError):prism.recommend([('Modrinth','a'),('Modrinth','b')],mc='1.21.1',fetch=meta)
        self.assertEqual(prism.loader_choices('1.20.1','forge',meta),['47.3.0'])
        self.assertEqual(prism.loader_choices('1.21.1','forge',meta),['51.0.0'])
    def test_plan_merges_dependencies_and_blocks_conflict(self):
        blob=jar();dep=entry(blob,'dep.jar','dep');a=entry(blob,'a.jar','a');b=entry(blob,'b.jar','b')
        def mr(path,**kwargs):return {'dependencies':[]}
        with patch.object(prism,'recommend',return_value=('1.20.1','fabric',['0.16.0'],[('Modrinth','a','A'),('Modrinth','b','B')])),patch.object(prism.Catalog,'plan',side_effect=[[dep,a],[dep,b]]),patch.object(prism.Catalog,'mr',side_effect=mr):
            plan=prism.make_plan('New Pack',[]);self.assertEqual(len(plan.files),3)
        with patch.object(prism,'recommend',return_value=('1.20.1','fabric',['0.16.0'],[('Modrinth','a','A'),('Modrinth','b','B')])),patch.object(prism.Catalog,'plan',side_effect=[[a],[b]]),patch.object(prism.Catalog,'mr',return_value={'dependencies':[{'dependency_type':'incompatible','project_id':'b'}]}):
            with self.assertRaisesRegex(ValueError,'Modkonflikt'):prism.make_plan('New Pack',[])
    def test_create_and_preserve_existing(self):
        old=self.existing();blob=jar()
        with patch.object(prism,'request',return_value=blob) as get:
            result=prism.create(self.conn,self.plan([entry(blob)]))
        self.assertEqual(result.minecraft,'1.20.1');self.assertEqual(result.loader,'fabric');self.assertEqual(result.mods,1)
        self.assertEqual((result.game/'mods'/'demo.jar').read_bytes(),blob)
        self.assertEqual((old/'.minecraft'/'saves'/'world.txt').read_text(),'keep')
        self.assertEqual((old/'.minecraft'/'mods'/'old.jar.disabled').read_bytes(),b'old')
        self.assertTrue((result.folder/'instance.cfg').is_file());self.assertNotEqual(result.folder,old)
        self.assertEqual(len(list(self.root.iterdir())),2)
    def test_failed_install_keeps_no_visible_instance(self):
        old=self.existing();blob=jar()
        with patch.object(prism,'request',return_value=b'wrong'):
            with self.assertRaisesRegex(ValueError,'Prüfsumme'):prism.create(self.conn,self.plan([entry(blob)]))
        self.assertEqual(list(self.root.iterdir()),[old])
        f=entry(blob,'../escape.jar')
        with patch.object(prism,'request',return_value=blob) as get:
            with self.assertRaises(ValueError):prism.create(self.conn,self.plan([f]))
            get.assert_not_called()
        self.assertEqual(list(self.root.iterdir()),[old])
    def test_duplicate_mod_id_rollback(self):
        blob=jar()
        other=io.BytesIO(blob)
        with zipfile.ZipFile(other,'a') as z:z.writestr('different-content.txt','different JAR, same runtime ID and version')
        changed=other.getvalue()
        self.assertNotEqual(hashlib.sha256(blob).digest(),hashlib.sha256(changed).digest())
        old=self.existing()
        with patch.object(prism,'request',side_effect=[blob,changed]):
            with self.assertRaisesRegex(ValueError,r'(?s)Doppelte Mod-ID: demo.*a\.jar.*b\.jar'):
                prism.create(self.conn,self.plan([entry(blob,'a.jar','a'),entry(changed,'b.jar','b')]))
        self.assertEqual(list(self.root.iterdir()),[old])
        self.assertEqual((old/'.minecraft'/'saves'/'world.txt').read_text(),'keep')
    def test_identical_mod_id_deduplicates(self):
        blob=jar()
        with patch.object(prism,'request',return_value=blob):
            result=prism.create(self.conn,self.plan([entry(blob,'a.jar','a'),entry(blob,'b.jar','b')]))
        self.assertEqual(result.mods,1)
        self.assertEqual(list((result.game/'mods').glob('*.jar')),[result.game/'mods'/'a.jar'])
        self.assertEqual((result.game/'mods'/'a.jar').read_bytes(),blob)
    def test_link_protection(self):
        old=self.existing()
        try:(self.root/'linked').symlink_to(old,target_is_directory=True)
        except (OSError,NotImplementedError):self.skipTest('Symlinks not available')
        self.assertEqual([x.id for x in prism.instances(self.conn)],['old'])
        with self.assertRaises(ValueError):prism.safe_dir(self.root/'linked')
    def test_log_report_only_changed(self):
        game=self.existing()/'.minecraft';logs=game/'logs';logs.mkdir()
        (logs/'old.log').write_text('OutOfMemoryError old')
        p=logs/'latest.log';p.write_text('old')
        before=prism.log_snapshot(game)
        self.assertIn('keine neuen',prism.test_report(game,before))
        p.write_text('Caused by: NoClassDefFoundError demo')
        report=prism.test_report(game,before)
        self.assertIn('NoClassDefFoundError',report);self.assertNotIn('old.log',report);self.assertIn('beweist keinen',report)
    def test_concept_single_plan_request(self):
        s=Mock();s.ready=True;s.response.return_value={'output':[{'type':'message','content':[{'type':'output_text','text':json.dumps({'name':'Pack','concept':'Tech','mods':['create','https://bad']})}]}]}
        result=prism.concept(s,'selected-model','Tech')
        self.assertEqual(result['mods'],['create']);self.assertEqual(s.response.call_count,1)
        self.assertEqual(s.response.call_args.args[0],'selected-model');self.assertEqual(s.response.call_args.args[3],[])
        s.ready=False
        with self.assertRaises(ValueError):prism.concept(s,'selected-model','Tech')
        self.assertEqual(s.response.call_count,1)
    def test_gui_preview_confirmation_and_themes(self):
        import tkinter as tk
        from packsmith import ui,design
        self.existing()
        with patch.object(ui,'settings',return_value={}),patch.object(ui,'save_settings'),patch.object(ui,'known_instances',return_value=[]),patch.object(ui.App,'setup_desktop'),patch.object(ui,'Session',side_effect=lambda:Session(self.data/'session.bin')):
            try:
                app=ui.App();app.prism_loaded=True
            except tk.TclError as e:
                if 'display' in str(e).lower():self.skipTest('GUI requires display')
                raise
            try:
                app.update()
                app.prism_loaded=True;app.prism_connection=self.conn;app.prism_rows=prism.instances(self.conn)
                app.nb.select(app.prism_tab);app.update();app.prism_render()
                self.assertEqual(len(app.prism_cards.rows),1);self.assertEqual(app.prism_cards.winfo_children(),[])
                for theme in design.THEMES:
                    app.theme.set(theme);app.apply_theme();app.prism_render()
                    self.assertFalse(app.simple_ui.get())
                app.prism_show_form();app.prism_name.set('New Pack')
                with patch.object(app,'task',side_effect=lambda title,work,done:done(work())),patch.object(prism,'make_plan',return_value=self.plan()):
                    app.prism_prepare()
                self.assertTrue(app.prism_create_button.instate(['!disabled']))
                with patch.object(ui.messagebox,'askyesno',return_value=False),patch.object(prism,'create') as create:
                    app.prism_create();create.assert_not_called()
                app.prism_projects.set('another');self.assertIsNone(app.prism_plan)
                self.assertTrue(app.prism_create_button.instate(['disabled']))
            finally:app.destroy()
