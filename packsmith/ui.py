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
from .chatgpt import Session, USAGE, Cancelled, CancelToken
from . import desktop, knowledge, artwork, chat_format, design, attachments
import copy, time
from collections import OrderedDict
import urllib.parse

from .prism_ui import PrismStudio

class App(PrismStudio,tk.Tk):
    def __init__(self):
        super().__init__(); self.title('Packsmith · Minecraft Studio · '+__version__); self.geometry('1190x790'); self.minsize(890,620)
        self.cfg=settings(); self.updating=False; self.chats=None; self.ws=None; self.assistant=None; self.busy=False; self.events=queue.Queue(); self.results=[]; self.files=[]; self.mods=[]; self.versions=[]; self.proc=None
        self.rootvar=tk.StringVar(value=self.cfg.get('root','')); self.version=tk.StringVar(value=self.cfg.get('version','')); self.loader=tk.StringVar(value=self.cfg.get('loader',''))
        self.theme=tk.StringVar(value=design.normalize(self.cfg.get('theme'))); self.scale=tk.StringVar(value=str(self.cfg.get('font',13) if self.cfg.get('font_v16') else max(13,int(self.cfg.get('font',13))))); self.font_family=tk.StringVar(value=self.cfg.get('font_family','Segoe UI' if sys.platform=='win32' else 'DejaVu Sans')); self.font_weight=tk.StringVar(value=self.cfg.get('font_weight','Normal')); self.mod_marked=set(); self.mod_images=[]; self.mod_page=0; self.mod_icons={}; self.mod_remote={}; self.mod_marks={};self.mod_render_key=None;self.mod_icon_labels={};self.icon_generation=0;self.icon_job=None;self.icon_pending=None;self.image_cache=OrderedDict();self.filter_timer=None;self.visiblemods=[];self.chat_tables=[]; self.instance_image=None
        self.session=Session(); self.account_status=tk.StringVar(value=self.session.label()); self.model=tk.StringVar(value=self.cfg.get('chatgpt_model','')); self.cfkey=tk.StringVar(); self.key_status=tk.StringVar(); self.secret_entries=[]; self.load_keys()
        self.update_repo=tk.StringVar(value=updater.DEFAULT_REPO); self.share=tk.BooleanVar(value=False); self.status=tk.StringVar(value='Bereit'); self.pending_label=tk.StringVar(value='Keine Änderungen'); self.launch_cmd=tk.StringVar(value=self.cfg.get('launch_cmd',''))
        self.job_cancel=None;self.job_pending=None;self.live_started=False;self.live_value='';self.work_steps=[];self.work_started=0;self.work_label=tk.StringVar();self.work_percent=tk.StringVar();self.work_elapsed=tk.StringVar();self.attach_paths=[];self.sidebar_open=False;self.drop_target=None;self.force_follow=False;self.chat_widgets=[];self.bubble_images={};self.bubble_count=0;self.chat_limit=16;self.table_tags=[];self.copy_regions=[];self.chat_session_id=None;self.chat_first=0;self.chat_rendered_count=0;self.chat_render_key=None;self.chat_rendered_messages=[];self.chat_content_end=None;self.chat_layout_width=0;self.chat_resize_timer=None;self.simple_ui=tk.BooleanVar(value=bool(self.cfg.get('simple_ui',False)) or '--safe-mode' in sys.argv);self.startup_pending=True;self.startup_timer=None
        self.marked=set(); self.review_images=[]; self.history_images=[]; self.chat_media=[]; self.offered=None; self.prism_cancel=None; self.style=ttk.Style(self); self.style.theme_use('clam'); self.textwidgets=[]; self.trees=[]; self.buttons=[]; self.page_names={}; self.nav_buttons={}; self.apply_theme(); self.build(); self.apply_theme()
        self.after(80,self.poll); self.protocol('WM_DELETE_WINDOW',self.close)
        self.bind('<Control-o>',lambda e:self.pick_root()); self.bind('<Control-r>',lambda e:self.refresh(force=True)); self.bind('<Control-Shift-p>',lambda e:self.nb.select(self.review_tab) if self.ws else None); self.nb.enable_traversal()
        for i,tab in enumerate((self.prism_tab,self.create_tab,self.settings_tab,self.chat_tab,self.mods_tab,self.review_tab,self.history_tab),1):
            self.bind(f'<Alt-Key-{i}>',lambda e,t=tab:self.nb.select(t) if t in (self.prism_tab,self.create_tab,self.settings_tab) or self.ws else None)
        self.bind('<Control-n>',lambda e:self.new_chat())
        self.bind('<Control-comma>',lambda e:self.nb.select(self.settings_tab))
        self.after(500,self.setup_desktop)
        # Native Explorer subclassing is disabled until verified on a real Windows desktop.
        self.startup_timer=self.after(150,self.start_saved_instance)
    def start_saved_instance(self):
        self.startup_pending=False;self.startup_timer=None
        if self.busy or self.ws:return
        if '--safe-mode' in sys.argv:
            self.status.set('Sicherer Start · gespeicherte Instanz nicht automatisch geladen.')
            return
        self.status.set('Wähle ein Modpack aus oder erstelle ein neues.')
        if not self.prism_loaded:self.prism_scan()
    def apply_theme(self):
        self.bg,self.panel,self.fg,self.muted,self.accent,self.sel,self.line,self.ink,dark=design.THEMES[design.normalize(self.theme.get())]
        design.defaults(self)
        self.bubble_color=design.blend(self.panel,self.sel,.65) if dark else design.blend(self.bg,self.accent,.18)
        try: sz=max(10,min(20,int(self.scale.get())))
        except ValueError: sz=11
        family=self.font_family.get(); self.family=family; self.configure(bg=self.bg); weight='bold' if self.font_weight.get()=='Kräftig' else 'normal'; self.font_size=sz
        for n in ('TkDefaultFont','TkTextFont','TkMenuFont','TkHeadingFont'): font.nametofont(n).configure(family=family,size=sz,weight=weight)
        if 'PacksmithBold' not in font.names(self):self.bold_font=font.Font(self,name='PacksmithBold',exists=False,family=family,size=sz,weight='bold')
        font.nametofont('PacksmithBold').configure(family=family,size=sz,weight='bold')
        s=self.style; s.configure('.',background=self.bg,foreground=self.fg,font=(family,sz,weight)); s.configure('TFrame',background=self.bg); s.configure('TLabel',background=self.bg,foreground=self.fg); s.configure('Muted.TLabel',foreground=self.muted); s.configure('Title.TLabel',font=(family,sz+8,'bold')); s.configure('Section.TLabel',font=(family,sz+2,'bold')); s.configure('TButton',background=self.panel,foreground=self.fg,padding=(15,10),bordercolor=self.line,lightcolor=self.line,darkcolor=self.line,focuscolor=self.accent); s.map('TButton',background=[('active',self.sel),('disabled',self.bg)],foreground=[('disabled',self.muted)]); s.configure('Accent.TButton',background=self.accent,foreground=self.ink,bordercolor=self.accent); s.map('Accent.TButton',background=[('disabled',self.bg),('active',self.sel)],foreground=[('disabled',self.muted),('active',self.fg)]); s.configure('TEntry',fieldbackground=self.panel,foreground=self.fg,insertcolor=self.fg,padding=6,bordercolor=self.line,lightcolor=self.line,darkcolor=self.line); s.configure('TCombobox',fieldbackground=self.panel,foreground=self.fg,arrowcolor=self.fg,padding=4); s.map('TCombobox',fieldbackground=[('readonly',self.panel)],foreground=[('readonly',self.fg)]); s.configure('TNotebook',background=self.bg,borderwidth=0,bordercolor=self.line,lightcolor=self.line,darkcolor=self.line); s.configure('TNotebook.Tab',padding=(19,12),background=self.panel,foreground=self.muted,bordercolor=self.line,lightcolor=self.line,darkcolor=self.line); s.map('TNotebook.Tab',background=[('selected',self.sel),('active',self.sel)],foreground=[('selected',self.fg),('active',self.fg)]); s.configure('Treeview',background=self.panel,fieldbackground=self.panel,foreground=self.fg,rowheight=sz+21); s.map('Treeview',background=[('selected',self.sel)],foreground=[('selected',self.fg)]); s.configure('Treeview.Heading',background=self.bg,foreground=self.fg,font=(family,sz,'bold')); s.configure('Vertical.TScrollbar',background=self.panel,troughcolor=self.bg,bordercolor=self.line,lightcolor=self.line,darkcolor=self.line,arrowcolor=self.muted); s.configure('Horizontal.TScrollbar',background=self.panel,troughcolor=self.bg,bordercolor=self.line,lightcolor=self.line,darkcolor=self.line,arrowcolor=self.muted); s.configure('TCheckbutton',background=self.bg,foreground=self.fg); s.map('TCheckbutton',background=[('active',self.bg)]); s.configure('TLabelframe',background=self.bg); s.configure('TLabelframe.Label',background=self.bg,foreground=self.fg); s.configure('Card.TFrame',background=self.panel); s.configure('Card.TLabel',background=self.panel,foreground=self.fg); s.configure('Brand.TLabel',background=self.bg,foreground=self.fg,font=(family,sz+12,'bold')); s.configure('Horizontal.TProgressbar',background=self.sel,troughcolor=self.bg,bordercolor=self.bg)
        # Flat button and panel styles; preserve a visible keyboard focus ring.
        for name in design.BUTTON_STYLES:
            s.layout(name,[('Button.border',{'sticky':'nswe','children':[('Button.focus',{'sticky':'nswe','children':[('Button.padding',{'sticky':'nswe','children':[('Button.label',{'sticky':'nswe'})]})]})]})])
            s.configure(name,width=0,relief='flat',borderwidth=1,lightcolor=self.panel,darkcolor=self.panel,focuscolor=self.fg,focusthickness=1)
        s.configure('TButton',bordercolor=self.panel,lightcolor=self.panel,darkcolor=self.panel)
        s.configure('Accent.TButton',bordercolor=self.accent,lightcolor=self.accent,darkcolor=self.accent)
        s.configure('Nav.TButton',background=self.bg,foreground=self.fg,anchor='w',padding=(17,12),bordercolor=self.bg,lightcolor=self.bg,darkcolor=self.bg)
        s.map('Nav.TButton',background=[('active',self.sel),('pressed',self.sel)],foreground=[('active',self.fg)])
        s.configure('Selected.Nav.TButton',background=self.sel,foreground=self.fg,anchor='w',padding=(17,12),bordercolor=self.sel,lightcolor=self.sel,darkcolor=self.sel)
        s.map('Selected.Nav.TButton',background=[('active',self.sel)],foreground=[('active',self.fg)])
        for name,base,outer,fg in design.primary_styles(self):
            s.configure(name,background=base,foreground=fg,anchor='w' if 'Nav.' in name else 'center',padding=(17,12),bordercolor=base,lightcolor=base,darkcolor=base)
        s.configure('Card.TButton',background=design.blend(self.panel,self.bg,.70),foreground=self.fg)
        s.configure('Card.Accent.TButton',background=self.accent,foreground=self.ink)
        s.configure('Card.Section.TLabel',background=self.panel,foreground=self.fg,font=(family,sz+2,'bold'))
        s.configure('Card.Muted.TLabel',background=self.panel,foreground=self.muted)
        s.configure('Root.TCombobox',fieldbackground=self.panel,background=self.panel,foreground=self.fg,arrowcolor=self.muted,bordercolor=self.line,lightcolor=self.panel,darkcolor=self.panel,padding=(7,5))
        s.configure('Workspace.TNotebook',background=self.bg,borderwidth=0,tabmargins=0,bordercolor=self.bg,lightcolor=self.bg,darkcolor=self.bg)
        s.layout('Workspace.TNotebook.Tab',[])
        s.configure('Workspace.TFrame',background=self.bg)
        # Always configure a visible native fallback first. Rounded images affect
        # only buttons, not Text or Frame layout, and can be disabled in settings.
        disabled=design.blend(self.bg,'#808080',.22);muted=design.blend(self.fg,disabled,.50)
        for name in design.BUTTON_STYLES:
            s.map(name,background=[('disabled',disabled),('active',self.sel)],foreground=[('disabled',muted),('active',self.fg)],bordercolor=[('disabled',disabled)],lightcolor=[('disabled',disabled)],darkcolor=[('disabled',disabled)])
        if not self.simple_ui.get():
            try:design.style_round(self)
            except tk.TclError:
                self.simple_ui.set(True)
                self.apply_theme();return
        if hasattr(self,'nav_shell'):self.nav_shell.configure(width=max(190,sz*14));self.nav_shell.redraw()
        if hasattr(self,'update_button') and hasattr(self,'create_tab'):
            self.nav_icons={kind:design.nav_icon(self,kind) for kind in ('packs','create','settings','chat','mods','review','history','update')}
            for tab,kind in ((self.prism_tab,'packs'),(self.create_tab,'create'),(self.settings_tab,'settings'),(self.chat_tab,'chat'),(self.mods_tab,'mods'),(self.review_tab,'review'),(self.history_tab,'history')):
                self.nav_buttons[str(tab)].configure(image=self.nav_icons[kind],compound='left')
            self.update_button.configure(image=self.nav_icons['update'],compound='left')
        if hasattr(self,'brandmark'):
            self.brandmark.configure(background=self.bg); self.brandmark.delete('all')
            self.brandmark.create_polygon(18,3,33,12,18,21,3,12,fill='#b7caa5',outline='')
            self.brandmark.create_polygon(3,14,17,23,17,35,3,27,fill='#465b46',outline='')
            self.brandmark.create_polygon(19,23,33,14,33,27,19,35,fill='#b19162',outline='')
        self.textwidgets[:]=[w for w in self.textwidgets if w.winfo_exists()]
        for w in self.textwidgets: w.configure(bg=self.panel,fg=self.fg,insertbackground=self.fg,selectbackground=self.sel,selectforeground=self.fg,highlightbackground=self.line,highlightcolor=self.accent,font=(family,sz,weight),highlightthickness=1)
        if hasattr(self,'chat'):
            self.chat.configure(highlightthickness=0,padx=12,pady=12,wrap='word' if self.simple_ui.get() else 'none')
            self.chat.tag_configure('user_name',foreground=self.muted,font=(family,sz-1,'bold'),spacing1=20,spacing3=4,justify='right',rmargin=20)
            self.chat.tag_configure('assistant_name',foreground=self.fg,font=(family,sz,'bold'),spacing1=20,spacing3=7,lmargin1=18,lmargin2=18)
            self.chat.tag_configure('message',spacing1=2,spacing3=12,lmargin1=18,lmargin2=18,rmargin=18)
            self.chat.tag_configure('user_message',background=self.bubble_color,foreground=self.fg)
            self.chat.tag_configure('user_fallback',foreground=self.fg,background=self.bubble_color,spacing1=7,spacing3=7,lmargin1=30,lmargin2=30,rmargin=20,justify='right',wrap='word')
            self.chat.tag_configure('bubble_line',justify='right',rmargin=20,spacing1=0,spacing2=0,spacing3=0,wrap='none')
            self.chat.tag_configure('bubble_cap',justify='right',rmargin=20,spacing1=0,spacing2=0,spacing3=0,font=(family,1),wrap='none')
            for tag,bg in [('md_table_header',design.blend(self.panel,self.sel,.55)),('md_table_even',design.blend(self.panel,self.bg,.55)),('md_table_odd',self.panel)]:
                self.chat.tag_configure(tag,background=bg,foreground=self.fg,lmargin1=18,lmargin2=18,rmargin=18,spacing1=5,spacing3=5,wrap='word')
            self.chat.tag_configure('md_table_header',font='PacksmithBold')
            self.chat.tag_raise('sel')
            self.chat.tag_configure('live',foreground=self.fg,lmargin1=18,lmargin2=18,rmargin=18,spacing3=3,wrap='word')
            self.chat.tag_configure('md_body',spacing1=2,spacing2=3,spacing3=4,lmargin1=18,lmargin2=18,rmargin=20,wrap='word')
            self.chat.tag_configure('md_heading',font=(family,sz+2,'bold'),spacing1=12,spacing3=6,lmargin1=18,lmargin2=18,rmargin=18,wrap='word')
            self.chat.tag_configure('md_list',spacing1=2,spacing3=3,lmargin1=25,lmargin2=43,rmargin=18,wrap='word')
            self.chat.tag_configure('md_space',spacing1=1,spacing3=1,font=(family,5))
            self.chat.tag_configure('md_bold',font=(family,sz,'bold'))
            self.chat.tag_configure('md_em',font=(family,sz,'italic'))
            self.chat.tag_configure('md_inline',font=('Consolas' if sys.platform=='win32' else 'TkFixedFont',sz),background=self.bg)
            self.chat.tag_configure('md_code',font=('Consolas' if sys.platform=='win32' else 'TkFixedFont',sz),background=self.bg,lmargin1=22,lmargin2=22,rmargin=16,spacing1=4,spacing3=4,wrap='char')
            self.chat.tag_configure('md_link',foreground=self.accent if dark else '#345b42',underline=True)
            self.chat.tag_configure('md_chart',foreground=self.accent if dark else '#517451',lmargin1=20,lmargin2=20,wrap='char')
            self.chat.tag_configure('md_flow',background=self.sel,foreground=self.fg,lmargin1=24,lmargin2=24,rmargin=24,spacing1=5,spacing3=5,wrap='word',font='PacksmithBold')
            self.chat.tag_configure('md_arrow',foreground=self.accent if dark else '#517451',lmargin1=34,lmargin2=34,wrap='word')
            self.chat.tag_configure('md_image',lmargin1=18,lmargin2=18,spacing1=5,spacing3=5,wrap='word')
            self.chat.tag_configure('welcome',foreground=self.fg,font=(family,sz+9,'bold'),justify='center',spacing1=35,spacing3=12)
            self.chat.tag_configure('welcome_sub',foreground=self.muted,justify='center',spacing3=8)
        if hasattr(self,'composer_shell'):self.composer_shell.redraw();self.prompt.configure(highlightthickness=0)
        if hasattr(self,'chat_shell'):self.chat_shell.redraw()
        if hasattr(self,'prism_chat_shell'):self.prism_chat_shell.redraw();self.prism_composer_shell.redraw()
        design.native_theme(self)
        if hasattr(self,'prism_prompt'):self.prism_prompt.configure(highlightthickness=0);self.prism_conversation.configure(highlightthickness=0)
        if hasattr(self,'pack_icon'):self.pack_icon.configure(bg=self.panel)
        if hasattr(self,'prism_conversation'):self.prism_render_conversation()
    def label(self,parent,text,style=None):
        style=style or 'TLabel'
        if isinstance(parent,ttk.Frame) and parent.cget('style')=='Card.TFrame' and style in ('TLabel','Section.TLabel','Muted.TLabel'):style='Card.'+style
        return ttk.Label(parent,text=text,style=style)
    def btn(self,parent,text,command,accent=False,lock=True):
        style='Accent.TButton' if accent else 'TButton'
        if isinstance(parent,ttk.Frame) and parent.cget('style')=='Card.TFrame':style='Card.'+style
        b=ttk.Button(parent,text=text,command=command,style=style)
        if lock:
            self.buttons.append(b)
            if self.busy:b.state(['disabled'])
        return b
    def row(self,parent):
        f=ttk.Frame(parent,style='Card.TFrame' if isinstance(parent,ttk.Frame) and parent.cget('style')=='Card.TFrame' else 'TFrame'); f.pack(fill='x',pady=(0,6)); return f
    def section(self,parent,title,sub=''):
        self.label(parent,title,'Section.TLabel').pack(anchor='w',pady=(0,8))
        if sub:self.label(parent,sub,'Muted.TLabel').pack(anchor='w',pady=(0,10))
    def text(self,parent,height=10,readonly=False,wrap='word'):
        f=ttk.Frame(parent,style='Card.TFrame' if isinstance(parent,ttk.Frame) and parent.cget('style')=='Card.TFrame' else 'TFrame'); f.pack(fill='both',expand=True); w=tk.Text(f,height=height,wrap=wrap,undo=not readonly,relief='flat',padx=12,pady=10); y=ttk.Scrollbar(f,command=w.yview); w.configure(yscrollcommand=y.set); y.pack(side='right',fill='y'); 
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
    def selected_index(self,t):
        s=t.selection();
        if not s: raise ValueError('Bitte zuerst einen Eintrag auswählen.')
        return int(s[0])
    def build(self):
        outer=ttk.Frame(self,padding=(22,15)); outer.pack(fill='both',expand=True)
        h=self.row(outer); self.brandmark=tk.Canvas(h,width=37,height=39,highlightthickness=0,bd=0); self.brandmark.pack(side='left',padx=(0,8)); self.label(h,'packsmith.','Brand.TLabel').pack(side='left'); self.label(h,'  STUDIO','Muted.TLabel').pack(side='left',pady=(8,0)); self.update_button=self.btn(h,'Updates',self.update_dialog);self.update_button.configure(style='Update.TButton');self.update_button.pack(side='right'); self.label(h,'v'+__version__,'Muted.TLabel').pack(side='right',padx=14)
        self.instance_info=tk.StringVar(value='Keine Instanz ausgewählt');self.project_name=tk.StringVar(value='')
        r=ttk.Frame(outer); r.pack(side='bottom',fill='x',pady=(4,0)); r.configure(height=42);r.pack_propagate(False);self.progress=design.GrassLoader(r,self); self.progress_row=r
        ttk.Label(r,textvariable=self.status,style='Muted.TLabel',width=43).pack(side='left',fill='x',expand=True)
        self.work_panel=ttk.Frame(r);self.step_bar=ttk.Progressbar(self.work_panel,mode='indeterminate',maximum=100,length=120);self.step_bar.pack(side='left',padx=4)
        ttk.Label(self.work_panel,textvariable=self.work_percent,style='Muted.TLabel',width=6).pack(side='left')
        ttk.Label(self.work_panel,textvariable=self.work_elapsed,style='Muted.TLabel').pack(side='left',padx=4)
        workspace=ttk.Frame(outer); workspace.pack(fill='both',expand=True,pady=(10,0))
        self.nav_shell=design.RoundedPanel(workspace,self,radius=20,padding=10,edge=False);self.nav_shell.configure(width=190);self.nav_shell.pack(side='left',fill='y',padx=(0,12));self.nav_shell.pack_propagate(False);self.nav=self.nav_shell.body
        self.label(self.nav,'STUDIO','Card.Muted.TLabel').pack(anchor='w',padx=14,pady=(8,10))
        self.global_nav=ttk.Frame(self.nav,style='Card.TFrame');self.global_nav.pack(fill='x')
        self.project_nav=ttk.Frame(self.nav,style='Card.TFrame');self.project_active=False
        ttk.Separator(self.project_nav).pack(fill='x',pady=12)
        ttk.Label(self.project_nav,textvariable=self.project_name,style='Card.Section.TLabel',wraplength=145).pack(anchor='w',padx=8)
        ttk.Label(self.project_nav,textvariable=self.instance_info,style='Card.Muted.TLabel',wraplength=145).pack(anchor='w',padx=8,pady=(2,8))
        self.nb=ttk.Notebook(workspace,style='Workspace.TNotebook'); self.nb.pack(side='left',fill='both',expand=True)
        def page(name):
            f=ttk.Frame(self.nb,padding=(4,7)); self.nb.add(f,text=name); parent=self.project_nav if name in ('Assistent','Mods','Änderungen','Verlauf') else self.global_nav; b=ttk.Button(parent,text=name,command=lambda:self.nb.select(f),style='Nav.TButton'); b.pack(fill='x',pady=4); self.nav_buttons[str(f)]=b; return f
        self.chat_tab=p=page('Assistent')
        r=self.row(p); self.label(r,'Assistent','Section.TLabel').pack(side='left'); self.btn(r,'+ Neuer Chat',self.new_chat).pack(side='right'); self.btn(r,'Chats',self.toggle_sidebar).pack(side='right',padx=8)
        chatspace=ttk.Frame(p);chatspace.pack(fill='both',expand=True)
        self.chat_sidebar=ttk.Frame(chatspace,padding=(0,0,9,0));self.sidebar_tree=self.tree(self.chat_sidebar,['Chats'],[200]);self.sidebar_tree.bind('<Double-1>',lambda e:self.sidebar_select());self.sidebar_tree.bind('<Return>',lambda e:self.sidebar_select());r=self.row(self.chat_sidebar);self.btn(r,'Umbenennen',self.rename_chat).pack(side='left');self.btn(r,'Löschen',self.delete_sidebar_chat).pack(side='right')
        self.chat_main=ttk.Frame(chatspace);self.chat_main.pack(side='right',fill='both',expand=True)
        r=self.row(self.chat_main);self.older_button=self.btn(r,'Ältere Nachrichten',self.older_chat);self.older_button.pack(side='left');self.btn(r,'↓ Ans Ende',self.jump_to_end,lock=False).pack(side='right');self.btn(r,'Antwort kopieren',self.copy_last,lock=False).pack(side='right',padx=5)
        self.chat_shell=design.RoundedPanel(self.chat_main,self,radius=26,padding=13,edge=True);self.chat_shell.pack(fill='both',expand=True)
        self.chat=self.text(self.chat_shell.body,readonly=True);chat_format.readonly(self.chat);self.chat.tag_raise('sel');self.chat.bind('<Configure>',self.chat_resized,add='+');self.chat.bind('<Button-3>',self.chat_menu)
        self.chat_actions=ttk.Frame(self.chat_main);self.chat_actions.pack(fill='x',pady=(7,0))
        self.render_chat()
        self.quick=ttk.Frame(p); self.quick.pack(fill='x',pady=(8,0))
        for label,prompt in [('Mods finden','Suche passende Mods für mein Modpack.'),('Performance','Analysiere mein Modpack und schlage Performance-Verbesserungen vor.'),('Fehler beheben','Analysiere die Modliste und die letzten Logs auf Fehler.'),('Quests','Prüfe mein Modpack und schlage eine passende Questline vor.')]:
            self.btn(self.quick,label,lambda v=prompt:self.suggest_prompt(v)).pack(side='left',padx=(0,6))
        self.composer_shell=design.RoundedPanel(p,self,radius=26,padding=14);self.composer_shell.pack(fill='x',pady=(8,0));self.composer=self.composer_shell.body
        self.attach_row=ttk.Frame(self.composer,style='Card.TFrame');self.attach_row.pack(fill='x')
        self.prompt=tk.Text(self.composer,height=2,wrap='word',relief='flat',padx=8,pady=5,bd=0); self.textwidgets.append(self.prompt); self.prompt.pack(fill='x',expand=True); self.prompt.bind('<Return>',self.send_enter); self.prompt.bind('<Shift-Return>',self.prompt_newline);self.prompt.bind('<<Modified>>',self.resize_prompt)
        r=ttk.Frame(self.composer,style='Card.TFrame');r.pack(fill='x',pady=(5,0));self.btn(r,'＋ Datei',self.add_attachments).pack(side='left');self.model_button=self.btn(r,self.model.get() or 'Modell wählen',self.models);self.model_button.pack(side='left',padx=6);self.model.trace_add('write',lambda *a:self.model_button.configure(text=self.model.get() or 'Modell wählen'))
        self.send_button=self.btn(r,'Senden →',self.send,True);self.send_button.pack(side='right');self.stop_button=self.btn(r,'■ Stoppen',self.stop_chat,lock=False)
        self.btn(r,'↻ Erneut',self.retry_last).pack(side='right',padx=5)
        r=self.row(p); self.share_check=ttk.Checkbutton(r,text='Dateizugriff für KI',variable=self.share,command=self.change_share); self.share_check.pack(side='left'); self.buttons.append(self.share_check); ttk.Label(r,textvariable=self.account_status,style='Muted.TLabel').pack(side='left',padx=10)
        self.mods_tab=p=page('Mods'); self.section(p,'Installierte Mods')
        r=self.row(p); self.filter=tk.StringVar(); ttk.Entry(r,textvariable=self.filter).pack(side='left',fill='x',expand=True); self.btn(r,'Neu laden',lambda:self.refresh(force=True)).pack(side='left',padx=6); self.btn(r,'Bilder ergänzen',self.load_mod_art).pack(side='left',padx=4); self.btn(r,'Import…',self.import_jar).pack(side='left'); self.btn(r,'Export…',self.export_mods).pack(side='left',padx=6)
        r=self.row(p); self.btn(r,'☐ Alle Treffer',self.mark_all_mods).pack(side='left'); self.btn(r,'Auswahl aufheben',self.unmark_mods).pack(side='left',padx=4); self.btn(r,'Umschalten',self.toggle).pack(side='right'); self.btn(r,'🗑 Entfernen',self.remove_mod).pack(side='right',padx=4)
        r=self.row(p); self.mod_count=tk.StringVar(value='Keine Mods'); ttk.Label(r,textvariable=self.mod_count,style='Muted.TLabel').pack(side='left'); self.btn(r,'Weiter →',lambda:self.turn_mod_page(1)).pack(side='right'); self.btn(r,'← Zurück',lambda:self.turn_mod_page(-1)).pack(side='right',padx=4)
        self.mod_canvas,self.mod_cards=self.card_area(p); self.filter.trace_add('write',lambda *a:self.filter_changed())
        self.review_tab=p=page('Änderungen'); self.section(p,'Änderungen überprüfen'); r=self.row(p)
        self.btn(r,'☐ Alle',self.mark_all).pack(side='left'); self.btn(r,'Auswahl aufheben',self.unmark_all).pack(side='left',padx=4)
        self.btn(r,'🗑 Auswahl verwerfen',self.discard_selected).pack(side='left',padx=4)
        self.btn(r,'Anwenden & sichern',self.apply_changes,True).pack(side='right'); self.btn(r,'Auswahl anwenden',self.apply_selected).pack(side='right',padx=4)
        r=self.row(p); self.review_filter=tk.StringVar(value='Alle'); self.filterbox=ttk.Combobox(r,textvariable=self.review_filter,values=['Alle','Mods','Configs / Scripts','Downloads','Entfernen'],state='readonly',width=18); self.filterbox.pack(side='left'); self.filterbox.bind('<<ComboboxSelected>>',lambda e:self.review()); self.mark_label=tk.StringVar(); ttk.Label(r,textvariable=self.mark_label,style='Muted.TLabel').pack(side='left',padx=12)
        self.review_canvas,self.review_cards=self.card_area(p)
        self.history_tab=p=page('Verlauf'); self.section(p,'Verlauf'); r=self.row(p); self.btn(r,'Backup-Ordner öffnen',self.backup_folder).pack(side='right'); self.history_canvas,self.history_cards=self.card_area(p)
        self.settings_tab=p=page('Einstellungen')
        self.sub=ttk.Notebook(p); self.sub.pack(fill='both',expand=True)
        def subpage(name):
            f=ttk.Frame(self.sub,padding=(14,14)); self.sub.add(f,text=name); return f
        p=subpage('KI & Quellen'); self.section(p,'ChatGPT')
        ttk.Label(p,textvariable=self.account_status,style='Section.TLabel',wraplength=620).pack(anchor='w',pady=(0,8))
        r=self.row(p); self.btn(r,'Continue with ChatGPT',self.connect_chatgpt,True).pack(side='left'); self.btn(r,'Konten…',self.chatgpt_accounts).pack(side='left',padx=6); self.btn(r,'Abmelden',self.disconnect_chatgpt).pack(side='left')
        r=self.row(p); self.btn(r,'Nutzung verwalten',lambda:webbrowser.open(USAGE),lock=False).pack(side='left'); self.btn(r,'Credit-Sperre bestätigen',self.confirm_plan_only).pack(side='left',padx=6)
        self.label(p,'Nur ChatGPT-Plannutzung. Keine API-Abrechnung und kein automatischer Wechsel.','Muted.TLabel').pack(anchor='w',pady=4)
        r=self.row(p); self.label(r,'Modell').pack(side='left'); ttk.Label(r,textvariable=self.model).pack(side='left',padx=12); self.btn(r,'Modell wählen…',self.models).pack(side='left'); self.btn(r,'Verbindung testen',self.test_connection).pack(side='left',padx=6)
        ttk.Separator(p).pack(fill='x',pady=14)
        self.section(p,'Mod-Quellen')
        self.label(p,'Modrinth · ohne Anmeldung verfügbar','Muted.TLabel').pack(anchor='w',pady=(0,8))
        form=ttk.Frame(p); form.pack(fill='x',pady=(0,8)); form.columnconfigure(1,weight=1)
        self.label(form,'CurseForge (optional)').grid(row=0,column=0,sticky='w',pady=4,padx=(0,12)); entry=ttk.Entry(form,textvariable=self.cfkey,show='•'); entry.grid(row=0,column=1,sticky='ew',pady=4); self.secret_entries.append(entry)
        self.btn(form,'Sicher speichern',lambda:self.safe(self.store_key)).grid(row=0,column=2,padx=4); self.btn(form,'Entfernen',lambda:self.safe(self.remove_key)).grid(row=0,column=3,padx=4)
        r=self.row(p); self.show_keys=tk.BooleanVar(value=False); ttk.Checkbutton(r,text='Schlüssel anzeigen',variable=self.show_keys,command=lambda:[e.configure(show='' if self.show_keys.get() else '•') for e in self.secret_entries]).pack(side='left'); ttk.Label(r,textvariable=self.key_status,style='Muted.TLabel').pack(side='left',padx=8)
        self.btn(r,'Speichern',lambda:self.safe(self.save),True).pack(side='right')
        self.web_enabled=tk.BooleanVar(value=self.cfg.get('web_search',True));ttk.Checkbutton(p,text='Webrecherche (Dokumentationen, GitHub, Reddit) erlauben',variable=self.web_enabled,command=lambda:self.safe(self.save)).pack(anchor='w',pady=8)
        p=subpage('Darstellung'); self.section(p,'Darstellung')
        r=self.row(p); self.label(r,'Theme').pack(side='left'); theme=ttk.Combobox(r,textvariable=self.theme,values=list(design.THEMES),state='readonly',width=15); theme.pack(side='left',padx=12); theme.bind('<<ComboboxSelected>>',lambda e:self.safe(self.change_theme))
        r=self.row(p); self.label(r,'Schriftgröße').pack(side='left'); size=ttk.Combobox(r,textvariable=self.scale,values=['10','11','12','13','14','15','16','18','20'],state='readonly',width=8); size.pack(side='left',padx=12); size.bind('<<ComboboxSelected>>',lambda e:self.safe(self.change_theme))
        r=self.row(p); self.label(r,'Schriftart').pack(side='left'); families=sorted(set(font.families(self)),key=str.casefold); choices=[f for f in ('Segoe UI','Segoe UI Variable Text','Arial','Inter','Verdana','DejaVu Sans','Noto Sans') if f in families]; choices=list(dict.fromkeys([self.font_family.get(),*choices])); family=ttk.Combobox(r,textvariable=self.font_family,values=choices,state='readonly',width=22);family.pack(side='left',padx=12);family.bind('<<ComboboxSelected>>',lambda e:self.safe(self.change_theme))
        r=self.row(p); self.label(r,'Schriftstärke').pack(side='left'); weight=ttk.Combobox(r,textvariable=self.font_weight,values=['Normal','Kräftig'],state='readonly',width=15);weight.pack(side='left',padx=12);weight.bind('<<ComboboxSelected>>',lambda e:self.safe(self.change_theme))
        r=self.row(p);self.simple_toggle=ttk.Checkbutton(r,text='Schlichte Darstellung (Kompatibilitätsmodus)',variable=self.simple_ui,command=lambda:self.safe(self.change_theme));self.simple_toggle.pack(side='left');self.buttons.append(self.simple_toggle)
        self.label(p,'Enter senden · Shift+Enter Absatz · Strg+N neuer Chat · Alt+1–7','Muted.TLabel').pack(anchor='w',pady=8)
        self.btn(p,'Datenordner öffnen',lambda:self.safe(self.open_data),lock=False).pack(anchor='w',pady=8)
        self.prism_tab=page('Modpacks');self.create_tab=page('Erstellen');self.build_prism(self.prism_tab,self.create_tab)
        for tab in (self.prism_tab,self.create_tab):self.nav_buttons[str(tab)].pack(before=self.nav_buttons[str(self.settings_tab)],fill='x',pady=4)
        self.nb.select(self.prism_tab)
        self.nb.bind('<<NotebookTabChanged>>',self.tab_changed)
    def tab_changed(self,event=None):
        selected=self.nb.select()
        local={str(t) for t in (self.chat_tab,self.mods_tab,self.review_tab,self.history_tab)}
        if selected in local and not self.ws:
            self.nb.select(self.prism_tab);return
        if self.ws and selected in local:
            self.project_active=True;self.project_nav.pack(fill='x',pady=(4,0))
        elif selected not in local:
            self.project_active=False;self.project_nav.pack_forget()
        for name,button in self.nav_buttons.items():
            kind='Create.Nav.TButton' if name==str(self.create_tab) else 'Studio.Nav.TButton' if name==str(self.prism_tab) else 'Nav.TButton'
            button.configure(style=('Selected.' if name==selected else '')+kind)
        if selected==str(self.review_tab) and not self.busy:self.review()
        if selected==str(self.history_tab) and not self.busy:self.history()
        if selected==str(self.mods_tab) and not self.busy:self.filter_mods()
        if hasattr(self,'prism_tab') and selected in (str(self.prism_tab),str(self.create_tab)) and not self.busy and not self.prism_loaded and not self.startup_pending:self.prism_scan()
    def suggest_prompt(self,text):
        if self.busy or not self.ws:return
        self.nb.select(self.chat_tab)
        if self.prompt.get('1.0','end-1c').strip():self.prompt.insert('end','\n'+text)
        else:self.prompt.insert('1.0',text)
        self.prompt.focus_set()
    def setup_desktop(self):
        if os.name!='nt':return
        try:desktop.apply_icon(self)
        except Exception:pass
        root=Path(__file__).resolve().parents[1]
        if self.cfg.get('shortcut_root')==str(root):return
        if self.busy:self.after(300,self.setup_desktop);return
        def work():
            try:return desktop.shortcut(root)
            except Exception:return None
        def done(path):
            if path:self.cfg['shortcut_root']=str(root); self.save()
            else:self.status.set('Startmenü-Verknüpfung konnte nicht erstellt werden.')
        self.task('Startmenü wird eingerichtet…',work,done)
    def create_shortcut(self):
        root=Path(__file__).resolve().parents[1]
        def done(path):
            self.cfg['shortcut_root']=str(root); self.save(); self.status.set('Startmenü-Verknüpfung erstellt: '+path.stem)
        self.task('Startmenü-Verknüpfung erstellen…',lambda:desktop.shortcut(root),done)
    def open_data(self):
        APP_DIR.mkdir(parents=True,exist_ok=True)
        if os.name=='nt':os.startfile(APP_DIR)
        else:subprocess.Popen(['open' if sys.platform=='darwin' else 'xdg-open',str(APP_DIR)])
    def share_id(self):
        if not self.ws or not self.session.active:return None
        return hashlib.sha256((str(self.ws.root)+'|chatgpt|'+self.session.active.get('client_id','')+'|'+self.session.active.get('subject','')).encode()).hexdigest()
    def sync_share(self):
        try:key=self.share_id(); self.share.set(bool(self.cfg.get('file_access',{}).get(key,False)))
        except ValueError:self.share.set(False)
    def change_share(self):
        if self.busy or not self.ws:self.sync_share(); return
        self.safe(lambda:self.set_share(self.share.get()))
    def set_share(self,wanted):
        key=self.share_id()
        if not key:return
        prefs=self.cfg.setdefault('file_access',{})
        if wanted and not prefs.get(key):
            wanted=messagebox.askyesno('Dateizugriff für KI','Darf Packsmith für dieses Modpack relevante Configs, Skripte und Logs automatisch lesen und an OpenAI für deine ChatGPT-Anfragen übertragen?\n\nDateiänderungen benötigen weiterhin deine Bestätigung. Du kannst diese Freigabe jederzeit widerrufen.',parent=self)
        self.share.set(wanted); prefs[key]=wanted; self.save()
    def ensure_share(self):
        key=self.share_id()
        if key and key not in self.cfg.get('file_access',{}):self.set_share(True)
    def load_keys(self):
        try:
            self.cfkey.set(credentials.read('https://api.curseforge.com/v1','curseforge') or os.environ.get('CURSEFORGE_API_KEY',''))
            self.key_status.set('Windows-Tresor verfügbar' if credentials.available() else 'Nur Sitzungsspeicher (kein Windows)')
        except Exception:self.key_status.set('CurseForge-Schlüssel konnte nicht geladen werden.')
    def store_key(self):
        credentials.write('https://api.curseforge.com/v1',self.cfkey.get().strip(),'curseforge');self.key_status.set('Schlüssel sicher in Windows gespeichert');self.save()
    def remove_key(self):
        if not messagebox.askyesno('Schlüssel entfernen','CurseForge-Schlüssel aus Packsmith und Windows-Tresor entfernen?',parent=self):return
        if credentials.available():credentials.delete('https://api.curseforge.com/v1','curseforge')
        self.cfkey.set('');self.assistant=None;self.key_status.set('Schlüssel entfernt')
    def clean(self,value):return self.session.redact(str(value),self.cfkey.get().strip())
    def account_changed(self,reset_model=False):
        self.account_status.set(self.session.label());self.assistant=None;self.sync_share()
        if reset_model:self.model.set('')
        self.save()
    def connect_chatgpt(self):
        if self.busy:return
        self.sign_in(self.session.active.get('client_id'))
    def sign_in(self,client=None):
        def done(enabled):
            self.account_changed(True)
            if enabled:
                messagebox.showinfo('ChatGPT verbunden','Berechtigte KI-Anfragen nutzen deinen ChatGPT-Plan. Um keine zusätzlichen Credits zu verbrauchen, schalte in ChatGPT unter Einstellungen → Nutzung die Credit-Nutzung für Apps und automatische Credit-Käufe aus. Bestätige anschließend die Credit-Sperre hier in Packsmith.',parent=self)
                self.confirm_plan_only()
                if self.session.ready:self.models()
            else:messagebox.showinfo('ChatGPT','Angemeldet, aber Plannutzung nicht freigegeben. Ohne diese Freigabe sendet Packsmith keine KI-Anfragen.',parent=self)
        self.task('ChatGPT-Anmeldung im Browser…',lambda:self.session.sign_in(client),done)
    def chatgpt_accounts(self):
        if self.busy:return
        self.choose_dialog('ChatGPT-Konten',[('', '+ Anderes ChatGPT-Konto anmelden'),*self.session.choices()],self.switch_account)
    def switch_account(self,client):
        if not client:self.sign_in();return
        self.session.select(client);self.account_changed(True)
        if not self.session.enabled:self.sign_in(client)
        else:self.models()
    def disconnect_chatgpt(self):
        if self.busy or not self.session.active:return
        def done(revoked):
            self.account_changed(True)
            if not revoked:messagebox.showwarning('Abgemeldet','Lokal abgemeldet. Die serverseitige Abmeldung konnte nicht bestätigt werden. Trenne Packsmith gegebenenfalls in den ChatGPT-Einstellungen.',parent=self)
        self.task('ChatGPT wird abgemeldet…',self.session.sign_out,done)
    def confirm_plan_only(self):
        if not self.session.enabled:
            messagebox.showinfo('ChatGPT','Bitte zuerst anmelden und die Plannutzung erlauben.',parent=self);return
        if messagebox.askyesno('Nur enthaltenes Kontingent','Hast du in ChatGPT → Einstellungen → Nutzung die Credit-Nutzung für Apps sowie automatische Credit-Käufe deaktiviert und ist dein Kontingent verfügbar?\n\nPacksmith kann diese Kontoeinstellungen nicht selbst ändern oder verifizieren. Bestätige nur, wenn du sie geprüft hast.',parent=self):
            self.session.confirm_credits_disabled();self.account_changed()
        else:webbrowser.open(USAGE)
    def test_connection(self):
        def done(result):
            self.account_status.set(self.session.label())
            messagebox.showinfo('Verbindung','ChatGPT-Modellliste erfolgreich geladen. Es wurde keine KI-Anfrage ausgeführt.',parent=self)
        self.task('ChatGPT-Verbindung prüfen…',self.session.models,done)
    def safe(self,fn):
        try:return fn()
        except Exception as e: messagebox.showerror('Packsmith',self.clean(e),parent=self); self.status.set('Vorgang fehlgeschlagen.')
    def require(self):
        if self.busy: raise ValueError('Ein Vorgang läuft bereits.')
        if not self.ws: raise ValueError('Zuerst Instanz öffnen.')
        return self.ws
    def catalog(self): return Catalog(self.version.get().strip(),self.loader.get(),self.cfkey.get().strip())
    def save(self):
        if hasattr(self,'web_enabled'):self.cfg['web_search']=self.web_enabled.get()
        for value in (self.model.get(),self.launch_cmd.get(),self.rootvar.get()):
            if self.clean(value)!=value:raise ValueError('Ein Einstellungsfeld enthält möglicherweise Zugangsdaten.')
        if hasattr(self,'prism_prompt'):self.prism_capture_draft()
        self.cfg.update(simple_ui=self.simple_ui.get(),font_v16=True,font_family=self.font_family.get(),font_weight=self.font_weight.get(),root=str(self.ws.root) if self.ws else self.rootvar.get(),version=self.version.get(),loader=self.loader.get(),theme=self.theme.get(),font=self.scale.get(),chatgpt_model=self.model.get(),launch_cmd=self.launch_cmd.get(),update_repo=self.update_repo.get()); 
        for legacy in ('base','model','budget'):self.cfg.pop(legacy,None)
        if self.ws: remember_instance(self.cfg,self.ws.root,self.version.get(),self.loader.get())
        save_settings(self.cfg); self.status.set('Einstellungen gespeichert.')
    def change_theme(self):
        if self.busy:return
        self.apply_theme();self.save();self.draw_pack_icon();self.mod_render_key=None;self.chat_render_key=None;self.render_chat();self.review()
        if self.nb.select()==str(self.mods_tab):self.filter_mods()
        if self.nb.select()==str(self.history_tab):self.history()
        if self.nb.select()==str(self.prism_tab):self.prism_render()
    def pick_root(self):
        if self.busy:return
        p=filedialog.askdirectory(title='Minecraft-Instanzordner auswählen');
        if p:self.safe(lambda:self.open_root(p))
    def open_root(self,p,initial=False):
        if self.busy:raise ValueError('Vorgang läuft.')
        if not p:raise ValueError('Ordner fehlt.')
        p=Path(p).expanduser();
        if (p/'.minecraft').is_dir() and not (p/'mods').is_dir():p=p/'.minecraft'
        if (p/'minecraft').is_dir() and not (p/'mods').is_dir():p=p/'minecraft'
        if not p.is_dir():raise ValueError('Instanzordner nicht gefunden.')
        if self.ws and self.ws.root==p.resolve() and self.chats:
            self.nb.select(self.chat_tab);self.tab_changed();return
        if self.ws and self.ws.pending and not messagebox.askyesno('Instanz wechseln','Vorgemerkte Änderungen verwerfen?'):return
        if not any((p/n).exists() for n in ('mods','config','options.txt','logs','versions')) and not messagebox.askyesno('Ordner prüfen','Keine typische Minecraft-Struktur gefunden. Trotzdem öffnen?'):return
        self.chat_session_id=None;self.chat_limit=16;self.reset_work_panel();self.attach_paths=[];self.render_attachments();self.marked.clear(); self.mod_marked.clear(); self.mod_page=0;self.mod_icons={};self.mod_remote={};self.mods=[];self.offered=None;self.chat_media=[]; self.ws=Workspace(p); self.rootvar.set(str(self.ws.root)); self.sync_share(); v,l=detect(p)
        self.version.set(v); self.loader.set(l)
        self.project_name.set(p.parent.name if p.name in ('minecraft','.minecraft') else p.name);self.instance_info.set('Minecraft '+(v or 'unbekannt')+'   ·   '+({'forge':'Forge','neoforge':'NeoForge','fabric':'Fabric','quilt':'Quilt'}.get(l,'Loader unbekannt')))
        self.draw_pack_icon();self.mod_render_key=None;self.icon_generation+=1;self.icon_pending=None;self.chat_render_key=None;self.assistant=None;self.chats=None;self.force_follow=True;self.prompt.delete('1.0','end');self.settext(self.chat,'Chatverlauf wird geladen …');self.review()
        root=self.ws.root;cfg=copy.deepcopy(self.cfg)
        def load():
            try:chats=Chats(root);error=None
            except Exception as e:chats=None;error=str(e)
            return chats,error,inventory(root,persistent=True),known_instances(cfg)
        def ready(result):
            self.chats,error,mods,instances=result
            if error:self.settext(self.chat,'Chatverlauf konnte nicht geladen werden. Die Originaldaten bleiben erhalten.');messagebox.showerror('Chatverlauf',error,parent=self)
            else:
                self.chat_media=next((m.get('media',[]) for m in reversed(self.chats.messages()) if m.get('role')=='assistant'),[]);self.render_chat();self.refresh_sidebar()
            self.got_mods(mods);self.save();self.manual_instances=sorted(set(instances)|{str(root)},key=str.casefold)
            if self.nb.select() in (str(self.chat_tab),str(self.mods_tab),str(self.review_tab),str(self.history_tab)):self.tab_changed()
        self.nb.select(self.chat_tab);self.tab_changed()
        self.task('Modpack und Chatverlauf werden geladen…',load,ready)
    def draw_pack_icon(self):
        if not hasattr(self,'pack_icon'):return
        c=self.pack_icon;c.configure(bg=self.panel);c.delete('all');self.instance_image=None
        p=artwork.instance_icon(self.ws.root) if self.ws else None
        if p:
            try:
                img=tk.PhotoImage(file=p);factor=max(1,(max(img.width(),img.height())+43)//44);self.instance_image=img.subsample(factor) if factor>1 else img;c.create_image(22,22,image=self.instance_image);return
            except tk.TclError:pass
        # Original pixel-art dirt block, no external asset.
        colors=['#8c5c38','#a4744d','#795034','#bc8b5a','#5d422c']
        for y in range(8):
            for x in range(8):c.create_rectangle(2+x*5,2+y*5,7+x*5,7+y*5,fill=colors[(x*17+y*11+x*y*3)%len(colors)],outline='')
    def send_enter(self,event=None):
        self.send();return 'break'
    def prompt_newline(self,event=None):
        self.prompt.insert('insert','\n');return 'break'
    def task(self,title,work,done):
        if self.busy:return
        self.busy=True; self.status.set(title); self.progress.pack(side='right'); self.work_panel.pack(side='right'); self.progress.start(12)
        if self.job_cancel is None:
            self.work_elapsed.set('');self.work_percent.set('—');self.step_bar.configure(mode='indeterminate',value=0);self.step_bar.start(12)
        self.buttons[:]=[b for b in self.buttons if b.winfo_exists()]
        for b in self.buttons:b.state(['disabled'])
        self.lock_controls(True)
        self.prism_sync_buttons()
        def run():
            try:self.events.put(('done',done,work()))
            except Exception as e:self.events.put(('error',None,str(e)))
        threading.Thread(target=run,daemon=True).start()
    def lock_controls(self,lock):
        if lock:
            self.locked_controls=[]
            def visit(widget):
                for child in widget.winfo_children():
                    if isinstance(child,(ttk.Entry,ttk.Combobox)):
                        if not child.instate(['disabled']):
                            child.state(['disabled']);self.locked_controls.append(child)
                    visit(child)
            visit(self)
        else:
            for child in getattr(self,'locked_controls',[]):
                if child.winfo_exists():child.state(['!disabled'])
            self.locked_controls=[]
    def poll(self):
        newest_live=None
        try:
            while True:
                typ,callback,val=self.events.get_nowait()
                if typ=='icons':
                    self.safe(lambda:self.finish_icon_job(*val));continue
                if typ=='drop':
                    if not self.busy:self.safe(lambda:self.accept_attachments(val))
                    continue
                if typ=='live':
                    newest_live=val;continue
                if typ=='step':
                    if self.job_cancel is not None and not self.job_cancel.is_set():self.update_work(*val)
                    continue
                if typ=='progress': self.status.set(val); continue
                newest_live=None
                cancelled=self.job_cancel is not None and self.job_cancel.is_set()
                was_chat=self.job_cancel is not None
                if cancelled and self.ws is not None and self.job_pending is not None:self.ws.pending=self.job_pending
                concept_cancelled=self.prism_cancel is not None and self.prism_cancel.is_set()
                if self.prism_cancel is not None:
                    self.prism_cancel=None;self.prism_concept_finished()
                self.busy=False; self.progress.stop(); self.progress.pack_forget();self.step_bar.stop();self.work_panel.pack_forget();self.work_nav_tick(0)
                for b in self.buttons:
                    if b.winfo_exists():b.state(['!disabled'])
                self.lock_controls(False)
                if was_chat:self.finish_work(cancelled,typ=='error')
                if cancelled:
                    self.status.set('Auftrag gestoppt · neue Änderungen verworfen');self.render_chat();self.render_chat_actions()
                elif concept_cancelled:self.status.set('Konzept-Anfrage gestoppt.')
                elif typ=='error':
                    self.status.set('Fehler');self.account_status.set(self.session.label());self.render_chat();messagebox.showerror('Packsmith',self.clean(val),parent=self)
                else:self.status.set('Bereit');self.safe(lambda:callback(val))
                if self.updating:return
                self.prism_sync_buttons()
                if not self.busy:
                    self.review()
                    if self.nb.select() in (str(self.prism_tab),str(self.create_tab)) and not self.prism_loaded:self.prism_scan()
                    if self.nb.select()==str(self.mods_tab):self.filter_mods()
        except queue.Empty:pass
        if newest_live is not None and self.job_cancel is not None and not self.job_cancel.is_set():self.show_live(newest_live)
        if self.job_cancel is not None or self.prism_cancel is not None:
            seconds=int(time.monotonic()-self.work_started);self.work_elapsed.set(f'{seconds//60:02d}:{seconds%60:02d}')
        self.after(80,self.poll)
    def refresh(self,force=False):
        def f():
            w=self.require()
            self.task('Modliste wird gelesen…',lambda:inventory(w.root,persistent=True,force=force),self.got_mods)
        self.safe(f)
    def got_mods(self,result):
        self.mods=result;self.mod_render_key=None;self.mod_icons={};self.mod_remote={};self.icon_generation+=1;self.icon_pending=None;self.mod_marked.intersection_update(m['file'] for m in self.mods)
        self.visiblemods=list(result)
        if self.nb.select()==str(self.mods_tab):self.filter_mods()
    def load_mod_art(self):
        if self.busy or not self.ws:return
        def f():
            w=self.require()
            if self.filter_timer is not None:self.filter_mods()
            mods=self.visiblemods[self.mod_page*40:self.mod_page*40+40]
            if not mods:return
            if not self.cfg.get('mod_art_consent'):
                if not messagebox.askyesno('Modrinth-Bilder','Für die sichtbaren Mods werden ausschließlich SHA-1-Prüfsummen an Modrinth gesendet, um exakte Projekte und Logos zu erkennen. Keine Dateien oder lokalen Pfade. Erlauben?',parent=self):return
                self.cfg['mod_art_consent']=True;self.save()
            catalog=Catalog('unknown','forge')
            def done(result):
                self.mod_remote.update(result);self.filter_mods();self.status.set(f'{len(result)} Modrinth-Projekte erkannt.')
            self.task('Mod-Bilder werden gesucht…',lambda:catalog.installed_art(w.root,mods),done)
        self.safe(f)
    def filter_changed(self):
        self.mod_page=0
        if self.filter_timer is not None:self.after_cancel(self.filter_timer)
        self.filter_timer=self.after(180,self.run_filter)
    def run_filter(self):
        self.filter_timer=None
        if self.busy:return
        self.mod_canvas.yview_moveto(0);self.filter_mods()
    def turn_mod_page(self,step):
        self.mod_page=max(0,self.mod_page+step);self.mod_canvas.yview_moveto(0);self.filter_mods()
    def filter_mods(self):
        if not hasattr(self,'mod_cards') or self.busy:return
        if self.filter_timer is not None:self.after_cancel(self.filter_timer);self.filter_timer=None
        query=self.filter.get().casefold();self.visiblemods=[m for m in self.mods if query in (str(m.get('name',''))+' '+m['file']+' '+' '.join(m['ids'])).casefold()]
        old_scroll=self.mod_canvas.yview()[0];self.mod_page=min(self.mod_page,max(0,(len(self.visiblemods)-1)//40))
        page=self.visiblemods[self.mod_page*40:self.mod_page*40+40];pending=self.ws.pending if self.ws else {}
        key=(id(self.mods),query,self.mod_page,tuple(sorted(pending)),tuple((m['file'],repr(self.mod_remote.get(m['file']))) for m in page))
        if key==self.mod_render_key:self.update_mod_marks();return
        self.mod_render_key=key;self.clear_cards(self.mod_cards);self.mod_images=[];self.mod_marks={};self.mod_icon_labels={};self.mod_canvas.configure(bg=self.bg)
        self.icon_generation+=1;needed=[]
        self.mod_count.set(f'{len(self.visiblemods)} Mods · {len(self.mod_marked)} markiert · Seite {self.mod_page+1}/{max(1,(len(self.visiblemods)+39)//40)}')
        if not self.visiblemods:self.label(self.mod_cards,'Keine Mods gefunden.','Muted.TLabel').pack(anchor='w',pady=16)
        pending=self.ws.pending if self.ws else {}
        for m in self.visiblemods[self.mod_page*40:self.mod_page*40+40]:
            name=m['file'];card=self.card(self.mod_cards);row=ttk.Frame(card,style='Card.TFrame');row.pack(fill='x')
            mark=self.btn(row,'☒' if name in self.mod_marked else '☐',lambda p=name:self.mark_mod(p));mark.pack(side='left',padx=(0,9));self.mod_marks[name]=mark
            local=self.mod_icons.get(name)
            if name not in self.mod_icons or local and not Path(local).exists():needed.append(name)
            self.mod_icon_labels[name]=self.picture(row,{'local_icon':self.mod_icons.get(name),**self.mod_remote.get(name,{})},self.mod_images,'◆')
            body=ttk.Frame(row,style='Card.TFrame');body.pack(side='left',fill='x',expand=True)
            ttk.Label(body,text=str(self.mod_remote.get(name,{}).get('name') or m.get('name') or name)[:150],style='Card.TLabel',font='PacksmithBold',wraplength=390).pack(anchor='w')
            status='Vorgemerkt' if 'mods/'+name in pending else 'Aktiv' if m['enabled'] else 'Deaktiviert'
            ttk.Label(body,text=' · '.join(v for v in (m.get('version',''),m.get('loader',''),status) if v),style='Card.TLabel').pack(anchor='w')
            self.btn(row,'Details',lambda v=m:self.details_window(v.get('name') or v['file'],v['file']+'\n\nMod-IDs: '+', '.join(v['ids'])+'\nAbhängigkeiten: '+', '.join(v['requires'])+'\n'+v.get('issue',''))).pack(side='right')
            for widget in (row,body,*body.winfo_children()):self.mod_cards._attach_wheel(widget)
        self.mod_canvas.yview_moveto(old_scroll)
        if self.ws and needed and self.nb.select()==str(self.mods_tab):
            self.icon_pending=(self.icon_generation,self.ws.root,needed);self.start_icon_job()
    def start_icon_job(self):
        if self.icon_job is not None or not self.icon_pending:return
        generation,root,names=self.icon_pending;self.icon_pending=None;self.icon_job=generation
        def run():
            result={}
            try:
                for name in names:result[name]=artwork.mod_icon(root/'mods'/name)
                artwork.trim_cache()
            finally:self.events.put(('icons',None,(generation,root,result)))
        threading.Thread(target=run,daemon=True).start()
    def finish_icon_job(self,generation,root,result):
        self.icon_job=None
        if self.ws and self.ws.root==root and generation==self.icon_generation:
            self.mod_icons.update(result)
            for name in result:
                label=self.mod_icon_labels.get(name)
                if label is not None and label.winfo_exists():
                    img=self.cached_picture({'local_icon':result[name],**self.mod_remote.get(name,{})})
                    if img is not None:label.configure(image=img,text='',width=0);self.mod_images.append(img)
        self.start_icon_job()
    def mark_mod(self,name):
        if self.busy:return
        if name in self.mod_marked:self.mod_marked.remove(name)
        else:self.mod_marked.add(name)
        self.update_mod_marks(name)
    def update_mod_marks(self,only=None):
        items=self.mod_marks.items() if only is None else [(only,self.mod_marks[only])] if only in self.mod_marks else []
        for name,b in items:
            if b.winfo_exists():b.configure(text='☒' if name in self.mod_marked else '☐')
        self.mod_count.set(f'{len(self.visiblemods)} Mods · {len(self.mod_marked)} markiert · Seite {self.mod_page+1}/{max(1,(len(self.visiblemods)+39)//40)}')
    def mark_all_mods(self):
        if self.busy:return
        if self.filter_timer is not None:self.filter_mods()
        self.mod_marked.update(m['file'] for m in self.visiblemods);self.update_mod_marks()
    def unmark_mods(self):
        if not self.busy:self.mod_marked.clear();self.update_mod_marks()
    def stage_mod_selection(self,remove=False):
        if self.busy:return
        def f():
            w=self.require();names=sorted(self.mod_marked)
            if not names:raise ValueError('Bitte zuerst Mods markieren.')
            original=w.pending.copy()
            try:
                for name in names:
                    path='mods/'+name
                    if path in w.pending:raise ValueError('Für diese Mod ist bereits eine Änderung vorgemerkt: '+name)
                    if remove:w.stage_asset(path,None,'Manuell entfernen')
                    else:w.toggle(name)
                    meta=next((m for m in self.mods if m['file']==name),{})
                    for rel in w.expanded_selection([path]):
                        c=w.pending[rel];c.meta={**(c.meta or {}),'name':meta.get('name') or name,'version':meta.get('version',''),'local_icon':self.mod_icons.get(name),'icon_url':self.mod_remote.get(name,{}).get('icon_url'),'action':'Entfernen' if remove else 'Deaktivieren' if meta.get('enabled') else 'Aktivieren'}
            except Exception:w.pending=original;raise
            self.mod_marked.clear();self.offered=None;self.filter_mods();self.review();self.nb.select(self.review_tab)
        self.safe(f)
    def toggle(self):self.stage_mod_selection()
    def remove_mod(self):self.stage_mod_selection(True)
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
    def choose_dialog(self,title,items,callback):
        if not items:messagebox.showinfo(title,'Keine Einträge.'); return
        d=tk.Toplevel(self,bg=self.bg); d.title(title); d.geometry('640x430'); d.transient(self); d.grab_set(); f=ttk.Frame(d,padding=14); f.pack(fill='both',expand=True); t=self.tree(f,['Eintrag'],[540]); self.filltree(t,[(name,) for _,name in items]); t.selection_set('0')
        def choose():
            if t.selection(): val=items[int(t.selection()[0])][0]; d.destroy(); self.safe(lambda:callback(val))
        ttk.Button(f,text='Auswählen',command=choose).pack(anchor='e',pady=8); t.bind('<Double-1>',lambda e:choose()); d.bind('<Return>',lambda e:choose()); d.bind('<Escape>',lambda e:d.destroy()); t.focus_set()
    def card_area(self,parent):
        outer=ttk.Frame(parent);outer.pack(fill='both',expand=True)
        canvas=tk.Canvas(outer,bg=self.bg,highlightthickness=0);scroll=ttk.Scrollbar(outer,command=canvas.yview);canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y');canvas.pack(side='left',fill='both',expand=True)
        inner=ttk.Frame(canvas);window=canvas.create_window(0,0,window=inner,anchor='nw')
        inner.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>',lambda e:canvas.itemconfigure(window,width=e.width))
        def wheel(e):
            canvas.yview_scroll(-1 if e.delta>0 or getattr(e,'num',0)==4 else 1,'units')
        def attach(widget):
            widget.bind('<MouseWheel>',wheel);widget.bind('<Button-4>',wheel);widget.bind('<Button-5>',wheel)
        attach(canvas);attach(inner);inner._attach_wheel=attach
        return canvas,inner
    def clear_cards(self,parent):
        for child in parent.winfo_children():child.destroy()
        self.buttons[:]=[b for b in self.buttons if b.winfo_exists()]
    def card(self,parent):
        shell=design.RoundedPanel(parent,self,radius=12,padding=12,edge=False);shell.pack(fill='x',pady=(0,8));c=shell.body
        if hasattr(parent,'_attach_wheel'):
            for w in (shell,shell.back,c):parent._attach_wheel(w)
        return c
    def work_nav_tick(self,frame):
        if not hasattr(self,'chat_tab'):return
        active=self.busy and (self.job_cancel is not None or self.prism_cancel is not None)
        glyph=('◐','◓','◑','◒')[(frame//3)%4]
        for tab,label,working in [(self.chat_tab,'Assistent',self.job_cancel is not None),(self.create_tab,'Erstellen',self.prism_cancel is not None)]:
            nav=self.nav_buttons[str(tab)];text=label+'  '+glyph if active and working else label
            if nav.cget('text')!=text:nav.configure(text=text)
    def inline_chat_image(self,widget,url,label='Bild'):
        if self.simple_ui.get() or not knowledge.image_url(url):return False
        refs=getattr(widget,'_media_refs',[])
        if len(refs)>=32:return False
        path=knowledge.chat_image_path(url)
        if path is None:return False
        if not path.is_file():path=APP_DIR/'mod-icons'/(hashlib.sha256(url.encode()).hexdigest()+'.png')
        try:
            if not path.is_file() or path.is_symlink() or path.stat().st_size>4*1024*1024:return False
            import struct
            with path.open('rb') as f:header=f.read(24)
            if len(header)!=24 or header[:8]!=b'\x89PNG\r\n\x1a\n' or header[12:16]!=b'IHDR':return False
            w,h=struct.unpack('>II',header[16:24])
            if not 0<w<=2048 or not 0<h<=2048:return False
            im=tk.PhotoImage(master=widget,file=str(path));width=max(100,min(320,widget.winfo_width()-70 if widget.winfo_width()>120 else 300));factor=max(1,(im.width()+width-1)//width,(im.height()+179)//180)
            if factor>1:im=im.subsample(factor)
            pos=widget.index('end-1c');widget.image_create(pos,image=im);widget.insert('end','\n','md_image');widget.tag_add('md_image',pos,'end-1c')
            widget.insert('end',self.clean(label)[:100]+'\n','md_body');refs.append(im);widget._media_refs=refs;return True
        except (OSError,ValueError,tk.TclError):return False
    def persist_draft(self):
        save_settings(self.cfg)
    def cached_picture(self,meta):
        # Network downloads happen in the assistant worker; rendering uses cached PNGs only.
        url=meta.get('icon_url')
        img=None
        local=meta.get('local_icon')
        if local or isinstance(url,str) and url:
            p=Path(local) if local else APP_DIR/'mod-icons'/(hashlib.sha256(url.encode()).hexdigest()+'.png')
            if local and not p.resolve().is_relative_to((APP_DIR/'local-icons').resolve()):p=APP_DIR/'missing.png'
            try:
                st=p.stat();key=(str(p),st.st_size,st.st_mtime_ns)
                if key in self.image_cache:
                    self.image_cache.move_to_end(key);return self.image_cache[key]
                if p.is_file() and st.st_size<=800000 and artwork.valid_png(p.read_bytes()):
                    img=tk.PhotoImage(file=str(p));factor=max(1,(max(img.width(),img.height())+39)//40)
                    if factor>1:img=img.subsample(factor)
                    self.image_cache[key]=img
                    while len(self.image_cache)>128:self.image_cache.popitem(last=False)
            except (OSError,tk.TclError):img=None
        return img
    def picture(self,parent,meta,images,fallback='◆'):
        img=self.cached_picture(meta)
        if img is not None:images.append(img)
        label=ttk.Label(parent,image=img,style='Card.TLabel') if img else ttk.Label(parent,text=fallback,style='Card.TLabel',width=3)
        label.pack(side='left',padx=(0,10));return label
    def change_info(self,c):
        meta=c.meta or {}; name=meta.get('name') or Path(c.path).name
        action=meta.get('action') or ('Entfernen' if c.data is None else 'Hinzufügen' if c.before is None else 'Bearbeiten')
        kind='Mod' if c.path.startswith('mods/') else 'Resourcepack' if c.path.startswith('resourcepacks/') else 'Shader' if c.path.startswith('shaderpacks/') else 'Datei'
        return name,kind,action,meta
    def review(self):
        if self.busy:return
        pending=self.ws.pending if self.ws else {}
        self.marked.intersection_update(pending);n=len(pending)
        self.pending_label.set(f'{n} Dateiänderungen vorgemerkt' if n else 'Keine Änderungen')
        self.nb.tab(self.review_tab,text=f'Änderungen ({n})' if n else 'Änderungen');self.nav_buttons[str(self.review_tab)].configure(text=f'Änderungen ({n})' if n else 'Änderungen')
        self.mark_label.set(f'{len(self.marked)} von {n} markiert')
        if self.nb.select()!=str(self.review_tab):
            self.render_chat_actions();return
        self.clear_cards(self.review_cards);self.review_images=[];self.review_canvas.configure(bg=self.bg)
        if not pending:self.label(self.review_cards,'Alles aufgeräumt. Keine vorgemerkten Änderungen.','Muted.TLabel').pack(anchor='w',pady=16)
        mode=self.review_filter.get()
        displayed=set()
        for path,c in pending.items():
            if c.group and c.group in displayed:continue
            if c.group:displayed.add(c.group)
            name,kind,action,meta=self.change_info(c)
            if mode=='Mods' and kind!='Mod' or mode=='Configs / Scripts' and kind!='Datei' or mode=='Downloads' and (not meta.get('provider') or c.data is None) or mode=='Entfernen' and c.data is not None:continue
            card=self.card(self.review_cards);row=ttk.Frame(card,style='Card.TFrame');row.pack(fill='x')
            self.btn(row,'☒' if path in self.marked else '☐',lambda p=path:self.mark_change(p)).pack(side='left',padx=(0,8))
            self.picture(row,meta,self.review_images,'−' if action=='Entfernen' else '+' if action=='Hinzufügen' else '≡')
            body=ttk.Frame(row,style='Card.TFrame');body.pack(side='left',fill='x',expand=True)
            ttk.Label(body,text=str(name)[:120],style='Card.TLabel',wraplength=390,font='PacksmithBold').pack(anchor='w')
            ttk.Label(body,text=f"{kind} · {action} · Vorgemerkt"+(' · '+str(meta['provider']) if meta.get('provider') else ''),style='Card.TLabel').pack(anchor='w')
            if meta.get('version'):ttk.Label(body,text=str(meta['version'])[:100],style='Card.TLabel').pack(anchor='w')
            if meta.get('description'):ttk.Label(body,text=str(meta['description'])[:150],style='Card.TLabel',wraplength=430).pack(anchor='w')
            if c.group:ttk.Label(body,text='Zusammengehöriger Vorgang',style='Card.TLabel').pack(anchor='w')
            self.btn(row,'Details',lambda p=path:self.safe(lambda:self.change_dialog(p))).pack(side='right',padx=3)
            self.btn(row,'×',lambda p=path:self.discard_paths([p])).pack(side='right',padx=3)
            self.btn(row,'✓',lambda p=path:self.apply_paths([p])).pack(side='right',padx=3)
            if hasattr(self.review_cards,'_attach_wheel'):
                for widget in (row,body,*body.winfo_children()):self.review_cards._attach_wheel(widget)
        self.render_chat_actions()
    def mark_change(self,path):
        if self.busy or not self.ws:return
        group=self.ws.expanded_selection([path])
        if group<=self.marked:self.marked-=group
        else:self.marked|=group
        self.review()
    def mark_all(self):
        if self.ws and not self.busy:self.marked=set(self.ws.pending);self.review()
    def unmark_all(self):
        if not self.busy:self.marked.clear();self.review()
    def discard_paths(self,paths):
        if self.busy:return
        def f():
            w=self.require(); selected=w.expanded_selection(paths)
            if not selected:return
            if messagebox.askyesno('Verwerfen',f'{len(selected)} vorgemerkte Dateiänderungen verwerfen?',parent=self):
                w.discard_selected(selected);self.offered=None;self.review()
        self.safe(f)
    def discard_selected(self):self.discard_paths(self.marked)
    def discard(self):
        if self.ws:self.discard_paths(list(self.ws.pending))
    def drop_change(self):self.discard_selected()
    def change_dialog(self,path):
        c=self.require().pending[path];name,kind,action,meta=self.change_info(c)
        self.details_window(name,f'{kind} · {action}\n{path}\n{c.reason}\n\n'+self.ws.change_details(path),meta)
    def details_window(self,title,content,meta=None):
        d=tk.Toplevel(self,bg=self.bg);d.title(str(title)[:100]);d.geometry('780x520');d.transient(self)
        frame=ttk.Frame(d,padding=14);frame.pack(fill='both',expand=True)
        self.section(frame,str(title)[:120])
        t=self.text(frame,readonly=True);self.settext(t,self.clean(content));chat_format.readonly(t);design.native_theme(self,d)
        if meta:
            for label,url in [('Mod-Seite',meta.get('url')),*[(f'Bild {i+1}',u) for i,u in enumerate(meta.get('gallery') or [])][:8]]:
                if self.public_media_url(url):self.btn(d,label,lambda v=url:webbrowser.open(v),lock=False).pack(side='left',padx=4,pady=5)
    @staticmethod
    def public_media_url(url):
        if not isinstance(url,str):return False
        u=urllib.parse.urlsplit(url)
        return u.scheme=='https' and u.netloc in {'modrinth.com','www.modrinth.com','curseforge.com','www.curseforge.com','cdn.modrinth.com','media.forgecdn.net','mediafilez.forgecdn.net'}
    def snapshot(self):
        return tuple(sorted((p,c.before,digest(c.data),c.group) for p,c in self.ws.pending.items())) if self.ws else ()
    def apply_selected(self):self.apply_paths(self.marked)
    def apply_changes(self):self.apply_paths(None)
    def apply_paths(self,paths=None,approved=None):
        if self.busy:return
        def f():
            w=self.require()
            selected=set(w.pending) if paths is None else w.expanded_selection(paths)
            if not selected:raise ValueError('Keine Änderungen ausgewählt.')
            if self.proc and self.proc.poll() is None:raise ValueError('Der gestartete Launcher-Prozess läuft noch. Vor Änderungen schließen.')
            if approved is not None and approved!=self.snapshot():raise ValueError('Vorschau hat sich geändert. Bitte erneut prüfen.')
            if approved is not None or messagebox.askyesno('Dateien ändern',f'{len(selected)} Dateien ändern? Minecraft und Launcher müssen geschlossen sein. Mods und Skripte können ausführbaren Code enthalten.',parent=self):
                self.offered=None
                self.task('Backup und Änderungen…',lambda:w.apply(selected),lambda n:(self.status.set('Gesichert: '+n),self.history(),self.refresh()))
        self.safe(f)
    def history(self):
        if self.busy or self.nb.select()!=str(self.history_tab):return
        self.clear_cards(self.history_cards);self.history_images=[];self.history_canvas.configure(bg=self.bg)
        self.hist=self.ws.history() if self.ws else []
        if not self.hist:self.label(self.history_cards,'Noch keine angewendeten Änderungen.','Muted.TLabel').pack(anchor='w',pady=16)
        for name,status in self.hist:
            m=read_json(self.ws.backups/name/'manifest.json',{}) or {};changes=m.get('changes',[]);card=self.card(self.history_cards)
            row=ttk.Frame(card,style='Card.TFrame');row.pack(fill='x')
            meta=(changes[0].get('meta') or {}) if changes else {}
            self.picture(row,meta,self.history_images,'✓' if status=='applied' else '↶')
            body=ttk.Frame(row,style='Card.TFrame');body.pack(side='left',fill='x',expand=True)
            title=', '.join(dict.fromkeys(str((c.get('meta') or {}).get('name') or Path(c.get('path','')).name) for c in changes)) or 'Backup'
            ttk.Label(body,text=title[:150],style='Card.TLabel',wraplength=440,font=('TkDefaultFont',11,'bold')).pack(anchor='w')
            when=name[:8];clock=name[9:15]
            if len(when)==8 and len(clock)==6:when=f'{when[6:8]}.{when[4:6]}.{when[:4]} · {clock[:2]}:{clock[2:4]}'
            status_text={'applied':'Angewendet','restored':'Rückgängig gemacht','rolled_back':'Fehler – zurückgesetzt','prepared':'Wiederherstellung möglich'}.get(status,status)
            ttk.Label(body,text=f'{when} · {status_text} · {len(changes)} Dateien',style='Card.TLabel').pack(anchor='w')
            self.btn(row,'Details',lambda n=name:self.safe(lambda:self.history_details(n))).pack(side='right',padx=4)
            if status in ('applied','prepared'):self.btn(row,'↶ Rückgängig',lambda n=name:self.restore(n)).pack(side='right',padx=4)
    def history_details(self,name):
        m=read_json(self.require().backups/name/'manifest.json',{}) or {}
        lines=[]
        for c in m.get('changes',[]):
            meta=c.get('meta') or {};action=meta.get('action') or ('Entfernt' if c.get('after') is None else 'Hinzugefügt' if c.get('before') is None else 'Bearbeitet')
            lines.append(f"{action} · {meta.get('name') or Path(c['path']).name}\n{c['path']}\n{c.get('reason','')}")
        self.details_window('Änderungsdetails','\n\n'.join(lines))
    def backup_folder(self):
        def f():
            p=self.require().backups;p.mkdir(parents=True,exist_ok=True); os.startfile(p) if sys.platform=='win32' else subprocess.Popen(['open' if sys.platform=='darwin' else 'xdg-open',str(p)])
        self.safe(f)
    def restore(self,name=None):
        if self.busy or not name:return
        def f():
            w=self.require()
            if self.proc and self.proc.poll() is None:raise ValueError('Minecraft zuerst schließen.')
            if messagebox.askyesno('Rückgängig','Minecraft und Launcher schließen. Diesen Vorgang zurücksetzen?',parent=self):self.task('Backup wird wiederhergestellt…',lambda:w.restore(name),lambda v:(self.history(),self.refresh()))
        self.safe(f)
    def copy(self,t):self.clipboard_clear(); self.clipboard_append(t); self.status.set('Kopiert.')
    def new_chat(self):
        self.safe(self._new_chat)
    def _new_chat(self):
        self.require();
        if not self.chats:raise ValueError('Chatverlauf nicht verfügbar.')
        if self.busy:return
        self.chat_session_id=None;self.chat_limit=16;self.reset_work_panel();self.attach_paths=[];self.render_attachments();self.force_follow=True;self.chats.new(); self.assistant=None; self.offered=None; self.chat_media=[]; self.render_chat(); self.render_chat_actions();self.refresh_sidebar()
    def load_chats(self):
        try: self.chats=Chats(self.ws.root);self.chat_media=next((m.get('media',[]) for m in reversed(self.chats.messages()) if m.get('role')=='assistant'),[]); self.render_chat();self.refresh_sidebar()
        except Exception as e:
            self.chats=None; self.settext(self.chat,'Chatverlauf konnte nicht geladen werden. Die Originaldaten bleiben erhalten.'); messagebox.showerror('Chatverlauf',str(e),parent=self)
    def copy_last(self):
        if self.chats:
            answer=next((m['content'] for m in reversed(self.chats.messages()) if m.get('role')=='assistant'),None)
            if answer is not None:self.copy(answer)
    def older_chat(self):
        if self.busy or not self.chats:return
        self.chat_limit=max(self.chat_limit,len(self.chats.messages())-self.chat_first)+16;self.force_follow=False;self.chat_session_id=None;self.render_chat()
        self.chat.yview_moveto(0)
    def jump_to_end(self):
        self.chat.see('end')
    def chat_resized(self,event):
        if abs(event.width-self.chat_layout_width)<60:return
        if self.chat_resize_timer is not None:self.after_cancel(self.chat_resize_timer)
        self.chat_resize_timer=self.after(200,self.reflow_chat)
    def reflow_chat(self):
        self.chat_resize_timer=None
        if self.busy or not self.chats or self.chat.tag_ranges('sel'):return
        if self.chat.yview()[1]<.998 and self.chat.winfo_width()>=self.chat_layout_width:return
        if abs(self.chat.winfo_width()-self.chat_layout_width)>=60:self.render_chat()
    def chat_menu(self,event):
        index=self.chat.index('@%d,%d'%(event.x,event.y))
        menu=tk.Menu(self,tearoff=False,bg=self.panel,fg=self.fg,activebackground=self.sel,activeforeground=self.fg)
        if self.chat.tag_ranges('sel'):menu.add_command(label='Auswahl kopieren',command=lambda:self.copy(self.chat.get('sel.first','sel.last')))
        for kind,label in [('table','Tabelle kopieren'),('code','Code kopieren'),('message','Nachricht kopieren')]:
            region=next((r for r in reversed(self.copy_regions) if r[0]==kind and self.chat.compare(r[1],'<=',index) and self.chat.compare(index,'<',r[2])),None)
            if region:menu.add_command(label=label,command=lambda v=region[3]:self.copy(v))
        menu.add_command(label='Letzte Antwort kopieren',command=self.copy_last)
        menu.add_command(label='Ans Ende',command=self.jump_to_end)
        try:menu.tk_popup(event.x_root,event.y_root)
        finally:menu.grab_release();menu.destroy()
        return 'break'
    def render_chat(self):
        messages=self.chats.messages() if self.chats else []
        ident=self.chats.data['active'] if self.chats else None
        follow=self.force_follow or self.chat.yview()[1]>=.998
        self.force_follow=False
        anchor=self.chat.index('@0,0')
        first=max(0,len(messages)-self.chat_limit)
        # Keep the viewport on incremental arrivals, but not after a bulk
        # history load. Tk may report a stale yview immediately after reflow.
        growth=len(messages)-self.chat_rendered_count
        if not follow and ident is not None and ident==self.chat_session_id and 0<=growth<=1:
            first=min(first,self.chat_first)
        width_now=self.chat.winfo_width()
        render_key=(ident,first,width_now,self.theme.get(),self.font_size,self.font_family.get(),self.font_weight.get(),self.simple_ui.get())
        page=messages[first:]
        incremental=(self.chat_render_key==render_key and self.chat_rendered_messages and len(page)>=len(self.chat_rendered_messages) and page[:len(self.chat_rendered_messages)]==self.chat_rendered_messages and self.chat_content_end is not None)
        if incremental:
            self.chat.configure(state='normal')
            self.chat.delete(self.chat_content_end,'end-1c')
            for m in page[len(self.chat_rendered_messages):]:self.append_chat_message(m)
            self.chat_content_end=self.chat.index('end-1c');self.chat_rendered_messages=list(page);self.chat_rendered_count=len(messages);self.live_started=False;self.live_value=''
            self.chat.tag_raise('sel');self.chat.configure(state='disabled')
            if follow:self.chat.see('end')
            else:self.chat.yview(anchor)
            return
        self.chat_render_key=render_key;self.chat_session_id=ident;self.chat_first=first;self.chat_rendered_count=len(messages)
        self.chat_layout_width=width_now
        # Text remains one native widget. Rebuild only the visible page.
        for widget in self.chat_tables+self.chat_widgets:
            if widget.winfo_exists():widget.destroy()
        self.chat_tables=[];self.chat_widgets=[];self.copy_regions=[]
        self.chat.configure(state='normal');self.chat.delete('1.0','end')
        self.bubble_images.clear();self.bubble_count=0;self.chat._media_refs=[];self.chat._visual_refs=[]
        for tag in self.table_tags:self.chat.tag_delete(tag)
        self.table_tags=[];self.live_started=False;self.live_value=''
        width=max(360,self.chat_layout_width if self.chat_layout_width>120 else 600)
        left=max(30,min(260,int(width*.23)))
        self.chat.tag_configure('user_fallback',lmargin1=left,lmargin2=left)
        if hasattr(self,'older_button'):
            self.older_button.configure(text=f'Ältere Nachrichten ({first})' if first else 'Ältere Nachrichten')
            self.older_button.state(['!disabled'] if first and not self.busy else ['disabled'])
        if not messages:
            self.chat.insert('end','Make it yours.\n','welcome');self.chat.insert('end','Was möchtest du an deinem Modpack verändern?\n','welcome_sub')
        for m in page:self.append_chat_message(m)
        self.chat_rendered_messages=list(page);self.chat_content_end=self.chat.index('end-1c')
        self.chat.tag_raise('sel');self.chat.configure(state='disabled')
        if follow:self.chat.see('end')
        else:self.chat.yview(anchor)
        if hasattr(self,'quick'):
            if messages:self.quick.pack_forget()
            elif not self.quick.winfo_manager():self.quick.pack(fill='x',pady=(8,0),before=self.composer_shell)
    def append_chat_message(self,m):
        start=self.chat.index('end-1c')
        self.chat.insert('end','Du\n' if m['role']=='user' else 'Packsmith\n','user_name' if m['role']=='user' else 'assistant_name')
        if m['role']=='user':chat_format.render_user(self.chat,m['content'],self)
        else:
            chat_format.render(self.chat,m['content'],self)
            shown=set(knowledge.answer_images(m['content']))
            for meta in m.get('media',[])[:6]:
                if not isinstance(meta,dict):continue
                for url in knowledge.media_images(meta)[:2]:
                    if url not in shown and self.inline_chat_image(self.chat,url,str(meta.get('name') or 'Mod')):shown.add(url)
            self.chat.insert('end','\n','md_space')
        self.copy_regions.append(('message',start,self.chat.index('end-1c'),m['content']))
    def show_live(self,value):
        if not isinstance(value,str) or (not value and not self.live_started):return
        follow=self.chat.yview()[1]>=.998;anchor=self.chat.index('@0,0')
        self.chat.configure(state='normal')
        if not self.live_started:
            self.chat.insert('end','Packsmith\n','assistant_name');self.chat.mark_set('live_start','end-1c');self.chat.mark_gravity('live_start','left');self.live_started=True
        if value.startswith(self.live_value):
            self.chat.insert('end',value[len(self.live_value):],'live')
        else:
            self.chat.delete('live_start','end-1c');self.chat.insert('end',value,'live')
        self.live_value=value;self.chat.configure(state='disabled')
        if follow:self.chat.see('end')
        # Appending at the end cannot change earlier lines. Do not reposition
        # the viewport while the user is reading older content.
    def toggle_sidebar(self):
        self.sidebar_open=not self.sidebar_open
        if self.sidebar_open:self.chat_sidebar.pack(side='left',fill='y',before=self.chat_main);self.refresh_sidebar()
        else:self.chat_sidebar.pack_forget()
    def refresh_sidebar(self):
        if not hasattr(self,'sidebar_tree'):return
        self.sidebar_items=self.chats.choices() if self.chats else []
        if not self.sidebar_open:return
        self.filltree(self.sidebar_tree,[(title,) for _,title in self.sidebar_items])
        if self.chats:
            for i,(ident,_) in enumerate(self.sidebar_items):
                if ident==self.chats.data['active']:self.sidebar_tree.selection_set(str(i))
    def sidebar_id(self):
        return self.sidebar_items[self.selected_index(self.sidebar_tree)][0]
    def sidebar_select(self):
        if not self.busy:self.safe(lambda:self.select_chat(self.sidebar_id()))
    def rename_chat(self):
        if self.busy or not self.chats:return
        from tkinter.simpledialog import askstring
        def f():
            ident=self.sidebar_id();name=askstring('Chat umbenennen','Neuer Name:',parent=self)
            if name:self.chats.rename(ident,name);self.refresh_sidebar()
        self.safe(f)
    def delete_sidebar_chat(self):
        if self.busy or not self.chats:return
        def f():
            ident=self.sidebar_id()
            if messagebox.askyesno('Chat löschen','Diesen Chat dauerhaft löschen?',parent=self):
                self.chats.delete(ident);self.select_chat(self.chats.data['active'])
        self.safe(f)
    def setup_drop(self):
        if os.name=='nt' and '--enable-experimental-drop' in sys.argv:
            try:self.drop_target=attachments.WindowsDrop(self,lambda paths:self.events.put(('drop',None,paths)))
            except (OSError,AttributeError,TypeError):pass
    def add_attachments(self):
        if self.busy:return
        names=filedialog.askopenfilenames(title='Dateien anhängen',parent=self)
        if names:self.safe(lambda:self.accept_attachments(names))
    def accept_attachments(self,paths):
        if self.busy:return
        new=list(dict.fromkeys([*self.attach_paths,*map(str,paths)]))
        if len(new)>4:raise ValueError('Maximal vier Anhänge.')
        if any(Path(p).suffix.lower() not in attachments.TEXT|attachments.IMAGES.keys() for p in new):raise ValueError('Nur unterstützte Textdateien und PNG/JPEG/WebP anhängen.')
        self.attach_paths=new;self.render_attachments();self.nb.select(self.chat_tab)
    def render_attachments(self):
        if not hasattr(self,'attach_row'):return
        self.clear_cards(self.attach_row)
        for p in self.attach_paths:
            self.btn(self.attach_row,Path(p).name[:27]+' ×',lambda v=p:self.remove_attachment(v)).pack(side='left',padx=3,pady=3)
    def remove_attachment(self,p):
        if not self.busy:
            self.attach_paths.remove(p);self.render_attachments()
    def resize_prompt(self,e=None):
        if not self.prompt.edit_modified():return
        self.prompt.edit_modified(False)
        content=self.prompt.get('1.0','end-1c');cols=max(25,self.prompt.winfo_width()//max(5,font.nametofont('TkDefaultFont').measure('0')))
        n=sum(max(1,(len(line)+cols-1)//cols) for line in content.split('\n'));self.prompt.configure(height=max(2,min(8,n)))
    def retry_last(self):
        if self.busy or not self.chats:return
        if self.ws and self.ws.pending:
            messagebox.showinfo('Erneut','Bitte zuerst vorgemerkte Änderungen prüfen oder verwerfen.',parent=self);return
        prompt=next((m['content'] for m in reversed(self.chats.messages()) if m.get('role')=='user'),None)
        if not prompt:return
        if self.prompt.get('1.0','end-1c').strip() or self.attach_paths:
            messagebox.showinfo('Erneut','Bitte zuerst den aktuellen Entwurf senden oder entfernen.',parent=self);return
        if not messagebox.askyesno('Erneut generieren','Eine neue KI-Anfrage senden? Sie verbraucht Kontingent. Anhänge müssen erneut gewählt werden.',parent=self):return
        self.prompt.insert('1.0',prompt.split('\n\n[Anhänge: ',1)[0]);self.send()
    def begin_work(self):
        follow=self.chat.yview()[1]>=.998
        self.work_started=time.monotonic();self.work_steps=[];self.work_elapsed.set('00:00');self.stop_button.pack(side='right',padx=5);self.update_work('Aufgabe wird analysiert',None,None)
        if follow:self.chat.see('end')
    def update_work(self,label,current,total):
        self.status.set(label);self.work_label.set(label)
        entry=(label,current,total)
        if self.work_steps and self.work_steps[-1][0]==label:self.work_steps[-1]=entry
        else:self.work_steps.append(entry);self.work_steps=self.work_steps[-100:]
        self.step_bar.stop()
        if total is not None and total>0 and current is not None:
            n=max(0,min(100,round(current/total*100)));self.step_bar.configure(mode='determinate',value=n);self.work_percent.set(f'{n} %')
        else:self.step_bar.configure(mode='indeterminate',value=0);self.step_bar.start(12);self.work_percent.set('—')
    def stop_chat(self):
        if self.job_cancel is not None and not self.job_cancel.is_set():
            self.job_cancel.set();self.stop_button.state(['disabled']);self.status.set('Auftrag wird gestoppt…');self.work_label.set('Warte auf Abschluss des laufenden Netzwerk- oder Dateischritts…')
    def finish_work(self,cancelled,failed=False):
        self.step_bar.stop();self.work_panel.pack_forget();self.stop_button.pack_forget();self.stop_button.state(['!disabled']);self.job_cancel=None;self.job_pending=None
        seconds=int(time.monotonic()-self.work_started);self.work_elapsed.set(f'{seconds//60:02d}:{seconds%60:02d}')
        if cancelled or failed:
            self.work_label.set('Auftrag gestoppt' if cancelled else 'Auftrag fehlgeschlagen');self.step_bar.configure(mode='determinate',value=0);self.work_percent.set('—')
        else:
            self.work_label.set('Auftrag beendet');self.step_bar.configure(mode='determinate',value=100);self.work_percent.set('100 %')
        if cancelled:self.offered=None;self.chat_media=[]
    def reset_work_panel(self):
        if hasattr(self,'work_panel'):self.work_panel.pack_forget()

    def chat_history(self):
        if self.busy:return
        def f():
            self.require()
            if not self.chats:raise ValueError('Chatverlauf nicht verfügbar.')
            d=tk.Toplevel(self,bg=self.bg);d.title('Chats');d.geometry('730x460');d.transient(self);d.grab_set()
            frame=ttk.Frame(d,padding=14);frame.pack(fill='both',expand=True)
            t=self.tree(frame,['Gespeicherte Chats'],[600])
            items=self.chats.choices();self.filltree(t,[(name,) for _,name in items]);t.selection_set('0')
            def chosen():
                return items[self.selected_index(t)][0]
            def open_chat():
                ident=chosen();d.destroy();self.select_chat(ident)
            def delete_chat():
                ident=chosen()
                if messagebox.askyesno('Chat löschen','Diesen Chat dauerhaft löschen? Modpacks und Backups bleiben erhalten.',parent=d):
                    self.chats.delete(ident);self.select_chat(self.chats.data['active']);d.destroy()
            r=self.row(frame);ttk.Button(r,text='🗑 Löschen',command=lambda:self.safe(delete_chat)).pack(side='left');ttk.Button(r,text='Öffnen',command=lambda:self.safe(open_chat)).pack(side='right');t.bind('<Double-1>',lambda e:self.safe(open_chat));d.bind('<Escape>',lambda e:d.destroy())
        self.safe(f)
    def select_chat(self,id):
        if self.busy:return
        self.require(); self.chat_session_id=None;self.chat_limit=16;self.reset_work_panel();self.force_follow=True;self.attach_paths=[];self.render_attachments();self.chats.select(id); self.assistant=None; self.offered=None; self.chat_media=next((m.get('media',[]) for m in reversed(self.chats.messages()) if m.get('role')=='assistant'),[]); self.render_chat(); self.render_chat_actions();self.refresh_sidebar()
    def got_answer(self,answer):
        self.chat_media=list(getattr(self.assistant,'media',[]))[-8:]
        self.chats.append('assistant',self.clean(answer),self.chat_media)
        snapshot=self.snapshot();before=set(getattr(self,'before_request',()))
        self.offered=snapshot if snapshot and snapshot!=getattr(self,'before_request',()) else None
        self.offer_paths={x[0] for x in snapshot if x not in before}
        self.render_chat();self.refresh_sidebar()
    def render_chat_actions(self):
        if not hasattr(self,'chat_actions') or self.busy:return
        self.clear_cards(self.chat_actions);self.chat_images=[]
        if self.offered and self.offered==self.snapshot():
            paths=getattr(self,'offer_paths',None)
            count=len(self.ws.expanded_selection(paths)) if paths else len(self.offered)
            self.label(self.chat_actions,f'{count} vorgemerkte Dateiänderungen anwenden? Minecraft und Launcher vorher schließen.','Muted.TLabel').pack(anchor='w')
            row=ttk.Frame(self.chat_actions);row.pack(fill='x',pady=4)
            self.btn(row,'Ja, anwenden & sichern',lambda snap=self.offered,paths=paths:self.apply_paths(paths=paths,approved=snap),True).pack(side='left')
            self.btn(row,'Erst überprüfen',lambda:self.nb.select(self.review_tab)).pack(side='left',padx=7)

    def send(self):
        if self.busy:return
        def f():
            w=self.require(); p=self.prompt.get('1.0','end-1c').strip()
            if not p and not self.attach_paths:return
            if not p:p='Analysiere die angehängten Dateien.'
            if self.clean(p)!=p:raise ValueError('Nachricht enthält möglicherweise Zugangsdaten. Entferne sie zuerst.')
            if not self.session.ready:
                self.nb.select(self.settings_tab)
                raise ValueError('Bitte unter Einstellungen → KI & Quellen mit ChatGPT anmelden und die Credit-Sperre bestätigen.')
            model=self.model.get().strip(); c=None
            try:c=self.catalog()
            except ValueError:pass
            if not model:raise ValueError('Bitte ein ChatGPT-Modell auswählen.')
            if not self.chats:raise ValueError('Chatverlauf nicht verfügbar.')
            payload=[]
            if self.attach_paths:
                if not messagebox.askyesno('Anhänge senden','Diese ausgewählten Dateien werden an ChatGPT übertragen. Bilder können private Inhalte enthalten. Fortfahren?',parent=self):return
                payload=attachments.prepare(self.attach_paths,self.clean)
            self.ensure_share()
            self.before_request=self.snapshot();self.offered=None;self.chat_media=[];self.render_chat_actions()
            a=Assistant(w,c,self.session,model,self.share.get());self.assistant=a;a.web=self.web_enabled.get()
            a.history=self.chats.context();display=p+('\n\n[Anhänge: '+', '.join(self.clean(Path(v).name) for v in self.attach_paths)+']' if payload else '')
            self.chats.append('user',display);self.attach_paths=[];self.render_attachments();self.prompt.delete('1.0','end');self.render_chat();self.refresh_sidebar()
            self.job_cancel=CancelToken();cancel=self.job_cancel;self.job_pending=copy.deepcopy(w.pending);self.begin_work()
            self.task('ChatGPT antwortet…',lambda:a.ask(p,cancel=cancel,on_text=lambda v:self.events.put(('live',None,v)),on_step=lambda *v:self.events.put(('step',None,v)),attachments=payload),self.got_answer)
        self.safe(f)
    def models(self):
        if self.busy:return
        def done(items):
            self.account_status.set(self.session.label())
            if not self.model.get() or self.model.get() not in {i[0] for i in items}:self.model.set(items[0][0]);self.save()
            self.choose_dialog('ChatGPT-Modell auswählen',items,lambda x:(self.model.set(x),self.save()))
        self.task('ChatGPT-Modelle werden geladen…',self.session.models,done)
    def open_recovery(self):
        if self.busy:return
        from . import recovery
        target=recovery.install_copy()
        subprocess.Popen([recovery.windowless_python(),str(target),str(Path(__file__).resolve().parents[1])],cwd=target.parent,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    def update_dialog(self):
        if self.busy:return
        d=tk.Toplevel(self,bg=self.bg); d.title('Packsmith · Updates'); d.transient(self); d.grab_set(); d.resizable(True,False)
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
        ttk.Button(f,text='Packsmith Recovery öffnen',command=lambda:(d.destroy(),self.safe(self.open_recovery))).pack(anchor='w',pady=(10,0))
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
        if not messagebox.askyesno('Lokales Update','Nur offizielle ZIP-Dateien mit der zugehörigen .zip.sha256-Datei installieren. Beide Dateien müssen nebeneinander liegen. Fortfahren?',parent=self):return
        def load():
            from . import recovery
            data=recovery.offline(p); v,_=updater.unpack(data,__version__); return v,data
        self.task('Update-Datei wird geprüft…',load,lambda result:self.prepare_update(*result))
    def prepare_update(self,v,data):
        updater.unpack(data,__version__,v)
        if self.ws and self.ws.pending:raise ValueError('Bitte zuerst vorgemerkte Modpack-Änderungen anwenden oder verwerfen.')
        if self.prompt.get('1.0','end-1c').strip():raise ValueError('Bitte zuerst die ungesendete Chatnachricht senden oder entfernen.')
        if not messagebox.askyesno('Update installieren',f'Version {v} installieren? Bitte alle anderen Packsmith-Fenster schließen. Dieses Fenster wird geschlossen und automatisch neu gestartet.\n\nDeine gespeicherten Chats, Einstellungen und Modpacks bleiben erhalten. Deine geschützte ChatGPT-Anmeldung und gespeicherten CurseForge-Schlüssel bleiben erhalten.',parent=self):return
        self.save()
        if self.chats:self.chats.save()
        updater.handoff(Path(__file__).resolve().parents[1],data,__version__,v); self.updating=True; self.destroy()
    def destroy(self):
        if hasattr(self,'progress'):self.progress.stop()
        if getattr(self,'drop_target',None) is not None:
            self.drop_target.close()
        for ident in self.tk.call('after','info'):
            try:self.after_cancel(ident)
            except tk.TclError:pass
        super().destroy()
    def close(self):
        if self.busy:messagebox.showinfo('Packsmith','Ein Vorgang läuft noch.'); return
        if self.ws and self.ws.pending and not messagebox.askyesno('Beenden','Vorgemerkte Änderungen verwerfen?'):return
        if self.safe(lambda:(self.prism_save_draft(),self.save(),True)):
            self.destroy()

if __name__=='__main__':App().mainloop()
