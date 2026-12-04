import json,tempfile,unittest,zipfile,hashlib
from pathlib import Path
from unittest.mock import patch
from packsmith import sources,prism,curseforge

def jar(path,mid,requires=(),version='1'):
    with zipfile.ZipFile(path,'w') as z:
        z.writestr('fabric.mod.json',json.dumps({'id':mid,'name':mid,'version':version,'depends':{x:'*' for x in requires}}))

def fetch(uid):
    return {'net.minecraft':[{'version':'1.20.1','type':'release'}],'net.fabricmc.intermediary':[{'version':'1.20.1'}],'net.fabricmc.fabric-loader':[{'version':'0.16.0','type':'release'}]}[uid]

class SourceTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.root=Path(t.name).resolve();self.game=self.root/'Pack';self.game.mkdir();(self.game/'mods').mkdir()
        self.inst=prism.Instance('Pack','Pack',self.game,self.game,'1.20.1','fabric','0.16.0',2)
        jar(self.game/'mods'/'demo.jar','demo',['dep']);jar(self.game/'mods'/'dep.jar','dep')
    def online_entry(self, blob, name='demo.jar', project='abc', version='v2'):
        return dict(path='mods/'+name,url='https://cdn.modrinth.com/'+name,hashes={'sha512':hashlib.sha512(blob).hexdigest()},project=project,version=version,display_version='15.4.12',provider='Modrinth',depends=[],required_paths=[],size=len(blob))
    def plan_online(self, entry, rows=None):
        project={'id':'abc','slug':'demo','title':'Demo','project_type':'mod'}
        with patch.object(sources,'exact_project',return_value=project),patch.object(sources.Catalog,'plan',return_value=[entry]) as catalog,patch.object(sources.Catalog,'mr',return_value={'dependencies':[]}):
            plan=sources.unified_plan('New',[('Modrinth','demo')],'1.20.1','fabric',instances=[self.inst],report=rows,fetch=fetch)
            catalog.assert_called_once()
            return plan
    def test_exact_local_reuse_and_creation(self):
        source=self.game/'mods'/'demo.jar'
        jar(source,'demo',version='15.4.12')
        blob=source.read_bytes();entry=self.online_entry(blob)
        rows=[];plan=self.plan_online(entry,rows)
        self.assertEqual(len(plan.files),1)
        self.assertEqual(rows[0]['provider'],'Modrinth')
        self.assertEqual(plan.files[0]['local_path'],str(source))
        self.assertEqual(plan.files[0]['version'],'v2')
        data=self.root/'prism';data.mkdir();root=data/'instances';root.mkdir()
        (data/'prismlauncher.cfg').write_text('InstanceDir=instances\n')
        conn=prism.Connection('',str(data),str(root))
        with patch.object(prism,'request',side_effect=AssertionError('No download')):
            out=prism.create(conn,plan)
        self.assertEqual(out.mods,1)
        self.assertEqual(len(list((self.game/'mods').iterdir())),2)
        jar(source,'different')
        with patch.object(prism,'request',return_value=blob) as download:
            new=prism.create(conn,prism.replace(plan,name='Second'))
            download.assert_called_once_with(entry['url'],limit=160*1024*1024,timeout=120)
        self.assertEqual((new.game/'mods'/'demo.jar').read_bytes(),blob)
        with patch.object(prism,'request',return_value=b'wrong'):
            with self.assertRaisesRegex(ValueError,'Prüfsumme'):prism.create(conn,plan)
        self.assertEqual(len(list(root.iterdir())),2)
    def test_old_local_version_and_same_version_wrong_hash(self):
        source=self.game/'mods'/'demo.jar'
        remote=self.root/'online.jar';jar(remote,'demo',version='15.4.12')
        entry=self.online_entry(remote.read_bytes())
        for version in ('15.3.2-beta','15.4.12'):
            jar(source,'demo',['unrelated'],version=version)
            plan=self.plan_online(entry)
            self.assertNotIn('local_path',plan.files[0]);self.assertEqual(len(plan.files),1)
            self.assertEqual(plan.files[0]['hashes'],entry['hashes'])
    def test_identical_renamed_and_wrong_target(self):
        source=self.game/'mods'/'demo.jar';blob=source.read_bytes()
        entry=self.online_entry(blob,name='official.jar')
        self.assertEqual(sources.LocalReuse([self.inst],'1.20.1','fabric').attach([entry])[0]['local_path'],str(source))
        self.assertNotIn('local_path',sources.LocalReuse([self.inst],'1.21.1','fabric').attach([entry])[0])
        self.assertNotIn('local_path',sources.LocalReuse([self.inst],'1.20.1','forge').attach([entry])[0])
        self.assertNotIn('local_path',sources.LocalReuse([self.inst],'1.20.1','fabric').attach([{**entry,'hashes':{'sha1':hashlib.sha1(blob).hexdigest()}}])[0])
    def test_unavailable_catalog_does_not_import_local_tree(self):
        with patch.object(sources,'exact_project',return_value=None):
            with self.assertRaises(prism.PlanCheckError) as err:
                sources.unified_plan('New',[('Modrinth','demo')],'1.20.1','fabric',instances=[self.inst],fetch=fetch)
        self.assertEqual(err.exception.partial_plan.files,())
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
        with patch.object(sources.Catalog,'cf',side_effect=AssertionError('No CurseForge API')),patch.object(sources,'cf_modrinth_candidate',return_value=None):
            with self.assertRaises(prism.PlanCheckError) as err:
                sources.unified_plan('New',[('CurseForge','123')],'1.20.1','fabric',instances=[self.inst],report=rows,fetch=fetch)
        self.assertEqual(err.exception.partial_plan.files,());self.assertFalse(rows[0]['ok']);self.assertEqual(rows[0]['name'],'demo')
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
        self.assertFalse(rows[0]['ok']);self.assertFalse(rows[1]['ok'])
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
