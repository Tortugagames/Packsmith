import hashlib,io,json,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
from packsmith import core,prism,bridge,sources

def jar(*loaders,mid='rhino'):
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z:
        if 'fabric' in loaders:z.writestr('fabric.mod.json',json.dumps({'id':mid,'name':mid,'version':'1','depends':{'fabricloader':'*'}}))
        for loader in ('forge','neoforge'):
            if loader in loaders:
                n='META-INF/neoforge.mods.toml' if loader=='neoforge' else 'META-INF/mods.toml'
                z.writestr(n,'[[mods]]\nmodId="'+mid+'"\nversion="1"\n[[dependencies.'+mid+']]\nmodId="'+loader+'"\ntype="required"\nmandatory=true\n')
    return b.getvalue()

def entry(blob):
    return dict(path='mods/rhino.jar',project='rhino',version='v',display_version='1',provider='Modrinth',url='https://cdn.modrinth.com/test.jar',hashes={'sha512':hashlib.sha512(blob).hexdigest()})

class BridgeTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.root=Path(t.name).resolve();self.instances=self.root/'instances';self.instances.mkdir()
        (self.root/'prismlauncher.cfg').write_text('InstanceDir=instances\n')
        self.conn=prism.Connection('',str(self.root),str(self.instances))
    def plan(self,loader,files=()):
        return prism.Plan('Bridge Pack','1.21.1',loader,'21.1.1',(),tuple(files))
    def test_multiloader_and_wrong_loader(self):
        blob=jar('fabric','forge','neoforge')
        f=self.root/'rhino.jar';f.write_bytes(blob)
        info=core.jar_info(f)
        self.assertEqual(set(info['loaders']),{'fabric','forge','neoforge'})
        for loader in ('fabric','forge','neoforge'):
            v=core.target_mod_info(info,loader,'1.21.1')
            self.assertEqual(v['loader'],loader)
            self.assertEqual(v['requires'],['fabricloader' if loader=='fabric' else loader])
            with patch.object(prism,'request',return_value=blob):
                self.assertEqual(prism.create(self.conn,self.plan(loader,[entry(blob)])).mods,1)
        wrong=jar('fabric')
        with patch.object(prism,'request',return_value=wrong):
            with self.assertRaisesRegex(ValueError,'erwartet neoforge'):prism.create(self.conn,self.plan('neoforge',[entry(wrong)]))
        self.assertEqual(len(list(self.instances.iterdir())),3)
    def test_corrupt_target_not_ignored(self):
        f=self.root/'mixed.jar'
        f.write_bytes(jar('fabric'))
        with zipfile.ZipFile(f,'a') as z:z.writestr('META-INF/neoforge.mods.toml','broken !!!')
        info=core.jar_info(f)
        self.assertTrue(core.target_mod_info(info,'neoforge')['issue'])
        self.assertTrue(core.loader_matches(info,'fabric'))
        self.assertFalse(core.loader_matches(info,'neoforge'))
    def test_resume_verified_curseforge_download(self):
        blob=jar('neoforge')
        wanted=[dict(token='cf:123',name='Missing',ok=False)]
        with patch.object(prism,'request',return_value=blob):
            i=prism.create(self.conn,self.plan('neoforge',[entry(blob)]),bridge_missing=wanted)
        self.assertTrue(prism.bridge_pending(i))
        with patch.object(prism.subprocess,'Popen') as launch:
            with self.assertRaisesRegex(ValueError,'Bridge'):prism.launch(self.conn,i)
            launch.assert_not_called()
        _,rows,issues,_,_=bridge.review(self.conn,i)
        self.assertFalse(rows[0]['ok']);self.assertFalse(issues)
        mods=i.game/'mods';download=jar('neoforge',mid='missing');(mods/'missing.jar').write_bytes(download)
        (mods/'.index').mkdir()
        (mods/'.index'/'missing.pw.toml').write_text('name="Missing"\nfilename="missing.jar"\nx-prismlauncher-loaders=["neoforge"]\nx-prismlauncher-mc-versions=["1.21.1"]\n[download]\nhash-format="sha1"\nhash="'+hashlib.sha1(download).hexdigest()+'"\n[update.curseforge]\nproject-id=123\nfile-id=456\n')
        _,rows,issues,_,_=bridge.review(self.conn,i)
        self.assertTrue(rows[0]['ok']);self.assertFalse(issues)
        (mods/'rhino.jar').write_bytes(b'changed')
        with self.assertRaises(ValueError):bridge.finish(self.conn,i)
        (mods/'rhino.jar').write_bytes(blob)
        bridge.finish(self.conn,i)
        self.assertFalse(prism.bridge_pending(i));self.assertEqual(len(list(self.instances.iterdir())),1)
    def test_wrong_version_and_hash_not_accepted(self):
        wanted=[dict(token='missing',name='Missing',ok=False)]
        i=prism.create(self.conn,self.plan('neoforge'),bridge_missing=wanted)
        mods=i.game/'mods';blob=jar('neoforge',mid='missing');(mods/'missing.jar').write_bytes(blob);(mods/'.index').mkdir()
        metadata=mods/'.index'/'missing.pw.toml'
        text='name="Missing"\nfilename="missing.jar"\nx-prismlauncher-loaders=["neoforge"]\nx-prismlauncher-mc-versions=["1.20.1"]\n[download]\nhash-format="sha1"\nhash="'+hashlib.sha1(blob).hexdigest()+'"\n[update.curseforge]\nproject-id=123\nfile-id=456\n'
        metadata.write_text(text)
        self.assertFalse(bridge.review(self.conn,i)[1][0]['ok'])
        metadata.write_text(text.replace('1.20.1','1.21.1').replace(hashlib.sha1(blob).hexdigest(),'0'*40))
        self.assertFalse(bridge.review(self.conn,i)[1][0]['ok'])
        self.assertTrue(prism.bridge_pending(i))
