"""Prism Studio views; all disk scans and network calls use App.task."""
import copy,subprocess
from pathlib import Path
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from . import prism,design,chat_format
from .chats import Chats
from .chatgpt import CancelToken
import time
from types import SimpleNamespace
from .services import api

class PrismStudio:
    def build_prism(self,p):
        self.prism_messages=[];self.prism_pending_prompt=''
        self.prism_loaded=False;self.prism_connection=None;self.prism_rows=[];self.prism_page=0;self.prism_tests={};self.prism_plan=None;self.prism_approved_inputs=None
        self.prism_connection_text=tk.StringVar(value='Prism noch nicht geprüft')
        self.prism_state=tk.StringVar(value='Wähle Prism Launcher und seine Datenordner.')
        self.prism_name=tk.StringVar(value='Mein Modpack')
        self.prism_mc=tk.StringVar();self.prism_loader=tk.StringVar(value='Automatisch');self.prism_lv=tk.StringVar();self.prism_projects=tk.StringVar()
        self.prism_header=ttk.Frame(p);self.prism_header.pack(fill='x')
        r=self.row(self.prism_header);self.label(r,'Prism Studio','Section.TLabel').pack(side='left')
        self.btn(r,'Aktualisieren',self.prism_scan).pack(side='right');self.btn(r,'Verbinden…',self.prism_configure).pack(side='right',padx=4)
        ttk.Label(self.prism_header,textvariable=self.prism_connection_text,style='Muted.TLabel',wraplength=620).pack(anchor='w',pady=(0,5))
        r=self.row(self.prism_header);self.btn(r,'Prism öffnen',self.prism_open_launcher).pack(side='left');self.btn(r,'Neues Modpack +',self.prism_show_form,True).pack(side='right')
        self.prism_overview=ttk.Frame(p);self.prism_overview.pack(fill='both',expand=True)
        r=self.row(self.prism_overview);self.prism_page_text=tk.StringVar(value='')
        ttk.Label(r,textvariable=self.prism_page_text,style='Muted.TLabel').pack(side='left')
        self.btn(r,'Weiter →',lambda:self.prism_turn(1)).pack(side='right');self.btn(r,'← Zurück',lambda:self.prism_turn(-1)).pack(side='right',padx=4)
        self.prism_canvas,self.prism_cards=self.card_area(self.prism_overview)
        self.prism_form=ttk.Frame(p)
        r=self.row(self.prism_form);self.btn(r,'← Modpacks',self.prism_show_overview).pack(side='left');self.label(r,'Neues Modpack','Section.TLabel').pack(side='left',padx=10)
        form=ttk.Frame(self.prism_form);form.pack(fill='x');form.columnconfigure(1,weight=1)
        for i,(label,var) in enumerate([('Name',self.prism_name),('Gewünschte Mods',self.prism_projects)]):
            self.label(form,label).grid(row=i,column=0,sticky='w',padx=(0,8),pady=2)
            ttk.Entry(form,textvariable=var).grid(row=i,column=1,sticky='ew',pady=2)
        self.prism_advanced=ttk.Frame(self.prism_form);self.prism_advanced.columnconfigure(1,weight=1)
        for i,(label,var) in enumerate([('Minecraft-Version',self.prism_mc),('Loader-Version',self.prism_lv)]):
            self.label(self.prism_advanced,label).grid(row=i,column=0,sticky='w',padx=(0,8),pady=2)
            ttk.Entry(self.prism_advanced,textvariable=var).grid(row=i,column=1,sticky='ew',pady=2)
        self.label(self.prism_advanced,'Modloader').grid(row=2,column=0,sticky='w',pady=2)
        ttk.Combobox(self.prism_advanced,textvariable=self.prism_loader,values=['Automatisch','forge','neoforge','fabric','quilt','vanilla'],state='readonly').grid(row=2,column=1,sticky='ew',pady=2)
        self.label(self.prism_advanced,'Leer = passende Version automatisch auswählen.','Muted.TLabel').grid(row=3,column=0,columnspan=2,sticky='w')
        r=self.row(self.prism_form);self.prism_controls=r;self.btn(r,'Mods suchen…',lambda:self.safe(self.prism_search)).pack(side='left');self.btn(r,'Version & Loader',self.prism_toggle_advanced,lock=False).pack(side='left',padx=4);self.btn(r,'Plan prüfen',self.prism_prepare,True).pack(side='right')
        ttk.Label(self.prism_form,textvariable=self.prism_state,style='Muted.TLabel',wraplength=620).pack(anchor='w')
        r=self.row(self.prism_form);self.prism_create_button=self.btn(r,'Bestätigen & erstellen',self.prism_create,True);self.prism_create_button.pack(side='right')
        self.btn(r,'Plan ansehen',self.prism_view_plan,lock=False).pack(side='left');self.btn(r,'Neuer Entwurf',self.prism_reset_concept).pack(side='left',padx=4)
        self.prism_preview=tk.Text(self.prism_form,height=1) # retained for plan text, never packed
        self.prism_preview.configure(state='disabled')
        composer=ttk.Frame(self.prism_form);composer.pack(side='bottom',fill='x',pady=(4,0))
        self.prism_prompt=tk.Text(composer,height=2,wrap='word',relief='flat',padx=8,pady=5);self.textwidgets.append(self.prism_prompt);self.prism_prompt.pack(fill='x')
        self.prism_prompt.bind('<Return>',lambda e:(self.prism_concept(),'break')[1]);self.prism_prompt.bind('<Shift-Return>',lambda e:(self.prism_prompt.insert('insert','\n'),'break')[1])
        r=self.row(composer);self.btn(r,'Modell wählen',self.models).pack(side='left')
        self.prism_send_button=self.btn(r,'Senden →',self.prism_concept,True);self.prism_send_button.pack(side='right')
        self.prism_stop_button=self.btn(r,'Stoppen',self.prism_stop,lock=False);self.prism_stop_button.pack(side='right',padx=4);self.prism_stop_button.state(['disabled'])
        self.prism_conversation=self.text(self.prism_form,height=5,readonly=True);chat_format.readonly(self.prism_conversation)
        self.prism_render_conversation()
        self.prism_create_button.state(['disabled'])
        for v in (self.prism_name,self.prism_mc,self.prism_loader,self.prism_lv,self.prism_projects):v.trace_add('write',lambda *_:self.prism_invalidate())
    def prism_invalidate(self):
        self.prism_plan=None;self.prism_approved_inputs=None
        if hasattr(self,'prism_create_button'):
            self.prism_create_button.state(['disabled'])
            self.prism_state.set('Eingaben geändert – Installationsplan erneut prüfen.')
    def prism_sync_buttons(self):
        if self.busy or self.prism_plan is None:self.prism_create_button.state(['disabled'])
        if self.prism_cancel is None:self.prism_stop_button.state(['disabled'])
        self.prism_prompt.configure(state='disabled' if self.busy else 'normal')
    def prism_toggle_advanced(self):
        if self.busy:return
        if self.prism_advanced.winfo_manager():self.prism_advanced.pack_forget()
        else:self.prism_advanced.pack(fill='x',before=self.prism_controls)
    def prism_view_plan(self):
        if self.prism_plan:self.details_window('Installationsplan',prism.describe(self.prism_plan))
        else:messagebox.showinfo('Installationsplan','Wähle Mods aus und klicke auf Plan prüfen.',parent=self)
    def prism_reset_concept(self):
        if self.busy:return
        if self.prism_messages and not messagebox.askyesno('Neuer Entwurf','Den bisherigen Konzeptentwurf verwerfen?',parent=self):return
        self.prism_messages=[];self.prism_prompt.delete('1.0','end');self.prism_render_conversation();self.prism_invalidate()
    def prism_render_conversation(self):
        w=self.prism_conversation
        follow=w.yview()[1]>=.998;anchor=w.index('@0,0')
        w.configure(state='normal');w.delete('1.0','end');w._media_refs=[]
        for tag in w.tag_names():
            if tag.startswith('ps_table_'):w.tag_delete(tag)
        for tag in self.chat.tag_names():
            if tag.startswith('md_') or tag in ('user_name','assistant_name','welcome_sub'):
                options={k:v[-1] for k,v in self.chat.tag_configure(tag).items() if v[-1] not in ('',None)}
                if options:w.tag_configure(tag,**options)
        proxy=SimpleNamespace(simple_ui=self.simple_ui,table_tags=[],copy_regions=[],inline_chat_image=self.inline_chat_image)
        if not self.prism_messages:w.insert('end','Was für ein Modpack möchtest du bauen?\nZum Beispiel: Ein Technik-Modpack mit Create und langen Questreihen.\n','md_body')
        for m in self.prism_messages:
            w.insert('end','Du\n' if m['role']=='user' else 'Packsmith\n','assistant_name')
            chat_format.render(w,m['content'],proxy);w.insert('end','\n','md_space')
        if self.prism_pending_prompt:
            w.insert('end','Du\n','assistant_name');chat_format.render(w,self.prism_pending_prompt,proxy);w.insert('end','\nPacksmith arbeitet …\n','md_body')
        w.configure(state='disabled')
        if follow:w.see('end')
        else:w.yview(anchor)
    def prism_stop(self):
        if self.prism_cancel is not None:self.prism_cancel.set();self.prism_stop_button.state(['disabled']);self.status.set('Konzept wird gestoppt…')
    def prism_concept_finished(self):
        self.prism_stop_button.state(['disabled']);self.prism_pending_prompt='';self.prism_render_conversation()
    def prism_show_form(self):
        if self.busy:return
        self.prism_header.pack_forget();self.prism_overview.pack_forget();self.prism_form.pack(fill='both',expand=True)
    def prism_show_overview(self):
        if self.busy:return
        self.prism_form.pack_forget();self.prism_header.pack(fill='x');self.prism_overview.pack(fill='both',expand=True)
    def prism_scan(self):
        if self.busy:return
        self.prism_loaded=True;cfg=copy.deepcopy(self.cfg)
        def work():
            c=prism.discover(cfg)
            return c,prism.instances(c)
        def done(result):
            old=self.prism_connection;self.prism_connection,self.prism_rows=result;self.prism_page=0
            if old!=self.prism_connection:self.prism_invalidate()
            self.prism_render()
        self.task('Prism-Instanzen werden gelesen…',work,done)
    def prism_turn(self,step):
        if self.busy:return
        self.prism_page=max(0,self.prism_page+step);self.prism_render();self.prism_canvas.yview_moveto(0)
    def prism_render(self):
        if not hasattr(self,'prism_cards'):return
        c=self.prism_connection
        self.prism_connection_text.set(('Prism erkannt' if c.executable else 'Prism-Programmdatei fehlt')+' · '+str(len(self.prism_rows))+' Modpacks' if c and c.instances else 'Prism-Datenordner auswählen · portable Installation möglich')
        self.prism_canvas.configure(bg=self.bg);self.clear_cards(self.prism_cards)
        if not self.prism_rows:self.label(self.prism_cards,'Keine erkannten Instanzen. Verbinde deinen Launcher oder erstelle ein Modpack.','Muted.TLabel').pack(anchor='w',pady=12)
        self.prism_page=min(self.prism_page,max(0,(len(self.prism_rows)-1)//20));self.prism_page_text.set(f'{len(self.prism_rows)} Modpacks · Seite {self.prism_page+1}/{max(1,(len(self.prism_rows)+19)//20)}')
        for instance in self.prism_rows[self.prism_page*20:self.prism_page*20+20]:
            card=self.card(self.prism_cards);r=ttk.Frame(card,style='Card.TFrame');r.pack(fill='x')
            self.label(r,instance.name[:100],'Section.TLabel').pack(anchor='w')
            self.label(r,f'Minecraft {instance.minecraft} · {instance.loader} {instance.loader_version} · {instance.mods} Mods','Muted.TLabel').pack(anchor='w')
            r=ttk.Frame(card,style='Card.TFrame');r.pack(fill='x',pady=(5,0))
            self.btn(r,'Bearbeiten',lambda v=instance:self.prism_edit(v)).pack(side='left')
            self.btn(r,'Starten',lambda v=instance:self.prism_start(v),True).pack(side='left',padx=4)
            self.btn(r,'Test-Logs',lambda v=instance:self.prism_logs(v)).pack(side='left',padx=4)
            for w in (r,*r.winfo_children()):self.prism_cards._attach_wheel(w)
    def prism_configure(self):
        if self.busy:return
        # Each selection is explicit; cancel does not overwrite previous settings.
        d=tk.Toplevel(self,bg=self.bg);d.title('Prism verbinden');d.transient(self);d.geometry('730x300')
        c=self.prism_connection or prism.Connection('','','')
        vals={k:tk.StringVar(value=self.cfg.get(k,'') or v) for k,v in [('prism_executable',c.executable),('prism_data',c.data),('prism_instances',c.instances)]}
        for key,label in [('prism_executable','Prism-Programmdatei'),('prism_data','Launcher Root'),('prism_instances','Instanzordner (optional)')]:
            self.label(d,label).pack(anchor='w',padx=12)
            r=self.row(d);e=ttk.Entry(r,textvariable=vals[key]);e.pack(side='left',fill='x',expand=True,padx=10)
            def choose(k=key):
                v=filedialog.askopenfilename(parent=d,title='Prism-Programmdatei') if k=='prism_executable' else filedialog.askdirectory(parent=d,title='Prism-Ordner')
                if v:vals[k].set(v)
            ttk.Button(r,text='Auswählen…',command=choose).pack(side='right',padx=10)
        def save():
            if self.busy:return
            values={k:v.get().strip() for k,v in vals.items()}
            if any(self.clean(v)!=v for v in values.values()):messagebox.showerror('Prism','Ein Pfad enthält möglicherweise Zugangsdaten.',parent=d);return
            self.cfg.update(values);self.safe(self.save);d.destroy();self.prism_loaded=False;self.prism_invalidate();self.prism_scan()
        ttk.Button(d,text='Speichern & prüfen',command=save,style='Accent.TButton').pack(anchor='e',padx=12,pady=8)
        d.grab_set()
    def prism_require_connection(self):
        if self.busy:raise ValueError('Ein Vorgang läuft bereits.')
        if not self.prism_connection or not self.prism_connection.instances:raise ValueError('Zuerst Prism verbinden.')
        return self.prism_connection
    def prism_open_launcher(self):
        def f():
            c=self.prism_require_connection()
            subprocess.Popen(c.command(),shell=False)
        self.safe(f)
    def prism_edit(self,instance):
        def f():
            c=self.prism_require_connection();current=prism.verify_instance(c,instance)
            if not current.game.is_dir():raise ValueError('Spielordner noch nicht vorhanden. Instanz zuerst in Prism starten.')
            self.open_root(str(current.game))
            if self.ws and self.ws.root==current.game:
                self.version.set(current.minecraft);self.loader.set('' if current.loader=='unbekannt' else current.loader)
                self.instance_info.set(f'Minecraft {current.minecraft} · {current.loader} {current.loader_version}')
                self.nb.select(self.chat_tab)
        self.safe(f)
    def prism_start(self,instance):
        def f():
            c=self.prism_require_connection()
            if self.proc and self.proc.poll() is None:raise ValueError('Ein gestarteter Launcher-Prozess läuft noch. In Prism beenden.')
            if self.ws and self.ws.root==instance.game and self.ws.pending:raise ValueError('Zuerst vorgemerkte Änderungen anwenden oder verwerfen.')
            if not messagebox.askyesno('Prism-Teststart',f'{instance.name} starten? Prism verwendet dein eigenes Konto und kann fehlende Spielkomponenten herunterladen. Änderungen am Modpack werden nicht automatisch vorgenommen.',parent=self):return
            def work():
                current=prism.verify_instance(c,instance)
                before=prism.log_snapshot(current.game);return current, before,prism.launch(c,current)
            def done(result):
                current,before,self.proc=result;self.prism_tests[str(current.game)]=before
                self.status.set('Start an Prism übergeben · nach Spielende Test-Logs öffnen.')
            self.task('Teststart wird vorbereitet…',work,done)
        self.safe(f)
    def prism_logs(self,instance):
        def f():
            c=self.prism_require_connection()
            before=self.prism_tests.get(str(instance.game))
            if before is None:raise ValueError('Zuerst einen Teststart aus Packsmith durchführen.')
            self.task('Neue Test-Logs werden ausgewertet…',lambda:prism.test_report(prism.verify_instance(c,instance).game,before),lambda report:self.details_window('Prism-Testbericht',report))
        self.safe(f)
    def prism_inputs(self):
        return (self.prism_name.get(),self.prism_projects.get(),self.prism_mc.get().strip(),self.prism_loader.get(),self.prism_lv.get().strip())
    def prism_prepare(self):
        if self.busy:return
        def f():
            inputs=self.prism_inputs();name,projects,mc,loader,lv=inputs;parsed=prism.parse_projects(projects);key=self.cfkey.get().strip()
            self.prism_invalidate()
            def done(plan):
                if self.prism_inputs()!=inputs:return
                self.prism_plan=plan;self.prism_approved_inputs=inputs
                self.settext(self.prism_preview,prism.describe(plan))
                self.prism_state.set('Plan geprüft · '+plan.minecraft+' / '+plan.loader+' '+plan.loader_version+' · Zielordner separat bestätigen.')
                self.prism_create_button.state(['!disabled'])
            self.task('Kompatible Versionen und Pflichtabhängigkeiten werden geprüft…',lambda:prism.make_plan(name,parsed,mc,'' if loader=='Automatisch' else loader,lv,key),done)
        self.safe(f)
    def prism_create(self):
        def f():
            c=self.prism_require_connection();plan=self.prism_plan
            if plan is None or self.prism_approved_inputs!=self.prism_inputs():raise ValueError('Installationsplan erneut prüfen.')
            prism.checked_root(c)
            if self.proc and self.proc.poll() is None:raise ValueError('Prism zuerst vollständig schließen.')
            if not messagebox.askyesno('Neue Instanz anlegen',prism.describe(plan)+'\n\nZiel: '+c.instances+'\nPrism vollständig schließen. Bestätigst du Download und Installation ausschließlich in einer neuen Instanz?',parent=self):return
            history=copy.deepcopy(self.prism_messages);self.prism_invalidate()
            def work():
                instance=prism.create(c,plan,lambda s:self.events.put(('progress',None,s)))
                error=None
                try:
                    if history:Chats(instance.game).seed_concept(history,prism.describe(plan))
                except Exception as e:error=str(e)
                return instance,error
            def done(result):
                instance,error=result;self.prism_show_overview();self.prism_rows=[instance,*self.prism_rows];self.prism_page=0;self.prism_render();self.prism_canvas.yview_moveto(0)
                self.status.set('Neue Instanz erstellt: '+instance.name+' · Bearbeiten oder Starten auswählen.')
                if error:messagebox.showwarning('Modpack erstellt','Konzept konnte nicht gespeichert werden. Entwurf bleibt erhalten. '+self.clean(error),parent=self)
                else:
                    self.prism_messages=[];self.prism_render_conversation()
                    if not (self.ws and self.ws.pending):self.prism_edit(instance)
            self.task('Neue Instanz wird vorbereitet…',work,done)
        self.safe(f)
    def prism_concept(self):
        if self.busy:return
        def f():
            if not self.session.ready or not self.model.get().strip():raise ValueError('Bitte zuerst ChatGPT anmelden, Credit-Sperre bestätigen und Modell wählen.')
            prompt=self.prism_prompt.get('1.0','end-1c').strip()
            if not prompt:return
            if len(prompt)>4000 or self.clean(prompt)!=prompt:raise ValueError('Text zu lang oder enthält mögliche Zugangsdaten.')
            model=self.model.get().strip();history=copy.deepcopy(self.prism_messages)
            if not history and not messagebox.askyesno('KI-Konzept','Dein Konzeptchat wird an dein gewähltes ChatGPT-Modell gesendet. Keine lokalen Dateien. Fortfahren?',parent=self):return
            self.prism_cancel=CancelToken();cancel=self.prism_cancel;self.work_started=time.monotonic()
            self.prism_stop_button.state(['!disabled']);self.prism_pending_prompt=prompt;self.prism_render_conversation()
            def done(result):
                follow=self.prism_conversation.yview()[1]>=.998
                self.prism_messages.extend([{'role':'user','content':prompt},{'role':'assistant','content':self.clean(result['concept'])+'\n\n**Vorgeschlagene Mods:** '+', '.join(result['mods'])}])
                self.prism_prompt.configure(state='normal');self.prism_prompt.delete('1.0','end')
                self.prism_name.set(result['name'] or 'Mein Modpack')
                self.prism_projects.set(' '.join(result['mods']))
                self.prism_state.set('Modvorschläge prüfen, dann Plan prüfen.')
                self.prism_render_conversation()
                if follow:self.prism_conversation.see('end')
            self.task('Modpack-Konzept wird entworfen…',lambda:prism.concept(self.session,model,prompt,history,cancel),done)
        self.safe(f)
    def prism_search(self):
        if self.busy:return
        from tkinter import simpledialog
        query=simpledialog.askstring('Modrinth-Suche','Modname oder Stichwort:',parent=self)
        if not query:return
        if self.clean(query)!=query:raise ValueError('Suchbegriff enthält möglicherweise Zugangsdaten.')
        def work():
            import json
            return api('https://api.modrinth.com/v2/search',params={'query':query[:200],'facets':json.dumps([['project_type:mod']]),'limit':20})['hits']
        def done(rows):
            d=tk.Toplevel(self,bg=self.bg);d.title('Modrinth – Projekte auswählen');d.geometry('700x440');d.transient(self)
            ttk.Label(d,text='Die Kompatibilität wird erst im Installationsplan geprüft.').pack(anchor='w',padx=10,pady=5)
            tree=ttk.Treeview(d,columns=('name','slug'),show='headings',selectmode='extended')
            tree.heading('name',text='Mod');tree.heading('slug',text='Projekt-Slug');tree.pack(fill='both',expand=True,padx=10)
            for i,row in enumerate(rows):tree.insert('','end',iid=str(i),values=(row.get('title',''),row.get('slug','')))
            def add():
                if self.busy:return
                previous=self.prism_projects.get().strip();slugs=[rows[int(i)]['slug'] for i in tree.selection()]
                self.prism_projects.set(' '.join([previous,*slugs]).strip());d.destroy()
            ttk.Button(d,text='Auswahl hinzufügen',command=add,style='Accent.TButton').pack(anchor='e',padx=10,pady=8);d.grab_set()
        self.task('Modrinth-Projekte werden gesucht…',work,done)
