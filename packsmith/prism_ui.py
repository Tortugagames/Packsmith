"""Prism Studio views; all disk scans and network calls use App.task."""
import copy,subprocess,json,base64,webbrowser,threading,queue
from pathlib import Path
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from . import prism,design,chat_format,curseforge,sources,launcher_art,bridge,dependencies,prism_automation
from .chats import Chats
from .chatgpt import CancelToken
import time
from types import SimpleNamespace
from .services import api
from .core import known_instances
from . import knowledge

class PrismStudio:
    def build_prism(self,p,create_page):
        self.prism_messages=[];self.prism_pending_prompt='';self.prism_draft_timer=None;self.prism_restoring=True;self.prism_report=[];self.prism_names={};self.prism_connection_error='';self.prism_versions=[];self.manual_instances=[]
        self.cf_connection=curseforge.Connection('');self.cf_rows=[];self.cf_error='';self.launcher_icons={};self.pack_icon_cache={};self.brand_icons={};self.brand_pictures={};self.source_watch_timer=None;self.source_watch_queue=None;self.source_watch_inputs=None;self.source_watch_stamp=None;self.source_watch_candidate=None;self.source_watch_cfg=None;self.prism_loaded=False;self.prism_connection=None;self.prism_rows=[];self.prism_page=0;self.prism_tests={};self.prism_plan=None;self.prism_approved_inputs=None;self.prism_partial=None;self.prism_partial_inputs=None
        self.prism_connection_text=tk.StringVar(value='Prism noch nicht geprüft')
        self.prism_state=tk.StringVar(value='Wähle Prism Launcher und seine Datenordner.')
        self.prism_name=tk.StringVar(value='Mein Modpack')
        self.prism_mc=tk.StringVar();self.prism_loader=tk.StringVar(value='Automatisch');self.prism_lv=tk.StringVar();self.prism_projects=tk.StringVar()
        self.prism_header=ttk.Frame(p);self.prism_header.pack(fill='x')
        r=self.row(self.prism_header);self.label(r,'Modpack Studio','Section.TLabel').pack(side='left')
        self.btn(r,'Aktualisieren',self.prism_scan).pack(side='right')
        ttk.Label(self.prism_header,textvariable=self.prism_connection_text,style='Muted.TLabel',wraplength=620).pack(anchor='w',pady=(0,5))
        r=self.row(self.prism_header);self.btn(r,'Prism öffnen',self.prism_open_launcher).pack(side='left');self.btn(r,'Ordner öffnen…',self.pick_root).pack(side='left',padx=5);self.btn(r,'Neues Modpack +',self.prism_show_form,True).pack(side='right')
        self.prism_overview=ttk.Frame(p);self.prism_overview.pack(fill='both',expand=True)
        r=self.row(self.prism_overview);self.prism_page_text=tk.StringVar(value='')
        ttk.Label(r,textvariable=self.prism_page_text,style='Muted.TLabel').pack(side='left')
        self.btn(r,'Weiter →',lambda:self.prism_turn(1)).pack(side='right');self.btn(r,'← Zurück',lambda:self.prism_turn(-1)).pack(side='right',padx=4)
        self.prism_canvas,self.prism_cards=self.card_area(self.prism_overview)
        self.prism_form=ttk.Frame(create_page);self.prism_form.pack(fill='both',expand=True)
        r=self.row(self.prism_form);self.btn(r,'← Modpacks',self.prism_show_overview).pack(side='left');self.label(r,'Neues Modpack','Section.TLabel').pack(side='left',padx=10)
        form=ttk.Frame(self.prism_form);form.pack(fill='x');form.columnconfigure(1,weight=1)
        self.label(form,'Name').grid(row=0,column=0,sticky='w',padx=(0,8),pady=2)
        ttk.Entry(form,textvariable=self.prism_name).grid(row=0,column=1,sticky='ew',pady=2)
        self.prism_mod_summary=tk.StringVar(value='Keine Mods ausgewählt')
        ttk.Label(form,textvariable=self.prism_mod_summary,style='Muted.TLabel').grid(row=1,column=1,sticky='w')
        self.btn(form,'Ausgewählte Mods…',self.prism_selected_dialog).grid(row=1,column=0,sticky='w',padx=(0,8),pady=2)
        self.prism_target_summary=tk.StringVar(value='Zielversion wird im Konzept festgelegt')
        ttk.Label(form,textvariable=self.prism_target_summary,style='Muted.TLabel').grid(row=2,column=0,columnspan=2,sticky='w',pady=4)
        r=self.row(self.prism_form);self.prism_controls=r;self.btn(r,'Mods suchen…',lambda:self.safe(self.prism_search)).pack(side='left');self.btn(r,'Kompatibilität prüfen',self.prism_prepare,True).pack(side='right')
        ttk.Label(self.prism_form,textvariable=self.prism_state,style='Muted.TLabel',wraplength=620).pack(anchor='w')
        r=self.row(self.prism_form);self.prism_create_button=self.btn(r,'Bestätigen & erstellen',self.prism_create,True);self.prism_create_button.pack(side='right');self.prism_bridge_button=self.btn(r,'Prism-Bridge…',self.prism_bridge_create,True);self.prism_bridge_button.pack(side='right',padx=4);self.prism_bridge_button.state(['disabled'])
        self.btn(r,'Prüfergebnis',self.prism_view_plan,lock=False).pack(side='left');self.btn(r,'Entwurf löschen',self.prism_reset_concept).pack(side='left',padx=4)
        self.prism_preview=tk.Text(self.prism_form,height=1) # retained for plan text, never packed
        self.prism_preview.configure(state='disabled')
        self.prism_composer_shell=design.RoundedPanel(self.prism_form,self,radius=26,padding=12);self.prism_composer_shell.pack(side='bottom',fill='x',pady=(4,0));composer=self.prism_composer_shell.body
        self.prism_prompt=tk.Text(composer,height=2,wrap='word',relief='flat',padx=8,pady=5);self.textwidgets.append(self.prism_prompt);self.prism_prompt.pack(fill='x')
        self.prism_prompt.bind('<Return>',lambda e:(self.prism_concept(),'break')[1]);self.prism_prompt.bind('<Shift-Return>',lambda e:(self.prism_prompt.insert('insert','\n'),'break')[1])
        r=self.row(composer);self.btn(r,'Modell wählen',self.models).pack(side='left')
        self.prism_send_button=self.btn(r,'Senden →',self.prism_concept,True);self.prism_send_button.pack(side='right')
        self.prism_stop_button=self.btn(r,'Stoppen',self.prism_stop,lock=False);self.prism_stop_button.pack(side='right',padx=4);self.prism_stop_button.state(['disabled'])
        ttk.Label(composer,text='Senden überträgt den Konzeptchat an ChatGPT.',style='Muted.TLabel',wraplength=460).pack(anchor='w')
        self.prism_chat_shell=design.RoundedPanel(self.prism_form,self,radius=26,padding=12);self.prism_chat_shell.pack(fill='both',expand=True)
        self.prism_conversation=self.text(self.prism_chat_shell.body,height=5,readonly=True);chat_format.readonly(self.prism_conversation)
        self.prism_restore_draft()
        self.prism_render_conversation();self.prism_update_summary()
        self.prism_create_button.state(['disabled'])
        self.prism_restoring=False
        for v in (self.prism_name,self.prism_mc,self.prism_loader,self.prism_lv,self.prism_projects):v.trace_add('write',lambda *_:self.prism_input_changed())
        self.prism_prompt.bind('<<Modified>>',self.prism_prompt_modified,add='+');self.prism_prompt.edit_modified(False)
        self.prism_conversation.bind('<Button-3>',self.prism_copy_menu)
        self.prism_conversation.bind('<Configure>',self.prism_conversation_resize,add='+');self.prism_reflow_timer=None;self.prism_render_width=0
    def prism_restore_draft(self):
        d=self.cfg.get('prism_draft',{})
        if not isinstance(d,dict) or d.get('schema')!=1:return
        for key,var,default in [('name',self.prism_name,'Mein Modpack'),('projects',self.prism_projects,''),('mc',self.prism_mc,''),('loader',self.prism_loader,'Automatisch'),('lv',self.prism_lv,'')]:
            value=d.get(key,default)
            if isinstance(value,str):var.set(value if key=='projects' else value[:4000])
        self.prism_names=prism.clean_project_names(d.get('mod_names'),self.prism_projects.get().split())
        rows=d.get('messages',[])
        if isinstance(rows,list):
            self.prism_messages=[{'role':m['role'],'content':m['content']} for m in rows if isinstance(m,dict) and m.get('role') in ('user','assistant') and isinstance(m.get('content'),str)]
        prompt=d.get('prompt','')
        if isinstance(prompt,str):self.prism_prompt.insert('1.0',prompt[:4000])
        self.prism_state.set('Entwurf wiederhergestellt · Plan erneut prüfen.')
    def prism_capture_draft(self):
        if self.prism_restoring:return
        name,projects,mc,loader,lv=self.prism_inputs()
        self.prism_names=prism.clean_project_names(self.prism_names,projects.split())
        d={'schema':1,'name':name,'projects':projects,'mc':mc,'loader':loader,'lv':lv,'prompt':self.prism_prompt.get('1.0','end-1c'),'messages':copy.deepcopy(self.prism_messages),'mod_names':dict(self.prism_names)}
        for key in ('name','projects','mc','loader','lv','prompt'):d[key]=self.clean(d[key])
        for m in d['messages']:m['content']=self.clean(m['content'])
        if len(json.dumps(d,ensure_ascii=False).encode())>4*1024*1024:raise ValueError('Entwurf zu groß zum Speichern. Bitte Konzept sichern.')
        self.cfg['prism_draft']=d
    def prism_save_draft(self):
        if self.prism_draft_timer is not None:
            self.after_cancel(self.prism_draft_timer);self.prism_draft_timer=None
        self.prism_capture_draft();self.persist_draft()
    def prism_schedule_draft(self):
        if self.prism_restoring:return
        if self.prism_draft_timer is not None:self.after_cancel(self.prism_draft_timer)
        self.prism_draft_timer=self.after(350,lambda:self.safe(self.prism_save_draft))
    def prism_prompt_modified(self,event=None):
        if self.prism_prompt.edit_modified():
            self.prism_prompt.edit_modified(False);self.prism_schedule_draft()
    def prism_input_changed(self):
        for row in self.prism_report:row['status']='Erneut prüfen';row['ok']=None
        self.prism_invalidate();self.prism_update_summary();self.prism_schedule_draft()
    def prism_update_summary(self):
        if hasattr(self,'prism_target_summary'):
            self.prism_target_summary.set('Minecraft '+self.prism_mc.get()+' · '+self.prism_loader.get()+(' '+self.prism_lv.get() if self.prism_lv.get() else '') if self.prism_mc.get() and self.prism_loader.get()!='Automatisch' else 'Zielversion wird im Konzept festgelegt')
        tokens=set(self.prism_projects.get().split())
        count=sum(r.get('ok') is False for r in self.prism_report if r.get('token') in tokens)
        self.prism_mod_summary.set((f'{len(tokens)} Mods ausgewählt'+(f' · {count} prüfen' if count else '')) if tokens else 'Keine Mods ausgewählt')
    def prism_invalidate(self):
        self.source_watch_stop()
        self.prism_plan=None;self.prism_approved_inputs=None;self.prism_partial=None;self.prism_partial_inputs=None
        if hasattr(self,'prism_bridge_button'):self.prism_bridge_button.state(['disabled'])
        if hasattr(self,'prism_preview'):self.settext(self.prism_preview,'')
        if hasattr(self,'prism_create_button'):
            self.prism_create_button.state(['disabled'])
            self.prism_state.set('Eingaben geändert – Installationsplan erneut prüfen.')
    def prism_sync_buttons(self):
        if self.busy or self.prism_plan is None:self.prism_create_button.state(['disabled'])
        if self.busy or self.prism_partial is None:self.prism_bridge_button.state(['disabled'])
        if self.prism_cancel is None:self.prism_stop_button.state(['disabled'])
        self.prism_prompt.configure(state='disabled' if self.busy else 'normal')
    def prism_view_plan(self):
        result=self.prism_preview.get('1.0','end-1c')
        if result:self.details_window('Prüfergebnis / Installationsplan',result)
        else:messagebox.showinfo('Prüfergebnis','Wähle Mods aus und klicke auf Kompatibilität prüfen.',parent=self)
    def prism_reset_concept(self):
        if self.busy:return
        if not messagebox.askyesno('Entwurf löschen','Alle Angaben und den Konzeptchat dieses Entwurfs löschen? Bestehende Modpacks bleiben erhalten.',parent=self):return
        self.prism_clear_draft()
    def prism_clear_draft(self):
        self.prism_restoring=True
        try:
            self.prism_messages=[];self.prism_pending_prompt='';self.prism_report=[];self.prism_names={}
            for v,value in [(self.prism_name,'Mein Modpack'),(self.prism_projects,''),(self.prism_mc,''),(self.prism_loader,'Automatisch'),(self.prism_lv,'')]:v.set(value)
            self.prism_prompt.configure(state='normal');self.prism_prompt.delete('1.0','end');self.settext(self.prism_preview,'')
            self.prism_invalidate();self.prism_update_summary();self.prism_render_conversation()
            self.prism_state.set('Neuer Entwurf · Beschreibe dein Modpack.')
        finally:self.prism_restoring=False
        self.prism_save_draft()
    def prism_copy_menu(self,event):
        w=self.prism_conversation;menu=tk.Menu(self,tearoff=False,bg=self.panel,fg=self.fg)
        at=w.index('@%d,%d'%(event.x,event.y))
        for kind,start,end,value in reversed(getattr(w,'_copy_regions',[])):
            if w.compare(start,'<=',at) and w.compare(at,'<',end):
                menu.add_command(label='Daten kopieren',command=lambda v=value:self.copy(v));break
        if w.tag_ranges('sel'):menu.add_command(label='Auswahl kopieren',command=lambda:self.copy(w.get('sel.first','sel.last')))
        menu.add_command(label='Konzept kopieren',command=lambda:self.copy('\n\n'.join(m['content'] for m in self.prism_messages)))
        try:menu.tk_popup(event.x_root,event.y_root)
        finally:menu.grab_release();menu.destroy()
        return 'break'
    def prism_conversation_resize(self,event=None):
        if self.prism_reflow_timer is not None:self.after_cancel(self.prism_reflow_timer)
        self.prism_reflow_timer=self.after(200,self.prism_conversation_reflow)
    def prism_conversation_reflow(self):
        self.prism_reflow_timer=None
        if not self.busy and not self.prism_conversation.tag_ranges('sel') and abs(self.prism_conversation.winfo_width()-self.prism_render_width)>60:self.prism_render_conversation()
    def prism_render_conversation(self):
        w=self.prism_conversation;self.prism_render_width=w.winfo_width()
        follow=w.yview()[1]>=.998;anchor=w.index('@0,0')
        w.configure(state='normal');w.delete('1.0','end');w._media_refs=[];w._visual_refs=[]
        for tag in w.tag_names():
            if tag.startswith('ps_table_'):w.tag_delete(tag)
        for tag in self.chat.tag_names():
            if tag.startswith('md_') or tag in ('user_name','assistant_name','welcome_sub'):
                options={k:v[-1] for k,v in self.chat.tag_configure(tag).items() if v[-1] not in ('',None)}
                if options:w.tag_configure(tag,**options)
        proxy=SimpleNamespace(simple_ui=self.simple_ui,table_tags=[],copy_regions=[],inline_chat_image=self.inline_chat_image,panel=self.panel,bg=self.bg,fg=self.fg,muted=self.muted,accent=self.accent,sel=self.sel,line=self.line)
        if not self.prism_messages:w.insert('end','Was für ein Modpack möchtest du bauen?\nZum Beispiel: Ein Technik-Modpack mit Create und langen Questreihen.\n','md_body')
        for m in self.prism_messages:
            w.insert('end','Du\n' if m['role']=='user' else 'Packsmith\n','assistant_name')
            chat_format.render(w,m['content'],proxy);w.insert('end','\n','md_space')
        if self.prism_pending_prompt:
            w.insert('end','Du\n','assistant_name');chat_format.render(w,self.prism_pending_prompt,proxy);w.insert('end','\nPacksmith arbeitet …\n','md_body')
        w._copy_regions=proxy.copy_regions;w.configure(state='disabled')
        if follow:w.see('end')
        else:w.yview(anchor)
    def prism_stop(self):
        if self.prism_cancel is not None:self.prism_cancel.set();self.prism_stop_button.state(['disabled']);self.status.set('Konzept wird gestoppt…')
    def prism_concept_finished(self):
        self.prism_stop_button.state(['disabled']);self.prism_pending_prompt='';self.prism_render_conversation()
    def prism_show_form(self):
        if self.busy:return
        self.nb.select(self.create_tab)
    def prism_show_overview(self):
        if self.busy:return
        self.nb.select(self.prism_tab)
    def prism_scan(self):
        if self.busy:return
        self.prism_loaded=True;cfg=copy.deepcopy(self.cfg)
        def work():
            try:
                c=prism.discover(cfg);rows=prism.instances(c);error=''
            except (OSError,ValueError) as e:c=prism.Connection('','','');rows=[];error=str(e)
            try:manual=known_instances(cfg)
            except OSError:manual=[p for p in cfg.get('instances',{}) if Path(p).is_dir()]
            try:
                cf=curseforge.discover(cfg);cf_rows=curseforge.instances(cf);cf_error=''
            except (OSError,ValueError) as e:cf=curseforge.Connection('');cf_rows=[];cf_error=str(e)
            icons={}
            for i,connection in [(i,c) for i in rows]+[(i,cf) for i in cf_rows]:
                if len(icons)>=64:break
                raw=curseforge.local_icon(i,connection)
                if raw:icons[str(i.game)]=raw
            brands={name:launcher_art.executable_icon(connection.executable) for name,connection in [('Prism',c),('CurseForge',cf)]}
            return c,rows,manual,error,cf,cf_rows,cf_error,icons,brands
        def done(result):
            old=self.prism_connection;self.prism_connection,self.prism_rows,self.manual_instances,self.prism_connection_error,self.cf_connection,self.cf_rows,self.cf_error,self.launcher_icons,self.brand_icons=result;self.pack_icon_cache.clear();self.brand_pictures.clear();self.prism_page=0
            if old!=self.prism_connection:self.prism_invalidate()
            self.prism_render()
        self.task('Launcher-Instanzen werden gelesen…',work,done)
    def prism_turn(self,step):
        if self.busy:return
        self.prism_page=max(0,self.prism_page+step);self.prism_render();self.prism_canvas.yview_moveto(0)
    def prism_render(self):
        if not hasattr(self,'prism_cards'):return
        c=self.prism_connection
        self.prism_connection_text.set(('Prism erkannt' if c.executable else 'Prism-Programmdatei fehlt')+' · '+str(len(self.prism_rows))+' Prism-Modpacks' if c and c.instances else 'Prism-Datenordner auswählen · portable Installation möglich')
        if self.prism_connection_error:self.prism_connection_text.set('Prism-Verbindung prüfen: '+self.clean(self.prism_connection_error))
        self.prism_connection_text.set(self.prism_connection_text.get()+' | '+('CurseForge: '+self.clean(self.cf_error) if self.cf_error else f'CurseForge: {len(self.cf_rows)} Modpacks' if self.cf_connection.instances else 'CurseForge nicht verbunden'))
        rows=[]
        launcher_rows=[(i,'Prism') for i in self.prism_rows]+[(i,'CurseForge') for i in self.cf_rows]
        listed={str(i.game.resolve()).casefold() if __import__('os').name=='nt' else str(i.game.resolve()) for i,_ in launcher_rows}
        local=[p for p in self.manual_instances if (str(Path(p).resolve()).casefold() if __import__('os').name=='nt' else str(Path(p).resolve())) not in listed]
        all_rows=launcher_rows+[(p,'Lokal') for p in local]
        total=len(all_rows);self.prism_page=min(self.prism_page,max(0,(total-1)//20));self.prism_page_text.set(f'{total} Modpacks · Seite {self.prism_page+1}/{max(1,(total+19)//20)}')
        for instance,source in all_rows[self.prism_page*20:(self.prism_page+1)*20]:
            if source=='Lokal':
                q=Path(instance);name=q.parent.name if q.name in ('minecraft','.minecraft') else q.name
                rows.append(design.CardRow(instance,name,('Lokales Modpack',),[design.CardAction('Bearbeiten',lambda v=instance:self.open_root(v),True)],fallback='◆',badge='Lokal'))
                continue
            if source=='Prism' and prism.bridge_pending(instance):
                actions=[design.CardAction('Bridge fortsetzen…',lambda v=instance:self.prism_bridge_review(v),True),design.CardAction('Starten',lambda:None,False,False)]
            elif source=='Prism':
                actions=[design.CardAction('Bearbeiten',lambda v=instance:self.prism_edit(v)),
                    design.CardAction('Starten',lambda v=instance:self.prism_start(v),True),
                    design.CardAction('Test-Logs',lambda v=instance:self.prism_logs(v))]
            else:
                actions=[design.CardAction('Bearbeiten',lambda v=instance:self.cf_edit(v)),
                    design.CardAction('Client öffnen',lambda v=instance:self.cf_open_client(v),True,bool(self.cf_connection.executable)),
                    design.CardAction('Mods finden…',lambda v=instance:self.cf_find_mod(v)),
                    design.CardAction('Test-Logs',lambda v=instance:self.cf_logs(v))]
            actions.append(design.CardAction('Reparieren…',lambda v=instance,s=source:self.prism_repair(v,s)))
            rows.append(design.CardRow(str(instance.game),instance.name,(f'Minecraft {instance.minecraft} · {instance.loader} {instance.loader_version} · {instance.mods} Mods'+(' · Bridge offen' if source=='Prism' and prism.bridge_pending(instance) else ''),),actions,self.launcher_picture(instance),'◆',source,self.brand_picture(source)))
        self.prism_cards.set_rows(rows,'Keine erkannten Instanzen. Verbinde deinen Launcher oder erstelle ein Modpack.')
    def brand_picture(self,source):
        if source in self.brand_pictures:return self.brand_pictures[source]
        raw=self.brand_icons.get(source)
        if not raw:return None
        try:
            img=tk.PhotoImage(master=self,data=base64.b64encode(raw).decode('ascii'))
            factor=max(1,(max(img.width(),img.height())+19)//20)
            if factor>1:img=img.subsample(factor)
            self.brand_pictures[source]=img;return img
        except tk.TclError:return None
    def launcher_picture(self,instance):
        key=str(instance.game)
        if key in self.pack_icon_cache:return self.pack_icon_cache[key]
        raw=self.launcher_icons.get(key)
        if not raw:return None
        try:
            img=tk.PhotoImage(master=self,data=base64.b64encode(raw).decode('ascii'))
            factor=max(1,(max(img.width(),img.height())+39)//40)
            if factor>1:img=img.subsample(factor)
            self.pack_icon_cache[key]=img
            return img
        except tk.TclError:return None
    def cf_configure(self):
        if self.busy:return
        d=tk.Toplevel(self,bg=self.bg);d.title('CurseForge verbinden');d.transient(self);d.geometry('680x270')
        root=tk.StringVar(value=self.cf_connection.instances);exe=tk.StringVar(value=self.cf_connection.executable)
        self.section(d,'CurseForge ohne API-Key','Wähle unter CurseForge → Einstellungen → Minecraft → Modding-Ordner den Unterordner Instances. Die Programmdatei ist optional.')
        for label,var,is_file in [('Instances-Ordner',root,False),('CurseForge-Programmdatei',exe,True)]:
            self.label(d,label).pack(anchor='w',padx=12)
            r=self.row(d);ttk.Entry(r,textvariable=var).pack(side='left',fill='x',expand=True,padx=10)
            def choose(v=var,f=is_file):
                p=filedialog.askopenfilename(parent=d) if f else filedialog.askdirectory(parent=d)
                if p:v.set(p)
            ttk.Button(r,text='Auswählen…',command=choose).pack(side='right',padx=10)
        def save():
            if self.busy:return
            values={'curseforge_instances':root.get().strip(),'curseforge_executable':exe.get().strip()}
            try:
                if not values['curseforge_instances'] or any(self.clean(v)!=v for v in values.values()):raise ValueError('Gültigen Instances-Ordner ohne Zugangsdaten auswählen.')
                c=curseforge.discover(values)
                if c.executable:c.command()
            except (OSError,ValueError) as e:messagebox.showerror('CurseForge',self.clean(str(e)),parent=d);return
            self.cfg.update(values);self.safe(self.save);d.destroy();self.prism_loaded=False;self.prism_scan()
        ttk.Button(d,text='Speichern & prüfen',command=save,style='Accent.TButton').pack(anchor='e',padx=12,pady=8);d.grab_set()
    def cf_edit(self,instance):
        def f():
            current=curseforge.verify_instance(self.cf_connection,instance)
            self.open_root(str(current.game))
            if self.ws and self.ws.root==current.game:
                self.project_name.set(current.name)
                self.version.set('' if current.minecraft=='unbekannt' else current.minecraft)
                self.loader.set('' if current.loader=='unbekannt' else current.loader)
                self.instance_info.set(f'Minecraft {current.minecraft} · {current.loader} {current.loader_version}')
        self.safe(f)
    def cf_open_client(self,instance):
        def f():
            c=self.cf_connection;current=curseforge.verify_instance(c,instance)
            if not messagebox.askyesno('CurseForge öffnen','CurseForge öffnen? Wähle dort das gewünschte Profil. Packsmith startet Minecraft nicht automatisch.',parent=self):return
            def work():
                before=prism.log_snapshot(current.game);curseforge.open_client(c);return before
            def done(before):
                self.prism_tests[str(current.game)]=before;self.status.set('CurseForge geöffnet · Profil im Client auswählen.')
            self.task('CurseForge wird geöffnet…',work,done)
        self.safe(f)
    def cf_logs(self,instance):
        def f():
            current=curseforge.verify_instance(self.cf_connection,instance)
            before=self.prism_tests.get(str(current.game))
            if before is None:raise ValueError('Zuerst Client öffnen und das Profil dort starten.')
            self.task('Neue Test-Logs werden ausgewertet…',lambda:prism.test_report(current.game,before),lambda report:self.details_window('CurseForge-Testbericht',report))
        self.safe(f)
    def cf_find_mod(self,instance=None,initial=''):
        from tkinter import simpledialog
        if self.busy:return
        if instance:curseforge.verify_instance(self.cf_connection,instance)
        query=simpledialog.askstring('CurseForge-Mod finden','Modname (offizielle Webseite; Installation im Client bestätigen):',parent=self,initialvalue=initial)
        if not query:return
        if self.clean(query)!=query:raise ValueError('Suchbegriff enthält möglicherweise Zugangsdaten.')
        name=instance.name if instance else 'dein Zielprofil'
        if messagebox.askyesno('Externe Installation',f'Öffne die offizielle CurseForge-Suche für {query}. Wähle eine passende Version und bestätige im Client die Installation in {name}. Danach in Packsmith aktualisieren (bei Prism ggf. autorisierten JAR-Import verwenden). Packsmith lädt hier nichts selbst herunter.',parent=self):
            webbrowser.open(curseforge.search_url(query))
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
                self.project_name.set(current.name);self.version.set(current.minecraft);self.loader.set('' if current.loader=='unbekannt' else current.loader)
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
    def prism_repair(self,instance,source='Prism'):
        if self.busy:return
        def f():
            if self.proc and self.proc.poll() is None:raise ValueError('Minecraft und Launcher zuerst schließen.')
            if self.ws and self.ws.root==instance.game and self.ws.pending:raise ValueError('Zuerst vorhandene Änderungen anwenden oder verwerfen.')
            c=self.prism_require_connection() if source=='Prism' else self.cf_connection
            verify=prism.verify_instance if source=='Prism' else curseforge.verify_instance
            current=verify(c,instance);roots=tuple(self.prism_rows+self.cf_rows)
            def work():return dependencies.repair_plan(current,roots,lambda msg:self.events.put(('progress',None,msg)))
            def done(result):
                w,before,logs,warnings=result
                if not w.pending:
                    self.details_window('Reparaturprüfung','Keine sicher fehlende Pflichtabhängigkeit gefunden. Kein Nachweis eines erfolgreichen Spielstarts.\n\n'+self.clean(logs));return
                preview='\n'.join(w.pending)+'\n\n'+'\n'.join(warnings)+'\n\n'+self.clean(logs)[:1800]
                if not messagebox.askyesno('Reparaturplan',preview+'\n\nDiese neuen Mods installieren? Minecraft und Launcher müssen geschlossen sein. Bestehende Dateien werden nicht ersetzt; ein Backup wird angelegt.',parent=self):return
                def apply():
                    verify(c,current)
                    return dependencies.apply_repair(w,before)
                def applied(name):
                    self.status.set('Reparatur gesichert: '+name+' · Teststart möglich.')
                    if self.ws and self.ws.root==w.root:self.refresh(True)
                    else:self.prism_scan()
                self.task('Reparatur mit Backup anwenden…',apply,applied)
            self.task('Logs und Pflichtabhängigkeiten prüfen…',work,done)
        self.safe(f)
    def prism_inputs(self):
        return (self.prism_name.get(),self.prism_projects.get(),self.prism_mc.get().strip(),self.prism_loader.get(),self.prism_lv.get().strip())
    def prism_prepare(self,automatic=False):
        if self.busy:return
        def f():
            inputs=self.prism_inputs();name,projects,mc,loader,lv=inputs;parsed=prism.parse_projects(projects);cfg=copy.deepcopy(self.cfg);roots=tuple(self.prism_rows+self.cf_rows);names=dict(self.prism_names)
            self.prism_invalidate()
            def done(result):
                if self.prism_inputs()!=inputs:return
                plan,rows,error,stamp,target,partial=result
                if target and error:
                    g,l,v=target
                    if not self.prism_mc.get().strip():self.prism_mc.set(g)
                    if self.prism_loader.get()=='Automatisch':self.prism_loader.set(l)
                    if not self.prism_lv.get().strip():self.prism_lv.set(v)
                self.prism_report=[dict(row) for row in rows];self.prism_remember_names(rows);self.prism_update_summary()
                if error:
                    self.prism_state.set('Mods noch offen · Ausgewählte Mods / Beschaffen öffnen.');self.settext(self.prism_preview,self.clean(error))
                    if partial is not None:
                        self.prism_partial=partial;self.prism_partial_inputs=self.prism_inputs();self.prism_bridge_button.state(['!disabled']);self.prism_state.set('Mods offen · direkt im neuen Prism-Modpack beschaffen (Prism-Bridge).')
                    if stamp is not None:self.source_watch_start(self.prism_inputs(),cfg,stamp)
                    if not automatic:self.details_window('Planprüfung',self.clean(error))
                    return
                if not self.prism_mc.get():self.prism_mc.set(plan.minecraft)
                if self.prism_loader.get()=='Automatisch':self.prism_loader.set(plan.loader)
                if not self.prism_lv.get():self.prism_lv.set(plan.loader_version)
                self.prism_report=rows;self.prism_update_summary();self.prism_plan=plan;self.prism_approved_inputs=self.prism_inputs()
                self.settext(self.prism_preview,prism.describe(plan))
                self.prism_state.set('Plan geprüft · Minecraft '+plan.minecraft+' · '+plan.loader+' · '+str(len(plan.files))+' Dateien')
                self.prism_create_button.state(['!disabled'])
            def work():
                rows=[];target=None;network_stopped=False;partial=None
                try:
                    current=list(roots)
                    try:current.extend(curseforge.instances(curseforge.discover(cfg)))
                    except (OSError,ValueError):pass
                    try:current.extend(prism.instances(prism.discover(cfg)))
                    except (OSError,ValueError):pass
                    plan=sources.unified_plan(name,parsed,mc,'' if loader=='Automatisch' else loader,lv,instances=current,report=rows,progress=lambda s:self.events.put(('progress',None,s)),names=names);error=None
                except (ValueError,RuntimeError) as e:
                    plan=None;error=str(e);target=getattr(e,'target',None);partial=getattr(e,'partial_plan',None)
                    if isinstance(e,prism.PlanCheckError):rows=[dict(row) for row in e.rows]
                    network_stopped=getattr(e,'network_stopped',False) or any(x in str(e) for x in ('HTTP 401','HTTP 403','HTTP 429'))
                stamp=None  # Local libraries cannot resolve an unverified online version.
                return plan,rows,error,stamp,target,partial
            self.task('Kompatible Versionen und Pflichtabhängigkeiten werden geprüft…',work,done)
        self.safe(f)
    def source_watch_stop(self):
        if self.source_watch_timer is not None:
            self.after_cancel(self.source_watch_timer);self.source_watch_timer=None
        self.source_watch_inputs=None;self.source_watch_queue=None;self.source_watch_stamp=None;self.source_watch_candidate=None;self.source_watch_cfg=None
    def source_watch_start(self,inputs,cfg,stamp):
        self.source_watch_stop();self.source_watch_inputs=inputs;self.source_watch_cfg=cfg;self.source_watch_stamp=stamp
        self.source_watch_timer=self.after(5000,self.source_watch_tick)
    def source_watch_tick(self):
        self.source_watch_timer=None
        if self.source_watch_inputs!=self.prism_inputs():self.source_watch_stop();return
        if self.busy or self.nb.select()!=str(self.create_tab):
            self.source_watch_timer=self.after(5000,self.source_watch_tick);return
        if self.source_watch_queue is None:
            q=queue.Queue(maxsize=1);self.source_watch_queue=q;cfg=self.source_watch_cfg
            def scan():
                try:q.put_nowait(sources.source_stamp(cfg))
                except Exception:q.put_nowait(None)
            threading.Thread(target=scan,daemon=True).start()
        else:
            try:stamp=self.source_watch_queue.get_nowait()
            except queue.Empty:stamp=None
            else:
                self.source_watch_queue=None
                if stamp is not None and stamp!=self.source_watch_stamp:
                    if stamp==self.source_watch_candidate:
                        self.source_watch_stop();self.prism_prepare(automatic=True);return
                    self.source_watch_candidate=stamp
                else:self.source_watch_candidate=None
        self.source_watch_timer=self.after(1000 if self.source_watch_queue is not None else 5000,self.source_watch_tick)
    def prism_create(self):
        def f():
            c=self.prism_require_connection();plan=self.prism_plan
            if plan is None or self.prism_approved_inputs!=self.prism_inputs():raise ValueError('Installationsplan erneut prüfen.')
            prism.checked_root(c)
            if self.proc and self.proc.poll() is None:raise ValueError('Prism zuerst vollständig schließen.')
            if not messagebox.askyesno('Neue Instanz anlegen',prism.describe(plan)+'\n\nZiel: '+c.instances+'\nPrism vollständig schließen. Bestätigst du Download, automatische Nachbeschaffung von Pflichtabhängigkeiten und Installation ausschließlich in einer neuen Instanz? Nicht beschaffbare Pflichtabhängigkeiten bleiben in der Bridge offen.',parent=self):return
            history=copy.deepcopy(self.prism_messages);roots=tuple(self.prism_rows+self.cf_rows);self.prism_invalidate()
            def work():
                progress=lambda s:self.events.put(('progress',None,s))
                instance=prism.create(c,plan,progress,resolve=dependencies.resolver(roots,progress),allow_dependency_bridge=True)
                error=None
                try:
                    if history:Chats(instance.game).seed_concept(history,prism.describe(plan))
                except Exception as e:error=str(e)
                return instance,error
            def done(result):
                instance,error=result;self.prism_show_overview();self.prism_rows=[instance,*self.prism_rows];self.prism_page=0;self.prism_render();self.prism_canvas.yview_moveto(0)
                pending=prism.bridge_pending(instance)
                self.status.set('Zielinstanz erstellt · Pflichtabhängigkeiten offen.' if pending else 'Neue Instanz erstellt: '+instance.name+' · Bearbeiten oder Starten auswählen.')
                if error:messagebox.showwarning('Modpack erstellt','Konzept konnte nicht gespeichert werden. Entwurf bleibt erhalten. '+self.clean(error),parent=self)
                else:
                    self.prism_clear_draft()
                    if pending:self.prism_bridge_review(instance,open_launcher=True,auto=True)
                    elif not (self.ws and self.ws.pending):self.prism_edit(instance)
            self.task('Neue Instanz wird vorbereitet…',work,done)
        self.safe(f)
    def prism_bridge_create(self):
        def f():
            c=self.prism_require_connection();plan=self.prism_partial
            if plan is None or self.prism_partial_inputs!=self.prism_inputs():raise ValueError('Plan erneut prüfen.')
            c.command()
            missing=[dict(x) for x in self.prism_report if x.get('ok') is False]
            if not missing:raise ValueError('Keine offenen Mods.')
            if self.proc and self.proc.poll() is None:raise ValueError('Prism zuerst schließen.')
            summary=prism.describe(plan)+'\n\nOffen (noch nicht auf CurseForge bestätigt):\n'+'\n'.join(x['name'] for x in missing)
            if not messagebox.askyesno('Prism Download Bridge',summary+'\n\nNeue Zielinstanz anlegen und eindeutige CurseForge-Projekte über die offizielle Prism-Oberfläche beschaffen? Bei unklaren Dialogen bleibt die Bridge offen.',parent=self):return
            history=copy.deepcopy(self.prism_messages);roots=tuple(self.prism_rows+self.cf_rows);self.prism_invalidate()
            def work():
                progress=lambda s:self.events.put(('progress',None,s))
                instance=prism.create(c,plan,progress,bridge_missing=missing,resolve=dependencies.resolver(roots,progress))
                problem=None
                try:
                    if history:Chats(instance.game).seed_concept(history,summary)
                except Exception as e:problem=str(e)
                return instance,problem
            def done(result):
                instance,problem=result;self.prism_rows=[instance,*self.prism_rows];self.prism_page=0;self.prism_show_overview();self.prism_render()
                if not problem:self.prism_clear_draft()
                else:messagebox.showwarning('Bridge','Entwurf bleibt erhalten: '+self.clean(problem),parent=self)
                self.status.set('Zielinstanz erstellt · Download Bridge offen.')
                self.prism_bridge_review(instance,open_launcher=True,auto=True)
            self.task('Prism-Zielinstanz vorbereiten…',work,done)
        self.safe(f)
    def prism_bridge_review(self,instance,open_launcher=False,auto=False,automation_note=''):
        if self.busy:return
        def f():
            c=self.prism_require_connection()
            def initial():
                try:stamp=bridge.download_stamp(c,instance)
                except (OSError,ValueError,RuntimeError):stamp=None
                return bridge.review(c,instance),stamp
            def done(value):
                result,baseline=value
                current,rows,issues,warnings,_=result
                d=tk.Toplevel(self,bg=self.bg);d.title('Prism Download Bridge');d.geometry('760x580');d.transient(self)
                self.section(d,current.name,'Windows-Automatik versucht eindeutige CurseForge-Projekte in der Zielinstanz zu beschaffen. Unklare Dialoge: in Prism unter Mods → Mods herunterladen → CurseForge manuell fortsetzen.')
                dark=design.THEMES[design.normalize(self.theme.get())][-1]
                status=tk.StringVar(master=d,value=automation_note or 'Dateien werden bei Änderungen automatisch geprüft.')
                ttk.Label(d,textvariable=status,style='Muted.TLabel',wraplength=700).pack(anchor='w',padx=8)
                summary=ttk.Frame(d);summary.pack(fill='x',padx=8,pady=4)
                def render_summary():
                    for child in summary.winfo_children():child.destroy()
                    for title,lines,color in [('Blockierende Fehler',issues,'#ffb3b3' if dark else '#982e2e'),('Warnungen – nicht vollständig prüfbar',warnings,'#ffdb91' if dark else '#805500')]:
                        if not lines:continue
                        ttk.Label(summary,text=title+' ('+str(len(lines))+')',foreground=color,style='Section.TLabel').pack(anchor='w')
                        ttk.Label(summary,text=self.clean('\n'.join(lines[:4]))+('\nWeitere: '+str(len(lines)-4) if len(lines)>4 else ''),foreground=color,wraplength=700).pack(anchor='w')
                        if len(lines)>4:self.btn(summary,'Alle anzeigen',lambda t=title,v=tuple(lines):self.details_window(t,'\n'.join(v)),lock=False).pack(anchor='w')
                render_summary()
                _,cards=self.card_area(d)
                def render_cards():
                    cards.set_rows([design.CardRow(x['token'],prism.project_display_name(x['token'],{x['token']:x['name']}),(x['status'],),[design.CardAction('Suchbegriff kopieren',lambda v=prism.project_search_term(x['token'],x['name']):self.copy(v))],fallback='✓' if x['ok'] else '○') for x in rows],'Keine offenen Mods.')
                render_cards()
                footer=self.row(d)
                def open_target():
                    self.safe(lambda:prism.show_instance(c,current))
                def recheck():
                    d.destroy();self.prism_bridge_review(current)
                def finish():
                    if self.busy:return
                    if not messagebox.askyesno('Bridge abschließen','Prism-Downloads beendet? Prüfergebnis bestätigt nur Dateien und Metadaten, keinen erfolgreichen Spielstart. '+('Abhängigkeitshinweise beachten.' if warnings else ''),parent=d):return
                    d.destroy()
                    def finished(value):
                        final,_,_=value;self.prism_rows=[final if x.id==final.id else x for x in self.prism_rows];self.prism_render();self.status.set('Download Bridge abgeschlossen · Teststart möglich.')
                    self.task('Zielinstanz abschließend prüfen…',lambda:bridge.finish(c,current),finished)
                def run_auto(already_open=False):
                    if self.busy:return
                    if not already_open and not messagebox.askyesno('Prism-Automatik','Eindeutige offene CurseForge-Projekte in dieser Zielinstanz über Prism suchen und bei verifizierter Auswahl herunterladen?',parent=d):return
                    if not already_open:prism.show_instance(c,current)
                    cancel=threading.Event()
                    auto_button.state(['disabled'])
                    stop=self.btn(footer,'Automatik stoppen',cancel.set,lock=False);stop.pack(side='left')
                    d.protocol('WM_DELETE_WINDOW',cancel.set)
                    def work():
                        try:return prism_automation.automate(c,current,rows,cancel,lambda msg:self.events.put(('progress',None,msg)))
                        except (OSError,ValueError,RuntimeError) as exc:return 'Automatik angehalten: '+str(exc)
                    def finished(note):
                        if d.winfo_exists():d.destroy()
                        self.prism_bridge_review(current,automation_note=note)
                    self.task('Offizielle Prism-Downloads prüfen…',work,finished)
                self.btn(footer,'Prism öffnen',open_target,True,lock=False).pack(side='left')
                auto_button=self.btn(footer,'Automatisch beschaffen',lambda:self.safe(run_auto),True,lock=False);auto_button.pack(side='left',padx=4)
                can_auto=prism_automation.available() and not issues and any(not x['ok'] and x['token'].startswith('cf:') for x in rows)
                if not can_auto:auto_button.state(['disabled'])
                self.btn(footer,'Erneut prüfen',recheck,lock=False).pack(side='left',padx=4)
                button=self.btn(footer,'Abschließen',finish,True,lock=False);button.pack(side='right')
                if issues or not all(x['ok'] for x in rows):button.state(['disabled'])
                gate=bridge.StableChanges(baseline);pending=None;timer=None
                def close_watch(event=None):
                    nonlocal timer
                    if event is not None and event.widget is not d:return
                    if timer is not None:
                        d.after_cancel(timer);timer=None
                d.bind('<Destroy>',close_watch,add='+')
                def tick():
                    nonlocal pending,timer,rows,issues,warnings
                    timer=None
                    if not d.winfo_exists():return
                    if self.busy:
                        timer=d.after(2000,tick);return
                    if pending is None:
                        q=queue.Queue(maxsize=1);pending=q
                        def sample():
                            try:
                                stamp=bridge.download_stamp(c,current)
                                checked=None
                                if gate.observe(stamp):
                                    checked=bridge.review(c,current)
                                    if bridge.download_stamp(c,current)!=stamp:checked=None
                                q.put((stamp,checked,None))
                            except Exception as e:
                                gate.observe(None);q.put((None,None,type(e).__name__))
                        threading.Thread(target=sample,daemon=True).start()
                    else:
                        try:stamp,checked,error=pending.get_nowait()
                        except queue.Empty:pass
                        else:
                            pending=None
                            if error:
                                status.set('Dateien noch nicht prüfbar. Automatische Prüfung bleibt aktiv.')
                                auto_button.state(['disabled']);button.state(['disabled'])
                                gate.accept(None)
                            elif checked is not None:
                                gate.accept(stamp)
                                _,rows,issues,warnings,_=checked
                                render_summary();render_cards()
                                auto_button.state(['!disabled'] if prism_automation.available() and not issues and any(not x['ok'] and x['token'].startswith('cf:') for x in rows) else ['disabled'])
                                button.state(['disabled'] if issues or not all(x['ok'] for x in rows) else ['!disabled'])
                                status.set('Dateiänderungen automatisch geprüft.')
                    timer=d.after(500 if pending is not None else 2000,tick)
                timer=d.after(2000,tick)
                if open_launcher:
                    open_target()
                    if auto and can_auto:run_auto(already_open=True)
            self.task('Bridge-Dateien und Herkunft prüfen…',initial,done)
        self.safe(f)
    def prism_external_profiles(self):
        if self.busy:return
        c=self.prism_require_connection();mc=self.prism_mc.get().strip();loader=self.prism_loader.get()
        if not mc or loader not in prism.UIDS:raise ValueError('Zielversion und Loader zuerst festlegen.')
        d=tk.Toplevel(self,bg=self.bg);d.title('Prism-Moddownloads');d.transient(self);d.geometry('680x340')
        self.section(d,'Prism als Downloadquelle','Wähle ein geeignetes Profil. Installiere dort die fehlenden Mods über Mods → Mods herunterladen. Packsmith prüft neue Dateien im offenen Entwurf automatisch. Bestehende Profile werden nicht von Packsmith verändert.')
        _,cards=self.card_area(d);models=[]
        for i in self.prism_rows:
            if i.minecraft!=mc or i.loader!=loader:continue
            def show(instance=i):
                if self.busy:return
                prism.show_instance(c,instance);d.destroy()
            models.append(design.CardRow(i.id,i.name,(f'Minecraft {i.minecraft} · {i.loader} {i.loader_version}',),[design.CardAction('Profil öffnen',show,True)]))
        cards.set_rows(models,'Kein passendes Prism-Profil erkannt. Öffne Prism und erstelle bei Bedarf ein Downloadprofil.')
        footer=self.row(d);self.btn(footer,'Prism öffnen',lambda:(self.prism_open_launcher(),d.destroy())).pack(side='left')
        self.btn(footer,'Schließen',d.destroy,lock=False).pack(side='right');d.grab_set()
    def prism_remember_names(self,rows):
        tokens=self.prism_projects.get().split()
        found={r['token']:r.get('name') for r in rows if r.get('token') in tokens}
        self.prism_names.update(prism.clean_project_names(found,tokens));self.prism_schedule_draft()
    def prism_acquire(self,token):
        # The user selected this external action; no second confirmation for a web search.
        if self.busy:return
        query=token.removeprefix('cf:')
        if self.clean(query)!=query:raise ValueError('Ungültiger Suchbegriff.')
        if token.startswith('cf:'):
            # No guessed project slug or CDN URL.
            row=next((x for x in self.prism_report if x.get('token')==token),{})
            query=prism.project_search_term(token,row.get('name') or self.prism_names.get(token))
        self.status.set('Installiere die fehlende Mod in einem passenden verbundenen Profil; Packsmith prüft neue Dateien automatisch.')
        webbrowser.open(curseforge.search_url(query))
    def prism_manifest(self,import_prism=False):
        if self.busy:return
        def f():
            name,projects,mc,loader,lv=self.prism_inputs()
            approved=(self.prism_plan is not None and self.prism_approved_inputs==self.prism_inputs()) or (self.prism_partial is not None and self.prism_partial_inputs==self.prism_inputs())
            if not approved:raise ValueError('Zuerst Kompatibilität für die festgelegte Zielversion prüfen.')
            connection=self.prism_require_connection() if import_prism else None
            if connection:connection.command()
            requested={int(pid) for s,pid in prism.parse_projects(projects) if s=='CurseForge'}
            if not requested or not mc or loader not in prism.UIDS or not lv:raise ValueError('Zuerst Konzept und Kompatibilitätsprüfung abschließen. Für einen CurseForge-Manifestexport müssen verifizierte Projekt- und Datei-IDs vorliegen.')
            src=filedialog.askopenfilename(parent=self,title='Offiziellen CurseForge-Export wählen',filetypes=[('ZIP','*.zip')])
            if not src:return
            dst=filedialog.asksaveasfilename(parent=self,title='Manifest-ZIP speichern (neue Datei)',defaultextension='.zip',filetypes=[('ZIP','*.zip')])
            if not dst:return
            def work():
                pairs=sources.manifest_pairs(src,mc,loader,lv)
                if not requested.issubset(pairs):raise ValueError('Nicht alle benötigten Datei-IDs im Export enthalten.')
                sources.write_manifest(dst,name,mc,loader,lv,{pid:pairs[pid] for pid in requested})
                if connection:prism.import_manifest(connection,dst)
            def done(_):
                self.status.set('Manifest an Prism übergeben · Import im Client prüfen.' if connection else 'Manifest erstellt · im offiziellen Client importieren.')
                if not connection:messagebox.showinfo('Manifest','ZIP erstellt. Importiere sie in CurseForge als neues Profil; danach Plan erneut prüfen. Abhängigkeiten und Client-Verhalten separat prüfen.',parent=self)
            self.task('Manifest wird geprüft und erstellt…',work,done)
        self.safe(f)
    def prism_concept(self):
        if self.busy:return
        def f():
            if not self.session.ready or not self.model.get().strip():raise ValueError('Bitte zuerst ChatGPT anmelden, Credit-Sperre bestätigen und Modell wählen.')
            prompt=self.prism_prompt.get('1.0','end-1c').strip()
            if not prompt:return
            if len(prompt)>4000 or self.clean(prompt)!=prompt:raise ValueError('Text zu lang oder enthält mögliche Zugangsdaten.')
            model=self.model.get().strip();history=copy.deepcopy(self.prism_messages)
            target=(self.prism_mc.get(),self.prism_loader.get() if self.prism_loader.get()!='Automatisch' else '')
            self.prism_save_draft()
            self.prism_cancel=CancelToken();cancel=self.prism_cancel;self.work_started=time.monotonic()
            self.prism_stop_button.state(['!disabled']);self.prism_pending_prompt=prompt;self.prism_render_conversation()
            def done(result):
                follow=self.prism_conversation.yview()[1]>=.998
                self.prism_messages.extend([{'role':'user','content':prompt},{'role':'assistant','content':self.clean(result['concept'])}])
                self.prism_prompt.configure(state='normal');self.prism_prompt.delete('1.0','end')
                if not target[0] and result.get('minecraft'):self.prism_mc.set(result['minecraft'])
                if not target[1] and result.get('loader'):self.prism_loader.set(result['loader'])
                self.prism_name.set(result['name'] or 'Mein Modpack')
                self.prism_names=prism.clean_project_names({**self.prism_names,**result.get('mod_names',{})},result['mods'])
                self.prism_projects.set(' '.join(result['mods']))
                self.prism_state.set('Mods auswählen, dann Kompatibilität prüfen.')
                self.prism_render_conversation();self.prism_save_draft()
                if follow:self.prism_conversation.see('end')
            self.task('Modpack-Konzept wird entworfen…',lambda:prism.concept(self.session,model,prompt,history,cancel,target=target),done)
        self.safe(f)
    def prism_selected_dialog(self):
        if self.busy:return
        d=tk.Toplevel(self,bg=self.bg);d.title('Ausgewählte Mods');d.geometry('720x560');d.transient(self)
        self.section(d,'Ausgewählte Mods','Modlogos und Projektnamen werden seitenweise geladen. Die Kompatibilität wird separat geprüft.')
        page=0;attempted=set();page_size=12
        nav=self.row(d);counter=tk.StringVar()
        ttk.Label(nav,textvariable=counter,style='Muted.TLabel').pack(side='left')
        canvas,cards=self.card_area(d)
        def draw(load=True):
            nonlocal page
            if not d.winfo_exists():return
            rows=[]
            tokens=list(dict.fromkeys(self.prism_projects.get().split()))
            page=min(page,max(0,(len(tokens)-1)//page_size));visible=tokens[page*page_size:(page+1)*page_size]
            counter.set(f'{len(tokens)} Mods · Seite {page+1}/{max(1,(len(tokens)+page_size-1)//page_size)}')
            prev.state(['!disabled'] if page else ['disabled']);nxt.state(['!disabled'] if (page+1)*page_size<len(tokens) else ['disabled'])
            by_token={r['token']:r for r in self.prism_report}
            for token in visible:
                meta=by_token.get(token,{})
                name=prism.project_display_name(token,{**self.prism_names,**prism.clean_project_names({token:meta.get('name')},[token])})
                if name.startswith('Unbekanntes '):name+=' · Mod '+str(tokens.index(token)+1)
                state=meta.get('ok');prefix='✓ ' if state is True else '⚠ ' if state is False else '○ '
                source=meta.get('provider') or ('CurseForge' if token.startswith('cf:') else 'Modrinth')
                def remove(t=token):
                    if self.busy:return
                    self.prism_projects.set(' '.join(x for x in self.prism_projects.get().split() if x!=t));draw()
                actions=[design.CardAction('Entfernen',remove)]
                if state is False or token.startswith('cf:'):
                    def replace(t=token,n=meta.get('name') or self.prism_names.get(token)):
                        if self.busy:return
                        d.destroy();self.safe(lambda:self.prism_search(prism.project_search_term(t,n),replace=t))
                    actions.append(design.CardAction('Beschaffen…',lambda t=token:self.safe(lambda:self.prism_acquire(t)),True));actions.append(design.CardAction('Ersetzen…',replace))
                rows.append(design.CardRow(token,name,(source+' · '+prefix+meta.get('status','Noch nicht geprüft'),),actions,self.cached_picture(meta),'◆'))
            cards.set_rows(rows,'Noch keine Mods ausgewählt.')
            if not load or self.busy:return
            pending=[(t,dict(by_token.get(t,{}))) for t in visible if t not in attempted]
            if not pending:return
            attempted.update(t for t,_ in pending);names=dict(self.prism_names);roots=tuple(self.prism_rows+self.cf_rows);mc=self.prism_mc.get();loader=self.prism_loader.get()
            def work():
                result=[]
                cf_ids={t[3:] for t,_ in pending if t.startswith('cf:')}
                if cf_ids and mc and loader in prism.UIDS:
                    names.update(sources.local_cf_names(sources.local_index(roots,mc,loader,cf_ids=cf_ids),cf_ids))
                for t,meta in pending:
                    if not meta or (not meta.get('icon_url') and meta.get('ok') is not False):
                        try:found=prism.catalog_card(t,names=names)
                        except ValueError as e:found=dict(token=t,name=prism.project_display_name(t,names),status=str(e),ok=None,provider='Extern')
                        if meta.get('ok') is not None:found.update(status=meta['status'],ok=meta['ok'],provider=meta.get('provider',found['provider']))
                        meta=found
                    if knowledge.image_url(meta.get('icon_url')):knowledge.icon_file(meta['icon_url'])
                    result.append(meta)
                return result
            def done(rows):
                current=set(self.prism_projects.get().split());updated={r['token']:r for r in rows if r.get('token') in current}
                self.prism_report=[r for r in self.prism_report if r.get('token') not in updated]+list(updated.values())
                self.prism_remember_names(updated.values());self.prism_update_summary()
                if d.winfo_exists():draw(False)
            self.task('Modlogos und Projektdaten werden geladen…',work,done)
        def turn(step):
            nonlocal page
            if self.busy:return
            page=max(0,page+step);canvas.yview_moveto(0);draw()
        nxt=self.btn(nav,'Weiter →',lambda:turn(1),lock=False);nxt.pack(side='right')
        prev=self.btn(nav,'← Zurück',lambda:turn(-1),lock=False);prev.pack(side='right',padx=4)
        footer=self.row(d)
        self.btn(footer,'Schließen',d.destroy,lock=False).pack(side='right',padx=8)
        def search():
            if self.busy:return
            d.destroy();self.safe(self.prism_search)
        self.btn(footer,'Weitere Mods suchen…',search,lock=False).pack(side='left',padx=8)
        def recheck():
            if self.busy:return
            d.destroy();self.prism_prepare()
        self.btn(footer,'Quellen erneut prüfen',recheck,True,lock=False).pack(side='left',padx=4)
        self.btn(footer,'Prism-Downloads…',lambda:self.safe(self.prism_external_profiles),lock=False).pack(side='left',padx=4)
        d.grab_set();draw()
    def prism_search(self,initial='',replace=None):
        if self.busy:return
        from tkinter import simpledialog
        query=simpledialog.askstring('Modsuche','Modname oder Stichwort (Modrinth; weitere Mods über Prism):',parent=self,initialvalue=initial)
        if not query:return
        if self.clean(query)!=query:raise ValueError('Suchbegriff enthält möglicherweise Zugangsdaten.')
        _,_,mc,loader,_=self.prism_inputs();key=''
        def work():
            rows,warnings=prism.catalog_search(query[:200],mc,'' if loader=='Automatisch' else loader,key)
            for row in rows:
                if knowledge.image_url(row.get('icon_url')):knowledge.icon_file(row['icon_url'])
            return rows,warnings
        def done(result):
            rows,warnings=result
            d=tk.Toplevel(self,bg=self.bg);d.title('Mods finden');d.geometry('760x580');d.transient(self)
            self.section(d,'Passende Mods auswählen','Wähle den richtigen Mod und Anbieter. Kompatibilität anschließend separat prüfen.')
            for warning in warnings:ttk.Label(d,text=self.clean(warning),style='Muted.TLabel',wraplength=700).pack(anchor='w',padx=8)
            canvas,cards=self.card_area(d);models=[];buttons={}
            for meta in rows:
                pid=meta['token']
                def add(m=meta):
                    if self.busy:return
                    tokens=self.prism_projects.get().split()
                    if replace is not None:tokens=[t for t in tokens if t!=replace]
                    if m['token'] not in tokens:tokens.append(m['token'])
                    self.prism_report=[r for r in self.prism_report if r.get('token') not in (m['token'],replace)]+[m.copy()]
                    self.prism_projects.set(' '.join(tokens));self.prism_remember_names([m]);self.prism_update_summary()
                    if replace is not None:d.destroy();self.prism_selected_dialog();return
                    buttons[m['token']].text='Ausgewählt';buttons[m['token']].enabled=False;cards.request_render()
                already=replace is None and pid in self.prism_projects.get().split()
                action=design.CardAction('Ausgewählt' if already else 'Ersetzen' if replace is not None else 'Hinzufügen',add,True,not already)
                buttons[pid]=action
                models.append(design.CardRow(pid,str(meta['name']),(meta['provider']+' · '+str(meta.get('description') or ''),),[action],self.cached_picture(meta),'◆'))
            cards.set_rows(models,'Keine Treffer. Versuche einen anderen Suchbegriff.')
            footer=self.row(d);self.btn(footer,'CurseForge-Websuche…',lambda:self.safe(lambda:self.cf_find_mod(initial=query)),lock=False).pack(side='left',padx=8);self.btn(footer,'Fertig',d.destroy,True,lock=False).pack(side='right',pady=8,padx=12);d.grab_set()
        self.task('Modrinth und verfügbare Kataloge werden durchsucht…',work,done)
