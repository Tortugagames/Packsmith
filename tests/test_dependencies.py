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
            i=prism.create(self.conn,plan,resolve=lambda mid,p:[entry(mid,blobs[mid])])
        self.assertEqual(i.mods,5)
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
        with patch.object(dependencies,'resolver',return_value=lambda mid,p:[entry(mid,blob)]),patch.object(prism,'request',return_value=blob),patch('packsmith.core.APP_DIR',self.root/'data'):
            w,before,_,_=dependencies.repair_plan(i,[])
            self.assertFalse((mods/'guideme.jar').exists())
            name=dependencies.apply_repair(w,before)
        self.assertEqual((mods/'guideme.jar').read_bytes(),blob)
        w.restore(name);self.assertFalse((mods/'guideme.jar').exists());self.assertTrue(a.exists())
