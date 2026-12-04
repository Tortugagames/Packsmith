import json,tempfile,unittest,zipfile,hashlib
from pathlib import Path
from unittest.mock import patch
from packsmith import sources,prism,curseforge

def jar(path,mid,requires=()):
    with zipfile.ZipFile(path,'w') as z:
        z.writestr('fabric.mod.json',json.dumps({'id':mid,'name':mid,'version':'1','depends':{x:'*' for x in requires}}))

def fetch(uid):
    return {'net.minecraft':[{'version':'1.20.1','type':'release'}],'net.fabricmc.intermediary':[{'version':'1.20.1'}],'net.fabricmc.fabric-loader':[{'version':'0.16.0','type':'release'}]}[uid]

class SourceTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.root=Path(t.name).resolve();self.game=self.root/'Pack';self.game.mkdir();(self.game/'mods').mkdir()
        self.inst=prism.Instance('Pack','Pack',self.game,self.game,'1.20.1','fabric','0.16.0',2)
        jar(self.game/'mods'/'demo.jar','demo',['dep']);jar(self.game/'mods'/'dep.jar','dep')
    def test_local_first_and_creation(self):
        rows=[]
        with patch.object(sources.Catalog,'mr',side_effect=AssertionError('No network needed')):
            plan=sources.unified_plan('New',[('Modrinth','demo')],'1.20.1','fabric',instances=[self.inst],report=rows,fetch=fetch)
        self.assertEqual(len(plan.files),2);self.assertEqual(rows[0]['provider'],'Lokal')
        data=self.root/'prism';data.mkdir();root=data/'instances';root.mkdir()
        (data/'prismlauncher.cfg').write_text('InstanceDir=instances\n')
        conn=prism.Connection('',str(data),str(root))
        with patch.object(prism,'request',side_effect=AssertionError('No download')):
            out=prism.create(conn,plan)
        self.assertEqual(out.mods,2);self.assertEqual(len(list((self.game/'mods').iterdir())),2)
        self.assertEqual(len(list(root.iterdir())),1)
        jar(self.game/'mods'/'demo.jar','different')
        with self.assertRaisesRegex(ValueError,'Prüfsumme'):prism.create(conn,plan)
        self.assertEqual(len(list(root.iterdir())),1)
    def test_missing_preserved(self):
        rows=[]
        with patch.object(sources,'exact_project',return_value=None):
            with self.assertRaises(prism.PlanCheckError):
                sources.unified_plan('New',[('Modrinth','notfound'),('CurseForge','123')],'1.20.1','fabric',instances=[self.inst],report=rows,fetch=fetch)
        self.assertEqual([x['token'] for x in rows],['notfound','cf:123']);self.assertTrue(all(not x['ok'] for x in rows))
    def test_keyless_cf_identity_and_modrinth_candidate(self):
        rows=[];project={'id':'abc','slug':'example-mod','title':'Example Mod','project_type':'mod'}
        with patch.object(sources.Catalog,'cf',side_effect=AssertionError('No CurseForge API')),patch.object(sources,'exact_project',return_value=project) as find,patch.object(sources.Catalog,'plan') as download:
            with self.assertRaises(prism.PlanCheckError) as err:
                sources.unified_plan('New',[('CurseForge','123')],'1.20.1','fabric',instances=[self.inst],report=rows,fetch=fetch,names={'cf:123':'Example Mod'})
            find.assert_called_once();download.assert_not_called()
            self.assertEqual(rows[0]['name'],'Example Mod');self.assertFalse(rows[0]['ok']);self.assertEqual(rows[0]['candidate'],'abc')
            self.assertEqual(err.exception.partial_plan.files,())
        self.assertFalse(sources.cf_link_confirmed(project,'123'))
        self.assertTrue(sources.cf_link_confirmed({**project,'link_urls':{'curseforge':{'url':'https://www.curseforge.com/projects/123'}}},'123'))
        self.assertFalse(sources.cf_link_confirmed({**project,'source_url':'https://evil.example/projects/123'},'123'))
        self.assertTrue(sources.cf_link_confirmed({'body':'[CurseForge](https://www.curseforge.com/minecraft/mc-mods/projecte)'},'226410'))
    def test_keyless_cf_local_prism_index(self):
        path=self.game/'mods'/'demo.jar';idx=self.game/'mods'/'.index';idx.mkdir()
        (idx/'demo.pw.toml').write_text('name = "demo"\nfilename = "demo.jar"\nx-prismlauncher-mc-versions = ["1.20.1"]\nx-prismlauncher-loaders = ["fabric"]\n[download]\nhash-format = "sha256"\nhash = "'+hashlib.sha256(path.read_bytes()).hexdigest()+'"\n[update.curseforge]\nproject-id = 123\nfile-id = 456\n')
        rows=[]
        with patch.object(sources.Catalog,'cf',side_effect=AssertionError('No CurseForge API')),patch.object(sources.Catalog,'mr',side_effect=AssertionError('Local source sufficient')):
            plan=sources.unified_plan('New',[('CurseForge','123')],'1.20.1','fabric',instances=[self.inst],report=rows,fetch=fetch)
        self.assertEqual(len(plan.files),2);self.assertEqual(rows[0]['provider'],'Lokal');self.assertEqual(rows[0]['name'],'demo')
    def test_metadata_fallback(self):
        (self.game/'minecraftinstance.json').write_text('{broken')
        out=curseforge.inspect_instance(self.game)
        self.assertEqual(out.minecraft,'unbekannt');self.assertEqual(out.mods,2)
    def test_manifest(self):
        source=self.root/'original.zip'
        sources.write_manifest(source,'Pack','1.20.1','fabric','0.16.0',{123:456})
        self.assertEqual(sources.manifest_pairs(source,'1.20.1','fabric','0.16.0'),{123:456})
        with self.assertRaises(ValueError):sources.manifest_pairs(source,'1.21','fabric','0.16.0')
        with self.assertRaises(FileExistsError):sources.write_manifest(source,'Pack','1.20.1','fabric','0.16.0',{123:456})
    def test_github_strict(self):
        info={'source_url':'https://github.com/owner/repo','id':'abc'}
        asset={'name':'demo-fabric-1.20.1.jar','digest':'sha256:'+'a'*64,'browser_download_url':'https://github.com/owner/repo/releases/download/v1/demo-fabric-1.20.1.jar','size':20,'state':'uploaded'}
        with patch.object(sources,'api',return_value=[{'assets':[asset],'tag_name':'v1'}]):
            self.assertEqual(sources.github_file(info,'1.20.1','fabric')['provider'],'GitHub')
            self.assertIsNone(sources.github_file(info,'1.20.2','fabric'))

    def test_profile_image_folder_and_stamp(self):
        from packsmith import launcher_art
        (self.game/'profileImage').mkdir()
        png=launcher_art.rgba_png(1,1,b'\xff\x00\x00\xff')
        (self.game/'profileImage'/'avatar.png').write_bytes(png)
        self.assertEqual(curseforge.local_icon(self.inst,curseforge.Connection(str(self.root))),png)
        with patch.object(sources.prism,'discover',return_value=None),patch.object(sources.prism,'instances',return_value=[self.inst]),patch.object(sources.curseforge,'discover',return_value=None),patch.object(sources.curseforge,'instances',return_value=[]):
            before=sources.source_stamp({})
            jar(self.game/'mods'/'new.jar','new')
            self.assertNotEqual(before,sources.source_stamp({}))

    def test_merge_identical_local_remote(self):
        file=self.game/'mods'/'demo.jar'
        data=file.read_bytes()
        local={'path':'mods/demo.jar','hashes':{'sha256':hashlib.sha256(data).hexdigest()},'local_path':str(file),'provider':'Lokal','expected_ids':['demo']}
        remote={'path':'mods/demo.jar','hashes':{'sha512':hashlib.sha512(data).hexdigest()},'provider':'Modrinth','project':'abc','version':'v1'}
        out=sources.merge_identical(local,remote)
        self.assertEqual(out['provider'],'Modrinth');self.assertEqual(out['local_path'],str(file));self.assertEqual(len(out['hashes']),2)
        with self.assertRaises(ValueError):sources.merge_identical(local,{**remote,'hashes':{'sha512':'0'*128}})
    def test_inferred_target_preserves_missing(self):
        rows=[]
        with patch.object(prism,'make_plan',side_effect=prism.PlanCheckError('Mod nicht gefunden',[])),patch.object(sources,'exact_project',return_value=None):
            with self.assertRaises(prism.PlanCheckError) as err:
                sources.unified_plan('New',[('Modrinth','demo'),('CurseForge','123')],instances=[self.inst],report=rows,fetch=fetch)
        self.assertEqual(err.exception.target,('1.20.1','fabric','0.16.0'))
        self.assertTrue(rows[0]['ok']);self.assertFalse(rows[1]['ok'])
    def test_prism_manifest_handoff(self):
        data=self.root/'prism';data.mkdir();root=data/'instances';root.mkdir()
        (data/'prismlauncher.cfg').write_text('InstanceDir=instances\n')
        conn=prism.Connection('',str(data),str(root));file=self.root/'handoff.zip'
        sources.write_manifest(file,'Pack','1.20.1','fabric','0.16.0',{123:456})
        with patch.object(prism.Connection,'command',return_value=['prism','--dir',str(data)]),patch.object(prism.subprocess,'Popen') as launch:
            prism.import_manifest(conn,file)
            launch.assert_called_once_with(['prism','--dir',str(data),'--import',str(file)],shell=False)
        with zipfile.ZipFile(file,'a') as z:z.writestr('unexpected.jar',b'no')
        with self.assertRaises(ValueError):prism.import_manifest(conn,file)
