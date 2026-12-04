"""Deterministic performance regressions and informational microbenchmarks."""
import json, tempfile, time, unittest, zipfile, os
from pathlib import Path
from unittest.mock import patch
from packsmith import core, design, artwork, chat_format
from packsmith.chats import Chats
from packsmith.chatgpt import Session

class PerformanceTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.root=Path(d.name);(self.root/'mods').mkdir();(self.root/'config').mkdir()
        p=patch.object(core,'APP_DIR',self.root/'data');p.start();self.addCleanup(p.stop)
        core._inventory_cache.clear();self.addCleanup(core._inventory_cache.clear)
    def mod(self,i,version='1'):
        p=self.root/'mods'/f'mod{i:04}.jar'
        with zipfile.ZipFile(p,'w') as z:
            z.writestr('fabric.mod.json',json.dumps({'id':f'mod{i}','version':version,'name':f'Mod {i}'}))
            for j in range(32):z.writestr(f'assets/test/{j}.txt','fixture')
        return p
    def test_inventory_cache_invalidation(self):
        p=self.mod(0);self.mod(1)
        with patch.object(core,'jar_info',wraps=core.jar_info) as parse:
            a=core.inventory(self.root,persistent=True);self.assertEqual(parse.call_count,2)
            a[0]['ids'].append('wrong')
            b=core.inventory(self.root,persistent=True);self.assertEqual(parse.call_count,2)
            self.assertNotIn('wrong',b[0]['ids'])
            core._inventory_cache.clear()
            c=core.inventory(self.root,persistent=True);self.assertEqual(parse.call_count,2)
            self.assertEqual(c,b)
            self.mod(0,'updated-longer');core.inventory(self.root,persistent=True)
            self.assertEqual(parse.call_count,3)
            p.rename(p.with_suffix('.jar.disabled'))
            result=core.inventory(self.root,persistent=True);self.assertEqual(parse.call_count,4)
            self.assertFalse(result[0]['enabled'])
            (self.root/'mods/mod0001.jar').unlink()
            self.assertEqual(len(core.inventory(self.root,persistent=True)),1)
            core.inventory(self.root,persistent=True,force=True);self.assertEqual(parse.call_count,5)
    def test_bad_cache_is_rebuilt(self):
        self.mod(0);core.inventory(self.root,persistent=True)
        core._inventory_cache.clear()
        cache=next((core.APP_DIR/'inventory-cache').glob('*.json'));cache.write_text('broken')
        with patch.object(core,'jar_info',wraps=core.jar_info) as parse:
            self.assertEqual(len(core.inventory(self.root,persistent=True)),1);parse.assert_called_once()
        self.assertEqual(json.loads(cache.read_text())['schema'],3)
        # A schema-2 cache must be rebuilt even if the filesystem stamps match.
        previous=json.loads(cache.read_text());previous['schema']=2
        cache.write_text(json.dumps(previous));core._inventory_cache.clear()
        with patch.object(core,'jar_info',wraps=core.jar_info) as parse:
            self.assertEqual(core.inventory(self.root,persistent=True)[0]['loaders'],['fabric']);parse.assert_called_once()
        self.assertEqual(json.loads(cache.read_text())['schema'],3)
    def test_inventory_benchmark(self):
        for count in (100,300,600):
            for i in range(len(list((self.root/'mods').glob('*.jar'))),count):self.mod(i)
            core._inventory_cache.clear()
            with patch.object(core,'jar_info',wraps=core.jar_info) as parse:
                start=time.perf_counter();a=core.inventory(self.root,persistent=True,force=True);cold=time.perf_counter()-start
                self.assertEqual(parse.call_count,count)
                core._inventory_cache.clear()
                start=time.perf_counter();b=core.inventory(self.root,persistent=True);warm=time.perf_counter()-start
                self.assertEqual(parse.call_count,count);self.assertEqual(a,b)
                print(f'PERF inventory {count}: cold={cold:.4f}s warm={warm:.4f}s archives={count}->0',flush=True)
    def test_gui_incremental_and_loader(self):
        import tkinter as tk
        from packsmith import ui
        for i in range(3):self.mod(i)
        with patch.object(ui,'settings',return_value={}),patch.object(ui,'save_settings'),patch.object(ui,'known_instances',return_value=[]),patch.object(ui.App,'setup_desktop'),patch.object(ui.App,'start_icon_job'),patch.object(ui,'Session',side_effect=lambda:Session(self.root/'session.bin')):
            try:
                app=ui.App();app.prism_loaded=True
            except tk.TclError as e:
                if 'display' in str(e).lower():self.skipTest('GUI requires display')
                raise
            try:
                app.update()
                app.ws=core.Workspace(self.root)
                app.nb.select(app.mods_tab);app.got_mods(core.inventory(self.root));app.update_idletasks()
                mark=app.mod_marks['mod0000.jar'];cards=list(app.mod_cards.rows)
                app.mark_mod('mod0000.jar');self.assertEqual(mark.text,'☒')
                self.assertEqual(cards,app.mod_cards.rows);self.assertIs(mark,app.mod_marks['mod0000.jar'])
                app.filter_mods();self.assertEqual(cards,app.mod_cards.rows)
                app.filter.set('Mod');timer=app.filter_timer;app.filter.set('Mod 1')
                self.assertIsNotNone(app.filter_timer);self.assertNotEqual(timer,app.filter_timer)
                app.mark_all_mods();self.assertEqual([x['file'] for x in app.visiblemods],['mod0001.jar'])
                app.finish_icon_job(app.icon_generation-1,self.root,{'stale.jar':'not-a-real-image'})
                self.assertNotIn('stale.jar',app.mod_icons)
                app.nb.select(app.chat_tab);app.update_idletasks()
                app.chats=Chats(self.root,self.root/'chat-data');app.chats.append('assistant','Initial answer')
                app.force_follow=True;app.render_chat();app.update_idletasks();app.render_chat()
                with patch.object(app,'append_chat_message',wraps=app.append_chat_message) as append:
                    app.show_live('live answer');app.chats.append('assistant','Final answer')
                    app.render_chat();self.assertEqual(append.call_count,1)
                    self.assertIn('Final answer',app.chat.get('1.0','end'));self.assertNotIn('live answer',app.chat.get('1.0','end'))
                app.progress.start();timer=app.progress.timer;self.assertIsNotNone(timer)
                app.progress.start();self.assertEqual(timer,app.progress.timer)
                app.progress.stop();self.assertIsNone(app.progress.timer);self.assertEqual(app.progress.offset,0)
                for count in (10,100,500):
                    app.chats.new()
                    app.chats.active()['messages']=[{'role':'assistant','content':f'Message {i}\n| Mod | Status |\n| --- | --- |\n| A | Active |'} for i in range(count)]
                    app.chat_limit=16;app.force_follow=True
                    start=time.perf_counter();app.render_chat();app.update_idletasks();elapsed=time.perf_counter()-start
                    self.assertEqual(app.chat_first,max(0,count-16))
                    print(f'PERF chat {count}: render={elapsed:.4f}s visible={min(16,count)}',flush=True)
            finally:app.destroy()
