"""Packsmith desktop UI, built with Tk/ttk."""
from __future__ import annotations
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, font
from pathlib import Path
import threading, queue, os, sys, json, subprocess, webbrowser
from .core import *
from .services import Catalog, Assistant
from . import __version__, updater
from .chats import Chats
from . import credentials
from .usage import Usage, number

class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title('Packsmith · Minecraft Studio · '+__version__); self.geometry('1190x790'); self.minsize(890,620)
        self.cfg=settings(); self.updating=False; self.chats=None; self.ws=None; self.assistant=None; self.busy=False; self.events=queue.Queue(); self.results=[]; self.files=[]; self.mods=[]; self.versions=[]; self.proc=None
        self.rootvar=tk.StringVar(value=self.cfg.get('root','')); self.version=tk.StringVar(value=self.cfg.get('version','')); self.loader=tk.StringVar(value=self.cfg.get('loader',''))
        self.theme=tk.StringVar(value=self.cfg.get('theme','Dunkel')); self.scale=tk.StringVar(value=str(self.cfg.get('font',11)))
        self.base=tk.StringVar(value=self.cfg.get('base','https://api.openai.com/v1')); self.model=tk.StringVar(value=self.cfg.get('model','')); self.key=tk.StringVar(); self.cfkey=tk.StringVar(); self.key_status=tk.StringVar(); self.secret_entries=[]; self.key_base=None; self.load_keys(initial=True); self.base.trace_add('write',lambda *_:self.load_keys())
        self.update_repo=tk.StringVar(value=updater.DEFAULT_REPO); self.share=tk.BooleanVar(value=False); self.status=tk.StringVar(value='Bereit'); self.pending_label=tk.StringVar(value='Keine Änderungen'); self.launch_cmd=tk.StringVar(value=self.cfg.get('launch_cmd',''))
        self.style=ttk.Style(self); self.style.theme_use('clam'); self.textwidgets=[]; self.trees=[]; self.buttons=[]; self.page_names={}; self.apply_theme(); self.build(); self.apply_theme()
        self.after(80,self.poll); self.protocol('WM_DELETE_WINDOW',self.close)
        self.bind('<Control-o>',lambda e:self.pick_root()); self.bind('<Control-r>',lambda e:self.refresh()); self.bind('<Control-Return>',lambda e:self.send() if self.nb.index('current')==0 else None); self.bind('<Control-Shift-p>',lambda e:self.nb.select(self.review_tab)); self.nb.enable_traversal()
        for i in range(9): self.bind(f'<Alt-Key-{i+1}>',lambda e,n=i:self.nb.select(n))
        if self.rootvar.get() and Path(self.rootvar.get()).is_dir(): self.open_root(self.rootvar.get(),initial=True)
        else: self.status.set('Wähle zuerst deinen Minecraft-Instanzordner.')
    def apply_theme(self):
        dark=self.theme.get()=='Dunkel'; self.bg='#14191f' if dark else '#eff2f5'; self.panel='#202830' if dark else '#ffffff'; self.fg='#edf1f5' if dark else '#17222b'; self.muted='#a7b6c4' if dark else '#4c5c6b'; self.accent='#377b68' if dark else '#276a58'; self.sel='#315a51' if dark else '#cfe9df'; self.line='#3b4751' if dark else '#c7d0d7'
        try: sz=max(10,min(20,int(self.scale.get())))
        except ValueError: sz=11
        family='Segoe UI' if sys.platform=='win32' else 'DejaVu Sans'; self.configure(bg=self.bg)
        for n in ('TkDefaultFont','TkTextFont','TkMenuFont','TkHeadingFont'): font.nametofont(n).configure(family=family,size=sz)
        s=self.style; s.configure('.',background=self.bg,foreground=self.fg,font=(family,sz)); s.configure('TFrame',background=self.bg); s.configure('TLabel',background=self.bg,foreground=self.fg); s.configure('Muted.TLabel',foreground=self.muted); s.configure('Title.TLabel',font=(family,sz+8,'bold')); s.configure('Section.TLabel',font=(family,sz+2,'bold')); s.configure('TButton',background=self.panel,foreground=self.fg,padding=(11,7),bordercolor=self.line,lightcolor=self.line,darkcolor=self.line,focuscolor=self.accent); s.map('TButton',background=[('active',self.sel),('disabled',self.bg)],foreground=[('disabled',self.muted)]); s.configure('Accent.TButton',background=self.accent,foreground='white'); s.map('Accent.TButton',background=[('active','#478f7a'),('disabled',self.bg)]); s.configure('TEntry',fieldbackground=self.panel,foreground=self.fg,insertcolor=self.fg,padding=6,bordercolor=self.line,lightcolor=self.line,darkcolor=self.line); s.configure('TCombobox',fieldbackground=self.panel,foreground=self.fg,arrowcolor=self.fg,padding=4); s.map('TCombobox',fieldbackground=[('readonly',self.panel)],foreground=[('readonly',self.fg)]); s.configure('TNotebook',background=self.bg,borderwidth=0,bordercolor=self.line,lightcolor=self.line,darkcolor=self.line); s.configure('TNotebook.Tab',padding=(12,8),background=self.panel,foreground=self.muted,bordercolor=self.line,lightcolor=self.line,darkcolor=self.line); s.map('TNotebook.Tab',background=[('selected',self.sel)],foreground=[('selected',self.fg)]); s.configure('Treeview',background=self.panel,fieldbackground=self.panel,foreground=self.fg,rowheight=sz+21); s.map('Treeview',background=[('selected',self.sel)],foreground=[('selected',self.fg)]); s.configure('Treeview.Heading',background=self.bg,foreground=self.fg,font=(family,sz,'bold')); s.configure('Vertical.TScrollbar',background=self.panel,troughcolor=self.bg,bordercolor=self.line,lightcolor=self.line,darkcolor=self.line,arrowcolor=self.muted); s.configure('Horizontal.TScrollbar',background=self.panel,troughcolor=self.bg,bordercolor=self.line,lightcolor=self.line,darkcolor=self.line,arrowcolor=self.muted); s.configure('TCheckbutton',background=self.bg,foreground=self.fg); s.map('TCheckbutton',background=[('active',self.bg)]); s.configure('TLabelframe',background=self.bg); s.configure('TLabelframe.Label',background=self.bg,foreground=self.fg)
        for w in self.textwidgets: w.configure(bg=self.panel,fg=self.fg,insertbackground=self.fg,selectbackground=self.sel,selectforeground=self.fg,highlightbackground=self.line,highlightcolor=self.accent,font=(family,sz),highlightthickness=1)
    def label(self,parent,text,style=None): return ttk.Label(parent,text=text,style=style or 'TLabel')
    def btn(self,parent,text,command,accent=False,lock=True):
        b=ttk.Button(parent,text=text,command=command,style='Accent.TButton' if accent else 'TButton');
        if lock: self.buttons.append(b)
        return b
    def row(self,parent):
        f=ttk.Frame(parent); f.pack(fill='x',pady=(0,8)); return f
    def section(self,parent,title,sub):
        self.label(parent,title,'Section.TLabel').pack(anchor='w'); self.label(parent,sub,'Muted.TLabel').pack(anchor='w',pady=(3,14))
    def text(self,parent,height=10,readonly=False,wrap='word'):
        f=ttk.Frame(parent); f.pack(fill='both',expand=True); w=tk.Text(f,height=height,wrap=wrap,undo=not readonly,relief='flat',padx=12,pady=10); y=ttk.Scrollbar(f,command=w.yview); w.configure(yscrollcommand=y.set); y.pack(side='right',fill='y'); 
        if wrap=='none':
            x=ttk.Scrollbar(f,orient='horizontal',command=w.xview); w.configure(xscrollcommand=x.set); x.pack(side='bottom',fill='x')
        w.pack(side='left',fill='both',expand=True); self.textwidgets.append(w)
        if readonly: w.configure(state='disabled')
        return w
    def settext(self,w,text,append=False,readonly=True):
        w.configure(state='normal');
        if not append: w.delete('1.0','end')
        w.insert('end',str(text)); w.see('end' if append else '1.0');
        if readonly:w.configure(state='disabled')
    def tree(self,parent,cols,widths):
        f=ttk.Frame(parent); f.pack(fill='both',expand=True); t=ttk.Treeview(f,columns=list(cols),show='headings',selectmode='browse'); y=ttk.Scrollbar(f,command=t.yview); x=ttk.Scrollbar(f,orient='horizontal',command=t.xview); t.configure(yscrollcommand=y.set,xscrollcommand=x.set); y.pack(side='right',fill='y'); x.pack(side='bottom',fill='x'); t.pack(fill='both',expand=True)
        for c,w in zip(cols,widths): t.heading(c,text=c); t.column(c,width=w,minwidth=70,stretch=True)
        self.trees.append(t); return t
    def filltree(self,t,rows):
        t.delete(*t.get_children());
        for i,r in enumerate(rows): t.insert('','end',iid=str(i),values=r)
    def sel(self,t):
        s=t.selection();
        if not s: raise ValueError('Bitte zuerst einen Eintrag auswählen.')
        return int(s[0])
    def build(self):
        outer=ttk.Frame(self,padding=18); outer.pack(fill='both',expand=True)
        h=self.row(outer); self.label(h,'Packsmith','Title.TLabel').pack(side='left'); self.label(h,'  /  Minecraft Studio','Muted.TLabel').pack(side='left',pady=(9,0)); self.btn(h,'Einstellungen',lambda:self.nb.select(self.settings_tab),lock=False).pack(side='right'); self.btn(h,'Updates',self.update_dialog).pack(side='right',padx=8)
        r=self.row(outer); self.label(r,'Instanz').pack(side='left',padx=(0,8)); self.rootcombo=ttk.Combobox(r,textvariable=self.rootvar,values=known_instances(self.cfg)); self.rootcombo.pack(side='left',fill='x',expand=True); self.rootcombo.bind('<<ComboboxSelected>>',lambda e:self.safe(lambda:self.open_root(self.rootvar.get()))); self.rootcombo.bind('<Return>',lambda e:self.safe(lambda:self.open_root(self.rootvar.get()))); self.btn(r,'Öffnen',lambda:self.safe(lambda:self.open_root(self.rootvar.get()))).pack(side='left',padx=6); self.btn(r,'Ordner…',self.pick_root).pack(side='left');
        r=self.row(outer); self.label(r,'Minecraft').pack(side='left'); ttk.Entry(r,textvariable=self.version,width=13).pack(side='left',padx=8); self.label(r,'Loader').pack(side='left'); ttk.Combobox(r,textvariable=self.loader,values=['forge','neoforge','fabric','quilt'],state='readonly',width=12).pack(side='left',padx=8); self.btn(r,'Übernehmen',lambda:self.safe(self.save)).pack(side='left'); ttk.Label(r,textvariable=self.pending_label,style='Muted.TLabel').pack(side='right')
        self.nb=ttk.Notebook(outer); self.nb.pack(fill='both',expand=True,pady=8)
        def page(name):
            f=ttk.Frame(self.nb,padding=14); self.nb.add(f,text=name); return f
        p=page('Assistent'); self.section(p,'Assistent','Beschreibe dein Ziel. Dateien werden erst nach deiner Freigabe geändert.')
        r=self.row(p); ttk.Checkbutton(r,text='Dateiinhalte für KI freigeben (API-Übertragung)',variable=self.share).pack(side='left'); self.btn(r,'Neuer Chat',self.new_chat).pack(side='right'); self.btn(r,'Chatverlauf…',self.chat_history).pack(side='right',padx=6)
        self.chat=self.text(p,readonly=True); self.settext(self.chat,'PACKSMITH\n\nBeispiele: „Analysiere meine Modliste auf Konflikte.“\n„Suche einen passenden Performance-Mod.“\n„Erstelle ein KubeJS-Rezept für …“\n\nOhne API-Key bleiben Modverwaltung, Katalog, Editor und Diagnose verfügbar.')
        r=ttk.Frame(p); r.pack(fill='x',pady=(10,0)); self.prompt=tk.Text(r,height=4,wrap='word',relief='flat',padx=10,pady=8); self.textwidgets.append(self.prompt); self.prompt.pack(side='left',fill='x',expand=True); self.btn(r,'Senden',self.send,True).pack(side='right',padx=(10,0),fill='y')
        p=page('Mods'); self.section(p,'Installierte Mods','Lokale Metadaten, Mod-IDs, Status und Loader. Keine JAR wird ausgeführt.'); r=self.row(p); self.filter=tk.StringVar(); ttk.Entry(r,textvariable=self.filter).pack(side='left',fill='x',expand=True); self.filter.trace_add('write',lambda *a:self.filter_mods()); self.btn(r,'Neu laden',self.refresh).pack(side='left',padx=6); self.btn(r,'Aktivieren / deaktivieren',self.toggle).pack(side='left'); self.btn(r,'Entfernen',self.remove_mod).pack(side='left',padx=6); self.btn(r,'JAR importieren…',self.import_jar).pack(side='left'); self.btn(r,'Export…',self.export_mods).pack(side='left',padx=6); self.modtree=self.tree(p,['Datei','Mod-ID','Version','Loader','Status'],[300,170,110,90,90]);
        p=page('Katalog'); self.section(p,'Mod-Katalog','Suche nach kompatiblen Mods, Resourcepacks und Shadern. Pflichtabhängigkeiten werden aufgelöst.'); r=self.row(p); self.query=tk.StringVar(); q=ttk.Entry(r,textvariable=self.query); q.pack(side='left',fill='x',expand=True); q.bind('<Return>',lambda e:self.search()); self.provider=tk.StringVar(value='Modrinth'); ttk.Combobox(r,textvariable=self.provider,values=['Modrinth','CurseForge'],width=13,state='readonly').pack(side='left',padx=6); self.kind=tk.StringVar(value='mod'); ttk.Combobox(r,textvariable=self.kind,values=['mod','resourcepack','shader'],width=13,state='readonly').pack(side='left'); self.btn(r,'Suchen',self.search,True).pack(side='left',padx=(6,0)); self.catalogtree=self.tree(p,['Projekt','Beschreibung'],[210,640]); self.catalogtree.bind('<<TreeviewSelect>>',self.catalog_selected); self.desc=self.label(p,'','Muted.TLabel'); self.desc.configure(wraplength=850); self.desc.pack(anchor='w',pady=8); r=self.row(p); self.btn(r,'Projektseite',self.project_page).pack(side='left'); self.btn(r,'Version wählen…',self.choose_version).pack(side='right'); self.btn(r,'Passende Version vormerken',self.install,True).pack(side='right',padx=6)
        p=page('Dateien'); self.section(p,'Configs, Rezepte & Quests','Texteditor für config, defaultconfigs, kubejs und scripts. FTB-Quests: vorhandenes Format beachten.'); r=self.row(p); self.btn(r,'Dateiliste laden',self.refresh_files).pack(side='left'); self.btn(r,'Öffnen',self.open_file).pack(side='left',padx=6); self.btn(r,'Neue Datei…',self.new_file).pack(side='left'); self.btn(r,'Änderung vormerken',self.stage_editor,True).pack(side='right'); self.filevar=tk.StringVar(); ttk.Combobox(p,textvariable=self.filevar,values=[],state='normal').pack(fill='x',pady=(0,8)); self.filecombo=p.winfo_children()[-1]; self.editor=self.text(p,wrap='none'); self.editorpath=None; self.editor_before=None
        p=page('Diagnose'); self.section(p,'Diagnose & Logs','Lokale Prüfung auf doppelte Mod-IDs, Loader und bekannte Crashmuster.'); r=self.row(p); self.btn(r,'Instanz prüfen',self.check).pack(side='left'); self.btn(r,'Letzten Log prüfen',self.latest_log).pack(side='left',padx=6); self.btn(r,'Logdatei öffnen…',self.select_log).pack(side='left'); self.btn(r,'Ergebnis kopieren',lambda:self.copy(self.report.get('1.0','end-1c')),lock=False).pack(side='right'); self.report=self.text(p,readonly=True)
        self.review_tab=p=page('Änderungen'); self.section(p,'Änderungen überprüfen','Schließe Minecraft vor dem Anwenden. Jeder Schreibvorgang wird gesichert.'); r=self.row(p); self.btn(r,'Vorschau aktualisieren',self.review).pack(side='left'); self.btn(r,'Alles verwerfen',self.discard).pack(side='left',padx=6); self.btn(r,'Anwenden & sichern',self.apply_changes,True).pack(side='right'); self.preview=self.text(p,readonly=True,wrap='none')
        p=page('Backups'); self.section(p,'Änderungsverlauf','Transaktions-Backups; kein vollständiges Welt- oder Instanzbackup.'); r=self.row(p); self.btn(r,'Neu laden',self.history).pack(side='left'); self.btn(r,'Backup-Ordner öffnen',self.backup_folder).pack(side='left',padx=6); self.btn(r,'Auswahl zurücksetzen',self.restore,True).pack(side='right'); self.backuptree=self.tree(p,['Zeit / ID','Status'],[470,180])
        p=page('Start & Test'); self.section(p,'Minecraft starten','Konfiguriere einen lokalen Launcher-Befehl. Die KI kann keine Befehle ausführen.'); self.label(p,'Launcher-Befehl als JSON-Array (Programm und Argumente)').pack(anchor='w'); ttk.Entry(p,textvariable=self.launch_cmd).pack(fill='x',pady=8); self.label(p,r'Beispiel: ["C:/Program Files/PrismLauncher/prismlauncher.exe", "--launch", "MeinPack"]','Muted.TLabel').pack(anchor='w'); r=self.row(p); self.btn(r,'Programm auswählen…',self.choose_program).pack(side='left'); self.btn(r,'Befehl speichern',lambda:self.safe(self.save)).pack(side='left',padx=6); self.btn(r,'Teststart',self.launch,True).pack(side='left'); self.btn(r,'Log auswerten',self.latest_log).pack(side='left',padx=6); self.launchout=self.text(p,readonly=True); self.settext(self.launchout,'Der Launcher wird ohne Shell und nur auf deinen Klick gestartet.\nNach einem Startversuch kannst du den aktuellen Minecraft-Log auswerten. Ein erfolgreicher Launcher-Prozess bedeutet nicht automatisch, dass Minecraft erfolgreich geladen wurde.')
        self.settings_tab=p=page('Setup'); self.section(p,'Einstellungen','KI-Zugang · Schlüssel bleiben auf deinem Gerät.'); form=ttk.Frame(p); form.pack(fill='x'); form.columnconfigure(1,weight=1)
        for i,(name,var,secret) in enumerate([('API-Basis-URL',self.base,False),('API-Modell-ID',self.model,False),('KI API-Key',self.key,True),('CurseForge API-Key',self.cfkey,True)]):
            self.label(form,name).grid(row=i,column=0,sticky='w',pady=4,padx=(0,12)); entry=ttk.Entry(form,textvariable=var,show='•' if secret else ''); entry.grid(row=i,column=1,sticky='ew',pady=4)
            if secret:
                self.secret_entries.append(entry); kind='ai' if i==2 else 'curseforge'
                self.btn(form,'Sicher speichern',lambda k=kind:self.safe(lambda:self.store_key(k))).grid(row=i,column=2,padx=4)
                self.btn(form,'Entfernen',lambda k=kind:self.safe(lambda:self.remove_key(k))).grid(row=i,column=3,padx=4)
        r=self.row(p); self.show_keys=tk.BooleanVar(value=False); ttk.Checkbutton(r,text='Schlüssel anzeigen',variable=self.show_keys,command=lambda:[e.configure(show='' if self.show_keys.get() else '•') for e in self.secret_entries]).pack(side='left'); ttk.Label(r,textvariable=self.key_status,style='Muted.TLabel').pack(side='left',padx=8)
        r=self.row(p); self.btn(r,'Verbindung testen',self.test_connection).pack(side='left'); self.btn(r,'API-Modelle laden…',self.models).pack(side='left',padx=6); self.btn(r,'API-Schlüssel erstellen',lambda:webbrowser.open('https://platform.openai.com/api-keys'),lock=False).pack(side='left'); self.btn(r,'Speichern',lambda:self.safe(self.save),True).pack(side='right')
        r=self.row(p); self.btn(r,'Verbrauch & Monatsbudget…',self.budget_dialog).pack(side='left'); self.label(r,'API-Kosten separat · lokale Schätzung, kein Anbieterlimit','Muted.TLabel').pack(side='left',padx=8)
        r=self.row(p); self.label(r,'Darstellung').pack(side='left'); ttk.Combobox(r,textvariable=self.theme,values=['Dunkel','Hell'],state='readonly',width=12).pack(side='left',padx=8); self.label(r,'Schriftgröße').pack(side='left'); ttk.Combobox(r,textvariable=self.scale,values=['10','11','12','14','16','18','20'],state='readonly',width=5).pack(side='left',padx=8); self.btn(r,'Darstellung anwenden',self.change_theme).pack(side='left')
        self.label(p,'Strg+O Ordner · Strg+R Aktualisieren · Strg+Enter Senden · Alt+1–9 Tabs','Muted.TLabel').pack(anchor='w',pady=6)
        self.label(p,'Datenschutz: Modnamen und Metadaten können an den API-Anbieter übertragen werden.\nDateiinhalte nur bei Freigabe. Keine privaten Informationen oder Passwörter in Chats.','Muted.TLabel').pack(anchor='w')
        r=ttk.Frame(outer); r.pack(side='bottom',fill='x',before=self.nb); self.progress=ttk.Progressbar(r,mode='indeterminate',length=100); self.progress.pack(side='right'); ttk.Label(r,textvariable=self.status,style='Muted.TLabel').pack(side='left'); self.nb.bind('<<NotebookTabChanged>>',lambda e:self.review() if self.nb.select()==str(self.review_tab) and not self.busy else None)
    def load_keys(self,initial=False):
        self.key.set(''); self.key_base=None
        try:
            base=credentials.api_base(self.base.get()); self.key_base=base
            self.key.set(credentials.read(base) or (os.environ.get('OPENAI_API_KEY','') if initial and base=='https://api.openai.com/v1' else ''))
            if initial:self.cfkey.set(credentials.read(base,'curseforge') or os.environ.get('CURSEFORGE_API_KEY',''))
            self.key_status.set('Windows-Tresor verfügbar' if credentials.available() else 'Nur Sitzungsspeicher (kein Windows)')
        except Exception:
            self.key_status.set('Schlüssel nicht geladen · API-Adresse oder Windows-Speicher prüfen')
        if not initial:self.assistant=None
    def store_key(self,kind):
        base=credentials.api_base(self.base.get()) if kind=='ai' else 'https://api.curseforge.com/v1'; var=self.key if kind=='ai' else self.cfkey
        credentials.write(base,var.get().strip(),kind); self.key_status.set('Schlüssel sicher in Windows gespeichert'); self.save()
    def remove_key(self,kind):
        base=credentials.api_base(self.base.get()) if kind=='ai' else 'https://api.curseforge.com/v1'; var=self.key if kind=='ai' else self.cfkey
        if not messagebox.askyesno('Schlüssel entfernen','Schlüssel aus Packsmith und Windows-Tresor entfernen? Der Schlüssel beim Anbieter bleibt gültig.',parent=self):return
        if credentials.available():credentials.delete(base,kind)
        var.set(''); self.assistant=None; self.key_status.set('Schlüssel entfernt (Umgebungsvariablen ggf. separat löschen)')
    def clean(self,value):return credentials.scrub(str(value),self.key.get().strip(),self.cfkey.get().strip())
    def current_usage(self):
        base=credentials.api_base(self.base.get()); model=self.model.get().strip(); settings=self.cfg.get('budget',{}); rates=settings.get('rates',{}).get(base+'|'+model,{})
        return Usage(base,model,settings.get('limit',0),rates.get('input'),rates.get('output'),rate_table=settings.get('rates',{}))
    def budget_dialog(self):
        def f():
            u=self.current_usage(); d=tk.Toplevel(self); d.title('Verbrauch & Monatsbudget'); d.transient(self); d.grab_set(); frame=ttk.Frame(d,padding=18); frame.pack(fill='both',expand=True)
            self.label(frame,u.summary(),'Section.TLabel').pack(anchor='w'); self.label(frame,'Preise pro 1 Mio. Tokens in USD für das aktuell gewählte Modell.\n0 beim Monatsbudget deaktiviert die lokale Sperre.\nUnbekannte Kosten werden nicht als kostenlos behandelt.\nEine laufende Anfrage kann das Budget überschreiten.','Muted.TLabel').pack(anchor='w',pady=8)
            vals=[tk.StringVar(value=str(u.limit)),tk.StringVar(value=str(u.rates[0]) if u.rates else ''),tk.StringVar(value=str(u.rates[1]) if u.rates else '')]
            for label,v in zip(('Monatsbudget (USD)','Input-Preis (USD)','Output-Preis (USD)'),vals):
                row=self.row(frame); self.label(row,label).pack(side='left'); ttk.Entry(row,textvariable=v,width=12).pack(side='right')
            def save_budget():
                limit=number(vals[0].get()); i=vals[1].get().strip(); o=vals[2].get().strip()
                if bool(i)!=bool(o) or (limit and not i):raise ValueError('Für das Kostenlimit beide Modellpreise eintragen.')
                if i and not u.model:raise ValueError('Zuerst ein Modell auswählen.')
                budget=self.cfg.setdefault('budget',{}); budget['limit']=limit; rates=budget.setdefault('rates',{}); name=u.base+'|'+u.model
                if i:rates[name]={'input':number(i),'output':number(o)}
                else:rates.pop(name,None)
                self.save(); d.destroy()
            self.btn(frame,'Speichern',lambda:self.safe(save_budget),True,lock=False).pack(side='right'); d.bind('<Escape>',lambda e:d.destroy())
        self.safe(f)
    def test_connection(self):
        from .services import api
        def f():
            base=credentials.api_base(self.base.get()); key=self.key.get().strip()
            self.task('Verbindung prüfen…',lambda:api(base+'/models',headers={'Authorization':'Bearer '+key} if key else {}),lambda r:messagebox.showinfo('Verbindung','API erreichbar. Modellliste erhalten. Tool-Kompatibilität wird erst beim Chat geprüft.',parent=self))
        self.safe(f)
    def safe(self,fn):
        try:return fn()
        except Exception as e: messagebox.showerror('Packsmith',self.clean(e),parent=self); self.status.set('Vorgang fehlgeschlagen.')
    def require(self):
        if self.busy: raise ValueError('Ein Vorgang läuft bereits.')
        if not self.ws: raise ValueError('Zuerst Instanz öffnen.')
        return self.ws
    def catalog(self): return Catalog(self.version.get().strip(),self.loader.get(),self.cfkey.get().strip())
    def save(self):
        for value in (self.base.get(),self.model.get(),self.launch_cmd.get(),self.rootvar.get()):
            if self.clean(value)!=value:raise ValueError('Ein Einstellungsfeld enthält einen möglichen API-Schlüssel. Nur das Schlüsselfeld verwenden.')
        self.cfg.update(root=str(self.ws.root) if self.ws else self.rootvar.get(),version=self.version.get(),loader=self.loader.get(),theme=self.theme.get(),font=self.scale.get(),base=credentials.api_base(self.base.get()),model=self.model.get(),launch_cmd=self.launch_cmd.get(),update_repo=self.update_repo.get()); 
        if self.ws: remember_instance(self.cfg,self.ws.root,self.version.get(),self.loader.get())
        save_settings(self.cfg); self.status.set('Einstellungen gespeichert.')
    def change_theme(self): self.apply_theme(); self.save()
    def pick_root(self):
        if self.busy:return
        p=filedialog.askdirectory(title='Minecraft-Instanzordner auswählen');
        if p:self.safe(lambda:self.open_root(p))
    def open_root(self,p,initial=False):
        if self.busy:raise ValueError('Vorgang läuft.')
        if not p:raise ValueError('Ordner fehlt.')
        if self.ws and self.ws.pending and not messagebox.askyesno('Instanz wechseln','Vorgemerkte Änderungen verwerfen?'): return
        p=Path(p).expanduser();
        if (p/'.minecraft').is_dir() and not (p/'mods').is_dir():p=p/'.minecraft'
        if (p/'minecraft').is_dir() and not (p/'mods').is_dir():p=p/'minecraft'
        if not p.is_dir():raise ValueError('Instanzordner nicht gefunden.')
        if not any((p/n).exists() for n in ('mods','config','options.txt','logs','versions')) and not messagebox.askyesno('Ordner prüfen','Keine typische Minecraft-Struktur gefunden. Trotzdem öffnen?'):return
        self.ws=Workspace(p); self.rootvar.set(str(self.ws.root)); v,l=detect(p)
        if not initial:
            profiles=self.cfg.get('instances',{}); profile=profiles.get(str(self.ws.root),{}) if isinstance(profiles,dict) else {}
            self.version.set(profile.get('version') or v); saved_loader=profile.get('loader') or l; self.loader.set(saved_loader if saved_loader in ('forge','neoforge','fabric','quilt') else '')
        else:
            if not self.version.get():self.version.set(v)
            if not self.loader.get() and l in ('forge','neoforge','fabric','quilt'):self.loader.set(l)
        self.assistant=None; self.chats=None; self.editorpath=None; self.filevar.set(''); self.settext(self.editor,'',readonly=False); self.results=[]; self.filltree(self.catalogtree,[]); self.prompt.delete('1.0','end'); self.settext(self.chat,'Chatverlauf wird geladen …'); self.load_chats(); self.save(); self.rootcombo.configure(values=known_instances(self.cfg)); self.history(); self.review(); self.refresh()
    def task(self,title,work,done):
        if self.busy:return
        self.busy=True; self.status.set(title); self.progress.start(12)
        for b in self.buttons:b.state(['disabled'])
        def run():
            try:self.events.put(('done',done,work()))
            except Exception as e:self.events.put(('error',None,str(e)))
        threading.Thread(target=run,daemon=True).start()
    def poll(self):
        try:
            while True:
                typ,callback,val=self.events.get_nowait()
                if typ=='progress': self.status.set(val); continue
                self.busy=False; self.progress.stop();
                for b in self.buttons:b.state(['!disabled'])
                if typ=='error':self.status.set('Fehler'); messagebox.showerror('Packsmith',self.clean(val),parent=self)
                else:self.status.set('Bereit'); self.safe(lambda:callback(val))
                if self.updating:return
                self.review()
        except queue.Empty:pass
        self.after(80,self.poll)
    def refresh(self):
        def f():
            w=self.require(); self.task('Modliste wird gelesen…',lambda:inventory(w.root),self.got_mods)
        self.safe(f)
    def got_mods(self,mods): self.mods=mods; self.filter_mods(); self.refresh_files(); self.history()
    def filter_mods(self):
        s=self.filter.get().lower(); self.visiblemods=[m for m in self.mods if s in (m['file']+' '+' '.join(m['ids'])).lower()]; self.filltree(self.modtree,[(m['file'],', '.join(m['ids']),m['version'],m['loader'],'Aktiv' if m['enabled'] else 'Deaktiviert') for m in self.visiblemods])
    def toggle(self):self.safe(lambda:(self.require().toggle(self.visiblemods[self.sel(self.modtree)]['file']),self.review(),self.nb.select(self.review_tab)))
    def remove_mod(self):self.safe(lambda:(self.require().stage_asset('mods/'+self.visiblemods[self.sel(self.modtree)]['file'],None,'Manuell entfernen'),self.review(),self.nb.select(self.review_tab)))
    def import_jar(self):
        def f():
            w=self.require(); name=filedialog.askopenfilename(title='Lokale Mod-JAR wählen',filetypes=[('Minecraft-Mod','*.jar')]);
            if not name:return
            p=Path(name); dest='mods/'+p.name
            if w.path(dest,write=True).exists() or dest in w.pending:raise ValueError('Dateiname ist bereits vorhanden.')
            if p.stat().st_size>160*1024*1024:raise ValueError('Datei zu groß.')
            if not messagebox.askyesno('Import','Nur Mods aus vertrauenswürdigen Quellen importieren. Kompatibilität und Herkunft selbst prüfen. Datei vormerken?'):return
            w.stage_asset(dest,p.read_bytes(),'Manueller JAR-Import (Herkunft nicht verifiziert)'); self.review(); self.nb.select(self.review_tab)
        self.safe(f)
    def export_mods(self):
        def f():
            self.require(); path=filedialog.asksaveasfilename(defaultextension='.json',filetypes=[('JSON','*.json'),('Text','*.txt')],initialfile='modliste.json')
            if not path:return
            p=Path(path); data=json.dumps(self.mods,ensure_ascii=False,indent=2) if p.suffix.lower()=='.json' else '\n'.join(m['file'] for m in self.mods); atomic_write(p,data.encode()); self.status.set('Modliste exportiert.')
        self.safe(f)
    def search(self):
        def f():
            self.require(); c=self.catalog(); q=self.query.get(); p=self.provider.get(); k=self.kind.get(); self.task('Katalog wird durchsucht…',lambda:c.search(q,p,k),self.got_results)
        self.safe(f)
    def got_results(self,results):self.results=results; self.filltree(self.catalogtree,[(x['name'],x['description']) for x in results]); self.desc.configure(text=f'{len(results)} Ergebnisse')
    def catalog_selected(self,e=None):
        if self.catalogtree.selection():self.desc.configure(text=self.results[self.sel(self.catalogtree)]['description'])
    def project_page(self):self.safe(lambda:webbrowser.open(self.results[self.sel(self.catalogtree)]['url']))
    def install(self,vid=None):
        def f():
            w=self.require(); c=self.catalog(); x=self.results[self.sel(self.catalogtree)]; self.task('Dateien und Abhängigkeiten werden geprüft und geladen…',lambda:c.stage(w,c.plan(x['id'],x['provider'],x['kind'],vid)),lambda n:(self.status.set(f'{n} Dateien vorgemerkt'),self.nb.select(self.review_tab)))
        self.safe(f)
    def choose_version(self):
        def f():
            self.require(); c=self.catalog(); x=self.results[self.sel(self.catalogtree)]; self.task('Versionen werden geladen…',lambda:c.versions(x['id'],x['provider'],x['kind']),lambda v:self.choose_dialog('Version wählen',[(str(z['id']),z.get('version_number',z.get('displayName',''))+'  '+str(z.get('date_published',z.get('fileDate','')))[:10]) for z in v],self.install))
        self.safe(f)
    def choose_dialog(self,title,items,callback):
        if not items:messagebox.showinfo(title,'Keine Einträge.'); return
        d=tk.Toplevel(self); d.title(title); d.geometry('640x430'); d.transient(self); d.grab_set(); f=ttk.Frame(d,padding=14); f.pack(fill='both',expand=True); t=self.tree(f,['Eintrag'],[540]); self.filltree(t,[(name,) for _,name in items]); t.selection_set('0')
        def choose():
            if t.selection(): val=items[int(t.selection()[0])][0]; d.destroy(); self.safe(lambda:callback(val))
        ttk.Button(f,text='Auswählen',command=choose).pack(anchor='e',pady=8); t.bind('<Double-1>',lambda e:choose()); d.bind('<Return>',lambda e:choose()); d.bind('<Escape>',lambda e:d.destroy()); t.focus_set()
    def refresh_files(self):
        if self.ws and not self.busy:
            self.files=self.ws.list_text(); self.filecombo.configure(values=self.files)
    def open_file(self):
        def f():
            w=self.require(); path=self.filevar.get(); p=w.path(path); size=p.stat().st_size
            if size>MAX_TEXT:raise ValueError('Datei zu groß für vollständige Bearbeitung.')
            self.editor_before=filehash(p); self.editorpath=path; self.settext(self.editor,p.read_text(encoding='utf-8-sig'),readonly=False)
        self.safe(f)
    def new_file(self):
        from tkinter.simpledialog import askstring
        def f():
            w=self.require(); path=askstring('Neue Datei','Relativer Pfad, z. B. kubejs/server_scripts/recipes.js',parent=self)
            if not path:return
            p=w.path(path,write=True,text=True)
            if p.exists():raise ValueError('Datei existiert bereits. Öffne sie stattdessen.')
            self.editorpath=path; self.editor_before=None; self.filevar.set(path); self.settext(self.editor,'',readonly=False)
        self.safe(f)
    def stage_editor(self):
        def f():
            w=self.require(); path=self.editorpath
            if not path:raise ValueError('Datei zuerst öffnen oder neu erstellen.')
            if filehash(w.path(path,write=True,text=True))!=self.editor_before:raise ValueError('Datei hat sich extern geändert. Erneut öffnen.')
            w.stage_text(path,self.editor.get('1.0','end-1c'),'Manuelle Textbearbeitung'); self.review(); self.nb.select(self.review_tab)
        self.safe(f)
    def check(self):
        def f():
            w=self.require(); l=self.loader.get(); self.task('Instanz wird geprüft…',lambda:diagnose(w.root,l),lambda r:self.settext(self.report,'\n\n'.join(r) or 'Keine offensichtlichen Metadaten-Konflikte erkannt. Kein Beweis für vollständige Kompatibilität.'))
        self.safe(f)
    def latest_log(self):
        def f():
            w=self.require(); candidates=[p for p in (w.root/'logs'/'latest.log',*(w.root/'crash-reports').glob('*.txt')) if p.is_file()];
            if not candidates:raise ValueError('Kein latest.log oder Crashreport gefunden.')
            p=max(candidates,key=lambda x:x.stat().st_mtime); self.analyze_path(p)
        self.safe(f)
    def select_log(self):
        def f():
            w=self.require(); p=filedialog.askopenfilename(initialdir=w.root/'logs',filetypes=[('Logs','*.log *.txt'),('Alle','*.*')]);
            if p:self.analyze_path(Path(p))
        self.safe(f)
    def analyze_path(self,p):
        def work():
            with p.open('rb') as f:f.seek(max(0,p.stat().st_size-2*1024*1024)); t=f.read(2*1024*1024).decode(errors='replace')
            return f'Datei: {p.name}\n\n'+log_report(t)+'\n\nHinweis: Musteranalyse, keine sichere Ursachenbestimmung.'
        self.nb.select(4); self.task('Log wird analysiert…',work,lambda r:self.settext(self.report,r))
    def review(self):
        if self.busy:return
        n=len(self.ws.pending) if self.ws else 0; self.pending_label.set(f'{n} Dateiänderungen vorgemerkt' if n else 'Keine Änderungen'); self.safe(lambda:self.settext(self.preview,self.ws.preview() if self.ws else 'Keine Instanz.'))
    def discard(self):
        def f():
            w=self.require();
            if messagebox.askyesno('Änderungen verwerfen','Alle vorgemerkten Änderungen verwerfen?'):w.pending.clear(); self.review()
        self.safe(f)
    def drop_change(self):
        def f():
            w=self.require(); self.choose_dialog('Änderung verwerfen',[(p,p) for p in w.pending],lambda p:(w.pending.pop(p),self.review()))
        self.safe(f)
    def apply_changes(self):
        def f():
            w=self.require();
            if not w.pending:raise ValueError('Keine vorgemerkten Änderungen.')
            if self.proc and self.proc.poll() is None:raise ValueError('Der gestartete Launcher-Prozess läuft noch. Vor Änderungen schließen.')
            if messagebox.askyesno('Dateien ändern',f'{len(w.pending)} Dateien ändern? Minecraft und Launcher müssen geschlossen sein.\n\nMods und Skripte können ausführbaren Code enthalten. Prüfe die Quellen und Vorschau.'):self.task('Backup und Änderungen…',w.apply,lambda n:(self.status.set('Gesichert: '+n),self.history(),self.refresh()))
        self.safe(f)
    def history(self):
        if self.ws and not self.busy:self.hist=self.ws.history(); self.filltree(self.backuptree,self.hist)
    def backup_folder(self):
        def f():
            p=self.require().backups;p.mkdir(parents=True,exist_ok=True); os.startfile(p) if sys.platform=='win32' else subprocess.Popen(['open' if sys.platform=='darwin' else 'xdg-open',str(p)])
        self.safe(f)
    def restore(self):
        def f():
            w=self.require(); n=self.hist[self.sel(self.backuptree)][0];
            if messagebox.askyesno('Backup wiederherstellen','Minecraft und Launcher schließen. Ausgewählten Zustand zurücksetzen?'):self.task('Backup wird wiederhergestellt…',lambda:w.restore(n),lambda v:(self.history(),self.refresh()))
        self.safe(f)
    def copy(self,t):self.clipboard_clear(); self.clipboard_append(t); self.status.set('Kopiert.')
    def new_chat(self):
        self.safe(self._new_chat)
    def _new_chat(self):
        self.require();
        if not self.chats:raise ValueError('Chatverlauf nicht verfügbar.')
        self.chats.new(); self.assistant=None; self.render_chat()
    def load_chats(self):
        try: self.chats=Chats(self.ws.root); self.render_chat()
        except Exception as e:
            self.chats=None; self.settext(self.chat,'Chatverlauf konnte nicht geladen werden. Die Originaldaten bleiben erhalten.'); messagebox.showerror('Chatverlauf',str(e),parent=self)
    def render_chat(self):
        messages=self.chats.messages() if self.chats else []
        self.settext(self.chat,'\n\n'.join(('DU' if m['role']=='user' else 'PACKSMITH')+'\n'+m['content'] for m in messages) or 'Neuer Chat. Beschreibe dein Ziel.\nDer Chatverlauf wird lokal gespeichert.')
    def chat_history(self):
        def f():
            self.require();
            if not self.chats:raise ValueError('Chatverlauf nicht verfügbar.')
            self.choose_dialog('Gespeicherte Chats',self.chats.choices(),self.select_chat)
        self.safe(f)
    def select_chat(self,id):
        self.require(); self.chats.select(id); self.assistant=None; self.render_chat()
    def got_answer(self,answer):
        self.chats.append('assistant',self.clean(answer)); self.render_chat()
    def send(self):
        def f():
            w=self.require(); p=self.prompt.get('1.0','end-1c').strip()
            if not p:return
            base=credentials.api_base(self.base.get()); key=self.key.get().strip(); model=self.model.get().strip(); c=None
            if self.clean(p)!=p:raise ValueError('Nachricht enthält einen aktiven API-Schlüssel. Entferne ihn zuerst.')
            try:c=self.catalog()
            except ValueError:pass
            if not model:raise ValueError('Unter Setup eine API-Modell-ID auswählen.')
            if not self.chats:raise ValueError('Chatverlauf nicht verfügbar.')
            if not key and not base.startswith(('http://localhost:','http://127.0.0.1:','https://localhost:')):raise ValueError('Zuerst unter Setup einen API-Key eingeben.')
            if not self.assistant or (self.assistant.base,self.assistant.key,self.assistant.model)!=(base.rstrip('/'),key,model):self.assistant=Assistant(w,c,base,key,model,self.share.get())
            u=self.current_usage(); u.before()
            if u.limit and u.row['usd']>=.8*u.limit and not messagebox.askyesno('Kostenwarnung',u.summary()+'\nMindestens 80 % des Monatsbudgets erreicht. Trotzdem senden?',parent=self):return
            self.assistant.catalog=c; self.assistant.allow_files=self.share.get(); a=self.assistant; a.usage=u; a.history=self.chats.context(); self.chats.append('user',p); self.prompt.delete('1.0','end'); self.render_chat(); self.task('KI antwortet…',lambda:a.ask(p,lambda s:self.events.put(('progress',None,s))),self.got_answer)
        self.safe(f)
    def models(self):
        from .services import api
        def f():
            base=credentials.api_base(self.base.get()); key=self.key.get().strip(); self.task('API-Modelle werden geladen…',lambda:api(base+'/models',headers={'Authorization':'Bearer '+key} if key else {}),lambda r:self.choose_dialog('API-Modell auswählen',[(x['id'],x['id']) for x in sorted(r['data'],key=lambda x:x['id'])],lambda x:(self.model.set(x),self.save())))
        self.safe(f)
    def choose_program(self):
        p=filedialog.askopenfilename(title='Launcher-Programm wählen');
        if p:
            args=[p]
            if self.ws and 'prismlauncher' in Path(p).stem.lower():
                inst=self.ws.root.parent if self.ws.root.name in ('.minecraft','minecraft') else self.ws.root
                if (inst/'mmc-pack.json').exists() or (inst/'instance.cfg').exists():args.extend(['--launch',inst.name])
            self.launch_cmd.set(json.dumps(args,ensure_ascii=False))
    def launch(self):
        def f():
            w=self.require(); args=json.loads(self.launch_cmd.get());
            if not isinstance(args,list) or not args or not all(isinstance(s,str) for s in args):raise ValueError('Befehl muss ein JSON-Array aus Strings sein.')
            if w.pending:raise ValueError('Zuerst geplante Änderungen anwenden oder verwerfen.')
            if self.proc and self.proc.poll() is None:raise ValueError('Launcher läuft bereits.')
            if not messagebox.askyesno('Teststart','Diesen von dir eingegebenen Befehl ausführen?\n\n'+str(args)):return
            self.proc=subprocess.Popen(args,cwd=w.root,shell=False,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); self.settext(self.launchout,'Launcher gestartet. PID '+str(self.proc.pid)+'\nNach dem Minecraft-Start oder Crash: „Log auswerten“.'); self.after(1000,self.watch_launch)
        self.safe(f)
    def watch_launch(self):
        if self.proc is None:return
        code=self.proc.poll()
        if code is None:self.after(1000,self.watch_launch)
        else:self.settext(self.launchout,f'\nLauncher-Prozess beendet: Exit-Code {code}. Minecraft kann separat weiterlaufen.',append=True)
    def update_dialog(self):
        if self.busy:return
        d=tk.Toplevel(self); d.title('Packsmith · Updates'); d.transient(self); d.grab_set(); d.resizable(True,False)
        f=ttk.Frame(d,padding=18); f.pack(fill='both',expand=True)
        self.label(f,'Installierte Version: '+__version__,'Section.TLabel').pack(anchor='w',pady=(0,8))
        self.label(f,'Update-Quelle (bereits eingerichtet)').pack(anchor='w')
        repo=ttk.Entry(f,textvariable=self.update_repo,width=55); repo.pack(fill='x',pady=6); repo.configure(state='readonly')
        self.label(f,'Nur eigene, vertrauenswürdige öffentliche Releases verwenden.\nUpdates ersetzen Programmcode, nicht deine Instanz oder Chatdaten.','Muted.TLabel').pack(anchor='w',pady=(0,10))
        def check():
            try:
                value=updater.repo_name(self.update_repo.get()); self.update_repo.set(value); save_settings({**self.cfg,'update_repo':value}); self.cfg['update_repo']=value
            except Exception as e:messagebox.showerror('Updates',str(e),parent=d); return
            d.destroy(); self.check_update(value)
        def local():
            d.destroy(); self.local_update()
        r=self.row(f); ttk.Button(r,text='ZIP manuell installieren…',command=local).pack(side='left'); ttk.Button(r,text='Nach Updates suchen',command=check,style='Accent.TButton').pack(side='right',padx=(8,0))
        d.bind('<Escape>',lambda e:d.destroy()); d.bind('<Return>',lambda e:check())
    def check_update(self,repo):
        self.task('Suche nach Updates…',lambda:updater.latest(repo,__version__),self.update_found)
    def update_found(self,release):
        if not release:
            messagebox.showinfo('Packsmith','Du verwendest die neueste stabile Version.',parent=self); return
        if not messagebox.askyesno('Update verfügbar','Version '+release['version']+' aus '+release['repo']+'\n\n'+(release['notes'][:1800] or 'Keine Release-Notizen.')+'\n\nUpdate herunterladen und prüfen?',parent=self):return
        self.task('Update herunterladen und prüfen…',lambda:(release['version'],updater.download(release)),lambda result:self.prepare_update(*result))
    def local_update(self):
        p=filedialog.askopenfilename(parent=self,title='Packsmith-Update auswählen',filetypes=[('Packsmith ZIP','*.zip')]);
        if not p:return
        if not messagebox.askyesno('Lokales Update','Nur ZIP-Dateien aus einer vertrauenswürdigen Quelle installieren. Fortfahren?',parent=self):return
        def load():
            if Path(p).stat().st_size>updater.MAX_BYTES:raise ValueError('Update zu groß.')
            data=Path(p).read_bytes(); v,_=updater.unpack(data,__version__); return v,data
        self.task('Update-Datei wird geprüft…',load,lambda result:self.prepare_update(*result))
    def prepare_update(self,v,data):
        updater.unpack(data,__version__,v)
        if self.ws and self.ws.pending:raise ValueError('Bitte zuerst vorgemerkte Modpack-Änderungen anwenden oder verwerfen.')
        if self.prompt.get('1.0','end-1c').strip():raise ValueError('Bitte zuerst die ungesendete Chatnachricht senden oder entfernen.')
        if self.ws and self.editorpath:
            p=self.ws.path(self.editorpath); text=self.editor.get('1.0','end-1c')
            if text!=(p.read_text(encoding='utf-8-sig') if p.exists() else ''):raise ValueError('Bitte zuerst ungesicherte Editoränderungen speichern oder Datei neu öffnen.')
        if not messagebox.askyesno('Update installieren',f'Version {v} installieren? Bitte alle anderen Packsmith-Fenster schließen. Dieses Fenster wird geschlossen und automatisch neu gestartet.\n\nDeine gespeicherten Chats, Einstellungen und Modpacks bleiben erhalten. Sicher gespeicherte API-Schlüssel bleiben erhalten.',parent=self):return
        self.save()
        if self.chats:self.chats.save()
        updater.handoff(Path(__file__).resolve().parents[1],data,__version__,v); self.updating=True; self.destroy()
    def close(self):
        if self.busy:messagebox.showinfo('Packsmith','Ein Vorgang läuft noch.'); return
        if self.ws and self.ws.pending and not messagebox.askyesno('Beenden','Vorgemerkte Änderungen verwerfen?'):return
        if self.safe(lambda:(self.save(),True)):
            self.destroy()

if __name__=='__main__':App().mainloop()
