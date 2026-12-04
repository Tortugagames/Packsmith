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

    def test_partial_plan_and_ui(self):
        import tkinter as tk
        from packsmith import ui,design
        from packsmith.chatgpt import Session
        plan=self.plan('neoforge');wanted=[dict(token='cf:123',name='Missing',ok=False)]
        err=prism.PlanCheckError('Noch offen',wanted);err.target=(plan.minecraft,plan.loader,plan.loader_version);err.partial_plan=plan
        def unresolved(*args,report,**kwargs):
            report.extend(dict(x) for x in wanted)
            raise err
        def unexpected_dialog(title,message,**kwargs):
            raise AssertionError(f'Unexpected dialog {title}: {message}')
        with patch.object(ui,'settings',return_value={}),patch.object(ui,'save_settings'),patch.object(ui,'known_instances',return_value=[]),patch.object(ui.App,'setup_desktop'),patch.object(ui,'Session',side_effect=lambda:Session(self.root/'session.bin')),patch.object(ui.messagebox,'showerror',side_effect=unexpected_dialog),patch.object(ui.messagebox,'showwarning',side_effect=unexpected_dialog),patch.object(ui.messagebox,'showinfo',side_effect=unexpected_dialog),patch.object(ui.messagebox,'askyesno',side_effect=unexpected_dialog):
            try:app=ui.App();app.prism_loaded=True
            except tk.TclError as e:
                if 'display' in str(e).lower():self.skipTest('GUI requires display')
                raise
            try:
                app.update();app.prism_loaded=True;app.prism_connection=self.conn;app.prism_show_form()
                app.prism_projects.set('cf:123');app.prism_name.set(plan.name);app.prism_mc.set(plan.minecraft);app.prism_loader.set(plan.loader)
                with patch.object(app,'task',side_effect=lambda title,work,done:done(work())),patch.object(sources,'unified_plan',side_effect=unresolved),patch.object(sources,'source_stamp',return_value=()),patch.object(app,'details_window'):
                    app.prism_prepare()
                self.assertTrue(app.prism_bridge_button.instate(['!disabled']));self.assertTrue(app.prism_create_button.instate(['disabled']))
                self.assertEqual([x['token'] for x in app.prism_report],['cf:123'])
                with patch.object(prism.Connection,'command',return_value=['prism']),patch.object(ui.messagebox,'askyesno',return_value=False) as confirm,patch.object(prism,'create') as create:
                    app.prism_bridge_create();confirm.assert_called_once();create.assert_not_called()
                app.prism_projects.set('other');self.assertIsNone(app.prism_partial)
                i=prism.create(self.conn,plan,bridge_missing=wanted)
                app.prism_rows=[i];app.prism_show_overview()
                for theme in design.THEMES:
                    app.theme.set(theme);app.apply_theme();app.prism_render();app.update_idletasks()
                    row,=app.prism_cards.rows
                    self.assertIn('Bridge offen',row.lines[0]);self.assertFalse(row.actions[1].enabled)
                with patch.object(app,'task',side_effect=lambda title,work,done:done(work())),patch.object(prism,'show_instance') as show:
                    app.prism_bridge_review(i,open_launcher=True);show.assert_called_once()
                # Simulate Prism completing an official download while the existing dialog stays open.
                import time
                from tkinter import ttk
                d=next(w for w in app.winfo_children() if isinstance(w,tk.Toplevel) and w.title()=='Prism Download Bridge')
                def descendants(w):
                    for child in w.winfo_children():
                        yield child;yield from descendants(child)
                finish=next(w for w in descendants(d) if isinstance(w,ttk.Button) and w.cget('text')=='Abschließen')
                self.assertTrue(finish.instate(['disabled']))
                mods=i.game/'mods';download=jar('neoforge',mid='missing');(mods/'missing.jar').write_bytes(download)
                (mods/'.index').mkdir();(mods/'.index'/'missing.pw.toml').write_text('name="Missing"\nfilename="missing.jar"\nx-prismlauncher-loaders=["neoforge"]\nx-prismlauncher-mc-versions=["1.21.1"]\n[download]\nhash-format="sha1"\nhash="'+hashlib.sha1(download).hexdigest()+'"\n[update.curseforge]\nproject-id=123\nfile-id=456\n')
                end=time.monotonic()+9
                while finish.instate(['disabled']) and time.monotonic()<end:
                    app.update();time.sleep(.03)
                self.assertTrue(finish.instate(['!disabled']))
                self.assertTrue(prism.bridge_pending(i));d.destroy()
            finally:app.destroy()
    @unittest.skipUnless(__import__('os').environ.get('PACKSMITH_LIVE_CATALOG_TEST')=='1','Public Rhino regression only in designated CI')
    def test_live_rhino_artifact(self):
        from packsmith.services import Catalog,request
        v=Catalog('1.21.1','neoforge').mr('version/cQ4POTah')
        f=next(x for x in v['files'] if x['filename']=='rhino-2101.2.7-build.85.jar')
        blob=request(f['url'],limit=4*1024*1024,timeout=30)
        self.assertEqual(hashlib.sha512(blob).hexdigest(),f['hashes']['sha512'])
        p=self.root/f['filename'];p.write_bytes(blob);info=core.jar_info(p)
        print('LIVE RHINO descriptors:',info['loaders'], 'errors:',info['descriptor_errors'],flush=True)
        for loader in ('fabric','neoforge'):
            self.assertTrue(core.loader_matches(info,loader,'1.21.1'),str(info['loaders']))
            self.assertFalse(core.target_mod_info(info,loader,'1.21.1')['issue'])
        with patch.object(prism,'request',return_value=blob):
            self.assertEqual(prism.create(self.conn,self.plan('neoforge',[entry(blob)])).mods,1)

    def test_download_stamp_and_stable_changes(self):
        wanted=[dict(token='cf:123',name='Missing',ok=False)]
        i=prism.create(self.conn,self.plan('neoforge'),bridge_missing=wanted)
        before=bridge.download_stamp(self.conn,i);gate=bridge.StableChanges(before)
        self.assertFalse(gate.observe(before))
        mods=i.game/'mods';(mods/'new.jar').write_bytes(jar('neoforge'))
        first=bridge.download_stamp(self.conn,i);self.assertFalse(gate.observe(first))
        (mods/'.index').mkdir();(mods/'.index'/'new.pw.toml').write_text('name="test"')
        final=bridge.download_stamp(self.conn,i)
        self.assertNotEqual(first,final);self.assertFalse(gate.observe(final))
        self.assertTrue(gate.observe(final));gate.accept(final)
        self.assertFalse(gate.observe(final))
        self.assertFalse(bridge.review(self.conn,i)[1][0]['ok'])
