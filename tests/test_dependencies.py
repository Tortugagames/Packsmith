import hashlib,tempfile,unittest,zipfile,io
from pathlib import Path
from unittest.mock import patch
from packsmith import dependencies,prism

def jar(mid,version='1',requires=()):
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z:
        text='[[mods]]\nmodId="'+mid+'"\nversion="'+version+'"\n'
        for dep,rule in requires:text+='[[dependencies.'+mid+']]\nmodId="'+dep+'"\ntype="required"\nversionRange="'+rule+'"\nside="BOTH"\n'
        z.writestr('META-INF/neoforge.mods.toml',text)
    return b.getvalue()

def entry(mid,blob):
    return {'path':'mods/'+mid+'.jar','project':mid,'version':'v','display_version':'1','provider':'Modrinth','url':'https://cdn.modrinth.com/'+mid+'.jar','hashes':{'sha512':hashlib.sha512(blob).hexdigest()}}

class DependencyTests(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup)
        self.root=Path(td.name).resolve();(self.root/'instances').mkdir();(self.root/'prismlauncher.cfg').write_text('InstanceDir=instances\n')
        self.conn=prism.Connection('',str(self.root),str(self.root/'instances'))
    def test_transitive_creation_and_missing(self):
        blobs={'ae2':jar('ae2',requires=[('guideme','[21.1.1,)')]),'extendedae':jar('extendedae',requires=[('guideme','*'),('glodium','[1.21-2.0-neoforge,)')]),'guideme':jar('guideme','21.1.22'),'glodium':jar('glodium','1.21-2.2-neoforge',requires=[('lib','*')]),'lib':jar('lib')}
        plan=prism.Plan('Pack','1.21.1','neoforge','21.1.100',(),tuple(entry(mid,blobs[mid]) for mid in ('ae2','extendedae')))
        def request(url,**kwargs):return blobs[url.rsplit('/',1)[1][:-4]]
        with patch.object(prism,'request',side_effect=request):
            with self.assertRaisesRegex(ValueError,'guideme'):prism.create(self.conn,plan)
            self.assertEqual(list((self.root/'instances').iterdir()),[])
            i=prism.create(self.conn,plan,resolve=lambda mid,p,rules:[entry(mid,blobs[mid])])
        self.assertEqual(i.mods,5)
    def test_dependency_type_case_and_side(self):
        from packsmith import core
        path=self.root/'case.jar'
        with zipfile.ZipFile(path,'w') as z:
            desc='[[mods]]\nmodId="demo"\nversion="1"\n'
            for mid,typ,side in [('guideme','REQUIRED','BOTH'),('lower','required','CLIENT'),('mixed','Required','BOTH'),('optional','OPTIONAL','BOTH'),('serveronly','REQUIRED','SERVER'),('bad','INCOMPATIBLE','BOTH')]:
                desc+='[[dependencies.demo]]\nmodId="'+mid+'"\ntype="'+typ+'"\nside="'+side+'"\nversionRange="[1,)"\n'
            z.writestr('META-INF/neoforge.mods.toml',desc)
        self.assertEqual(set(core.jar_info(path)['requires']),{'guideme','lower','mixed','serveronly'})
        meta=dependencies.metadata(path,'neoforge','1.21.1')
        self.assertEqual({mid for mid,_,_,_ in meta.requires},{'guideme','lower','mixed'})
        missing,_,_=dependencies.assess([meta],'1.21.1','neoforge','21.1.100')
        self.assertEqual(set(missing),{'guideme','lower','mixed'})
        self.assertTrue(core.required_dependency({'mandatory':True},'forge'))
        self.assertFalse(core.required_dependency({'mandatory':False},'forge'))
        self.assertFalse(core.required_dependency({'mandatory':True,'type':'OPTIONAL'},'neoforge'))
    def test_version_conflict(self):
        a=self.root/'ae2.jar';a.write_bytes(jar('ae2',requires=[('guideme','[21.1.1,)')]))
        b=self.root/'guide.jar';b.write_bytes(jar('guideme','21.0.9'))
        missing,conflicts,warnings=dependencies.assess([dependencies.metadata(p,'neoforge','1.21.1') for p in (a,b)],'1.21.1','neoforge','21.1.1')
        self.assertFalse(missing);self.assertEqual(len(conflicts),1)
        self.assertTrue(dependencies.accepts('1.21-2.2-neoforge','[1.21-2.0-neoforge,)','maven'))
        self.assertFalse(dependencies.accepts('1.2.0','>=1.3.0','fabric'))
    def test_repair_transaction(self):
        game=self.root/'existing';mods=game/'mods';mods.mkdir(parents=True)
        a=mods/'ae2.jar';a.write_bytes(jar('ae2',requires=[('guideme','[21.1.1,)')]))
        blob=jar('guideme','21.1.22')
        i=prism.Instance('existing','Existing',game,game,'1.21.1','neoforge','21.1.100',1)
        with patch.object(dependencies,'resolver',return_value=lambda mid,p,rules:[entry(mid,blob)]),patch.object(prism,'request',return_value=blob),patch('packsmith.core.APP_DIR',self.root/'data'):
            w,before,_,_=dependencies.repair_plan(i,[])
            self.assertFalse((mods/'guideme.jar').exists())
            name=dependencies.apply_repair(w,before)
        self.assertEqual((mods/'guideme.jar').read_bytes(),blob)
        w.restore(name);self.assertFalse((mods/'guideme.jar').exists());self.assertTrue(a.exists())

    def test_explicit_target_is_preserved(self):
        import json
        from unittest.mock import Mock
        session=Mock();session.ready=True
        session.response.return_value={'output':[{'type':'message','content':[{'type':'output_text','text':json.dumps({'name':'Pack','concept':'Tech','mods':['ae2'],'minecraft':'1.20.1','loader':'forge'})}]}]}
        result=prism.concept(session,'model','Technik für Minecraft 1.21.1 NeoForge')
        self.assertEqual((result['minecraft'],result['loader']),('1.21.1','neoforge'))
        result=prism.concept(session,'model','Weitere Mods',history=[{'role':'user','content':'Tech'}],target=('1.21.1','neoforge'))
        self.assertEqual((result['minecraft'],result['loader']),('1.21.1','neoforge'))
    def test_log_parse_and_bridge_missing(self):
        from packsmith import bridge
        report="Mod ID: 'guideme', Requested by: 'ae2', Expected range: '[21.1.1,)', Actual version: '[MISSING]'"
        self.assertEqual(dependencies.log_requirements(report),[('ae2','guideme','[21.1.1,)','maven')])
        blob=jar('ae2',requires=[('guideme','*')])
        plan=prism.Plan('Pack','1.21.1','neoforge','21.1.100',(),(entry('ae2',blob),))
        with patch.object(prism,'request',return_value=blob):
            i=prism.create(self.conn,plan,allow_dependency_bridge=True,resolve=lambda mid,p,rules:())
        self.assertTrue(prism.bridge_pending(i))
        self.assertFalse(bridge.review(self.conn,i)[1][0]['ok'])
        (i.game/'mods'/'guide.jar').write_bytes(jar('guideme','21.1.22'))
        self.assertTrue(bridge.review(self.conn,i)[1][0]['ok'])
        bridge.finish(self.conn,i)
    def test_resolver_rejects_wrong_mod(self):
        blob=jar('ae2',requires=[('guideme','*')]);wrong=jar('other')
        plan=prism.Plan('Pack','1.21.1','neoforge','21.1.100',(),(entry('ae2',blob),))
        with patch.object(prism,'request',side_effect=[blob,wrong]):
            with self.assertRaisesRegex(ValueError,'Mod-ID'):prism.create(self.conn,plan,allow_dependency_bridge=True,resolve=lambda mid,p,rules:[entry('other',wrong)])
        self.assertEqual(list((self.root/'instances').iterdir()),[])

    def test_game_version_constraint(self):
        path=self.root/'wrong.jar';path.write_bytes(jar('demo',requires=[('minecraft','[1.20.1,1.21)')]))
        _,conflicts,_=dependencies.assess([dependencies.metadata(path,'neoforge','1.21.1')],'1.21.1','neoforge','21.1.100')
        self.assertEqual(len(conflicts),1)
    @unittest.skipUnless(__import__('os').environ.get('PACKSMITH_LIVE_CATALOG_TEST')=='1','Public AE2 regression only in designated CI')
    def test_live_ae2_dependencies(self):
        from packsmith.services import Catalog,request
        catalog=Catalog('1.21.1','neoforge')
        v=catalog.mr('version/T1yX86cQ')
        f=next(x for x in v['files'] if x.get('primary')) if any(x.get('primary') for x in v['files']) else v['files'][0]
        self.assertIn('1.21.1',v['game_versions']);self.assertIn('neoforge',v['loaders'])
        blob=request(f['url'],limit=40*1024*1024,timeout=30)
        self.assertEqual(hashlib.sha512(blob).hexdigest(),f['hashes']['sha512'])
        path=self.root/f['filename'];path.write_bytes(blob)
        meta=dependencies.metadata(path,'neoforge','1.21.1')
        self.assertIn('ae2',meta.versions)
        self.assertIn('guideme',{mid for mid,_,_,_ in meta.requires})
        self.assertIn('guideme',__import__('packsmith.core',fromlist=['jar_info']).jar_info(path)['requires'])
        missing,_,_=dependencies.assess([meta],'1.21.1','neoforge','21.1.100')
        self.assertIn('guideme',missing)
        print('LIVE AE2: SHA-512 verified, missing GuideME detected in real JAR',flush=True)

    def test_identical_jar_different_names_and_conflict(self):
        blob=jar('guideme','21.1.22');a=entry('guideme',blob);b={**a,'path':'mods/other-guide.jar','provider':'GitHub','project':'other'}
        plan=prism.Plan('Pack','1.21.1','neoforge','21.1.100',(),(a,b))
        with patch.object(prism,'request',return_value=blob):
            i=prism.create(self.conn,plan)
        self.assertEqual(i.mods,1)
        wrong=jar('guideme','21.1.23');b={**entry('guideme',wrong),'path':'mods/other-guide.jar','provider':'GitHub'}
        with patch.object(prism,'request',side_effect=[blob,wrong]):
            with self.assertRaisesRegex(ValueError,r'(?s)guideme.*guideme\.jar.*other-guide\.jar'):
                prism.create(self.conn,prism.replace(plan,files=(a,b)))
        self.assertEqual(len(list((self.root/'instances').iterdir())),1)
    def test_recursive_duplicate_alias(self):
        guide=jar('guideme','21.1.22');owner=jar('ae2',requires=[('guideme','*'),('lib','*')]);lib=jar('lib',requires=[('guideme','*')])
        a=entry('ae2',owner);b=entry('guideme',guide);c=entry('lib',lib)
        alias={**b,'path':'mods/guide-alias.jar','provider':'GitHub','project':'upstream'}
        plan=prism.Plan('Pack','1.21.1','neoforge','21.1.100',(),(a,b))
        with patch.object(prism,'request',side_effect=[owner,guide,guide,lib]):
            i=prism.create(self.conn,plan,resolve=lambda mid,p,rules:[alias,c])
        self.assertEqual(i.mods,3)

    def test_resolver_catalog_first_with_exact_pins(self):
        from packsmith import sources
        game=self.root/'old';folder=game/'mods';folder.mkdir(parents=True)
        (folder/'guideme.jar').write_bytes(jar('guideme','21.1.1'))
        inst=prism.Instance('old','Old',game,game,'1.21.1','neoforge','21.1.100',1)
        owner=entry('ae2',jar('ae2'));guide=entry('guideme',jar('guideme','21.1.22'))
        plan=prism.Plan('Pack','1.21.1','neoforge','21.1.100',(),(owner,))
        with patch.object(sources,'exact_project',return_value={'id':'guideme'}),patch.object(sources.Catalog,'versions',return_value=[{'id':'v','version_number':'21.1.22','version_type':'release'}]),patch.object(sources.Catalog,'plan',return_value=[guide]) as online:
            resolve=dependencies.resolver([inst])
            found=resolve('guideme',plan,[('[21.1.1,)','maven')])
            online.assert_called_once_with('guideme','Modrinth',version_id='v',pins={'ae2':'v'})
        self.assertEqual(found,(guide,))

    def test_forge_reported_version_ranges(self):
        for version,rule in [('11.13.3+forge','[11.13.1,)'),('2001.2.3-build.10','[2001.2.2-build.1,)'),('1.5.42.2509','[1.5.39.+,)'),('1.2.3-build.10','[1.2.3-build.2,)')]:
            with self.subTest(version=version,rule=rule):
                self.assertIs(dependencies.accepts(version,rule,'maven'),True)
        for version,rule in [('11.13.0+forge','[11.13.1,)'),('2001.2.1-build.10','[2001.2.2-build.1,)'),('2.1','[1.5.39,2.0)'),('1.5.42','[1.5.39]'),('1.2.3-build.1','[1.2.3-build.2,)')]:
            with self.subTest(version=version,rule=rule):
                self.assertIs(dependencies.accepts(version,rule,'maven'),False)
        self.assertIsNone(dependencies.accepts('1.5.39','[1.5.39.+,)','maven'))
        self.assertIsNone(dependencies.accepts('1.2+forge','[1.2,)','maven'))
        self.assertIs(dependencies.accepts('1.2-rc','[1.2,)','maven'),False)
        self.assertIsNone(dependencies.accepts('1.2','(1.2)','maven'))
