"""Packsmith design tokens and scalable rounded Tk/ttk surfaces."""
import tkinter as tk
from tkinter import ttk
import math

THEMES={
    'Ivory':('#e9dfce','#fcf9f1','#202b24','#465146','#d3b88f','#c0d0b1','#cbbda6','#26392b',False),
    'Midnight':('#1c222c','#272f3b','#edf1f7','#bdc8d8','#a7bce0','#435673','#455268','#172333',True),
    'Clay':('#eaddd4','#fff5ed','#392a29','#69534e','#d7a38c','#e9c2ad','#ceb4a7','#382923',False),
    'Glacier':('#dce7eb','#f6fbfd','#233842','#4d6571','#a3c4d2','#bdd9e4','#adc1ca','#20353d',False),
    'Lavender':('#e5deed','#faf7fd','#352e43','#62566f','#c3addc','#d7c8e8','#c6b8d2','#30253e',False),
    'Obsidian':('#161419','#211e27','#eeeaf2','#c0b7cd','#c1a8ef','#493b60','#51485e','#22182f',True),
    'Deep Ocean':('#10232a','#19343d','#e3f4f3','#a9c8ce','#80d1c6','#305961','#3b616a','#102e34',True),
}
def normalize(name):
    return 'Midnight' if name=='Forest' else name if name in THEMES else 'Ivory'
def blend(a,b,t):
    return '#'+''.join(f'{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02x}' for i in (1,3,5))
def rounded_image(master,fill,r=12,edge=None,outer=None):
    """Opaque corner pixels prevent ttk's rectangular background bleeding through."""
    n=2*r+5;im=tk.PhotoImage(master=master,width=n,height=n)
    if outer:im.put(outer,to=(0,0,n,n))
    for y in range(n):
        dy=max(r-y-.5,0,y+.5-(n-r))
        inset=r-math.sqrt(max(0,r*r-dy*dy))
        x=int(inset+.5)
        im.put(edge or fill,to=(x,y,n-x,y+1))
        if edge and 0<y<n-1 and n-2*x>2:im.put(fill,to=(x+1,y,n-x-1,y+1))
    return im

BUTTON_STYLES=('TButton','Accent.TButton','Nav.TButton','Selected.Nav.TButton','Card.TButton','Card.Accent.TButton','Studio.Nav.TButton','Selected.Studio.Nav.TButton','Create.Nav.TButton','Selected.Create.Nav.TButton','Update.TButton')

def primary_styles(app):
    # Theme-derived soft fills with readable theme foreground, no fixed light text.
    return [
        ('Studio.Nav.TButton',blend(app.panel,app.sel,.55),app.panel,app.fg),
        ('Selected.Studio.Nav.TButton',app.sel,app.panel,app.fg),
        ('Create.Nav.TButton',blend(app.panel,app.accent,.35),app.panel,app.fg),
        ('Selected.Create.Nav.TButton',blend(app.panel,app.accent,.65),app.panel,app.fg),
        ('Update.TButton',blend(app.panel,app.sel,.65),app.bg,app.fg),
    ]

def nav_icon(app,kind):
    """Small transparent native pixel icons; no external assets or icon fonts."""
    marks={
        'packs':[(2,4,6,9),(8,4,13,9),(5,10,10,14)],
        'create':[(7,2,9,14),(2,7,14,9)],
        'settings':[(2,7,14,9),(7,2,9,14),(4,4,12,12)],
        'chat':[(2,3,14,12),(4,12,7,15)],
        'mods':[(2,2,7,7),(9,2,14,7),(2,9,7,14),(9,9,14,14)],
        'review':[(3,2,13,14),(6,7,10,10)],
        'history':[(3,3,13,13),(7,5,9,9),(9,7,12,9)],
        'update':[(7,2,9,11),(4,7,7,9),(9,7,12,9),(3,12,13,14)],
    }
    im=tk.PhotoImage(master=app,width=18,height=18)
    for x1,y1,x2,y2 in marks[kind]:
        if kind in ('create','update'):im.put(app.fg,to=(x1+1,y1+1,x2+1,y2+1))
        else:
            for x,y in ((x1,y1),(x2-1,y1),(x1,y2-1),(x2-1,y2-1)):im.put(app.fg,to=(x+1,y+1,x+2,y+2))
            im.put(app.fg,to=(x1+1,y1+1,x2+1,y1+2));im.put(app.fg,to=(x1+1,y2,x2+1,y2+1))
            im.put(app.fg,to=(x1+1,y1+1,x1+2,y2+1));im.put(app.fg,to=(x2,y1+1,x2+1,y2+1))
    return im

def style_round(app):
    """Comfortable nine-slice buttons; no overlay widgets or custom event dispatch."""
    s=app.style
    if not hasattr(app,'round_assets'):app.round_assets={}
    assets=app.round_assets
    signature=(app.bg,app.panel,app.accent,app.sel,app.fg)
    changed=getattr(app,'round_signature',None)!=signature
    def surface(key,color,outer,edge=None,radius=14):
        if not changed and key in assets:return assets[key]
        fresh=rounded_image(app,color,radius,edge,outer)
        if key in assets:
            assets[key].blank()
            assets[key].tk.call(str(assets[key]),'copy',str(fresh))
        else:assets[key]=fresh
        return assets[key]
    card_button=blend(app.panel,app.bg,.70)
    for name,base,outer,fg in [
        ('TButton',app.panel,app.bg,app.fg),
        ('Accent.TButton',app.accent,app.bg,app.ink),
        ('Nav.TButton',app.panel,app.panel,app.fg),
        ('Selected.Nav.TButton',app.sel,app.panel,app.fg),
        ('Card.TButton',card_button,app.panel,app.fg),
        ('Card.Accent.TButton',app.accent,app.panel,app.ink),*primary_styles(app)]:
        key=name.replace('.','_')
        disabled=blend(outer,'#808080',.19);muted=blend(app.fg,disabled,.50)
        normal=surface(key+'normal',base,outer)
        active=surface(key+'active',app.sel,outer)
        off=surface(key+'off',disabled,outer)
        focus=surface(key+'focus',base,outer,app.fg)
        el='PacksmithV182.'+key+'.surface'
        if el not in s.element_names():
            # Image border controls scaling; separate padding controls button height.
            s.element_create(el,'image',normal,('disabled',off),('pressed',active),('focus',focus),('active',active),border=14,padding=(17,9),sticky='nsew')
        s.layout(name,[(el,{'sticky':'nsew','children':[('Button.label',{'sticky':'nsew'})]})])
        s.configure(name,foreground=fg,padding=0)
        s.map(name,foreground=[('disabled',muted),('active',app.fg)])
    # A single shared nine-slice surface for scrollable cards, not nested canvases.
    normal=surface('scroll_card',app.panel,app.bg,radius=12)
    el='PacksmithV184.card.surface'
    if el not in s.element_names():s.element_create(el,'image',normal,border=12,padding=0,sticky='nsew')
    s.layout('ScrollCard.TFrame',[(el,{'sticky':'nsew'})])
    app.round_signature=signature

class CardViewport(ttk.Frame):
    """Native clipped viewport. Move one child frame, never canvas window items."""
    def __init__(self,parent):
        super().__init__(parent)
        self.offset=0;self.total=1;self.extent=1;self.layout_job=None
        self.requested_fraction=None;self.inner_size=None;self.last_thumb=None
        self.scheduler=self._root();self.disposed=False
        self.scroll=ttk.Scrollbar(parent,orient='vertical',command=self.yview)
        self.scroll._card_viewport=self
        self.scroll.pack(side='right',fill='y');self.pack(side='left',fill='both',expand=True)
        self.inner=ttk.Frame(self)
        self.inner.place(x=0,y=0,relwidth=1)
        self.bind('<Configure>',self.request_layout,add='+')
        self.inner.bind('<Configure>',self.content_configured,add='+')
        top=self.winfo_toplevel()
        if not getattr(top,'_card_wheel_router',False):
            top._card_wheel_router=True
            for sequence in ('<MouseWheel>','<Button-4>','<Button-5>'):
                top.bind(sequence,CardViewport.route_wheel,add='+')
        self.request_layout()

    @staticmethod
    def owner(widget):
        while widget is not None:
            # Leave native independently scrolling controls alone.
            if isinstance(widget,(tk.Text,tk.Listbox,ttk.Treeview,ttk.Combobox)):return None
            if isinstance(widget,CardViewport):return widget
            if getattr(widget,'_card_viewport',None) is not None:return widget._card_viewport
            widget=getattr(widget,'master',None)
        return None

    @staticmethod
    def route_wheel(event):
        widget=event.widget
        view=CardViewport.owner(widget)
        if view is None:
            # Some Windows wheel events go to the focused control instead of the hovered one.
            try:
                hovered=widget.winfo_containing(event.x_root,event.y_root)
                if hovered is not None and hovered.winfo_toplevel()==widget.winfo_toplevel():
                    view=CardViewport.owner(hovered)
            except tk.TclError:return
        if view is None or not view.winfo_ismapped():return
        num=getattr(event,'num',None)
        if num in (4,5):pixels=-48 if num==4 else 48
        else:
            delta=getattr(event,'delta',0)
            if not delta:return
            multiplier=12 if view.tk.call('tk','windowingsystem')=='aqua' else 48/120
            pixels=-int(math.copysign(max(1,round(abs(delta)*multiplier)),delta))
        view.move_pixels(pixels)
        return 'break'

    def content_configured(self,event):
        size=(event.width,event.height)
        if size!=self.inner_size:self.inner_size=size;self.request_layout()

    def request_layout(self,event=None):
        # App.destroy cancels root-owned callbacks. Register here on the same
        # owner so Tcl command bookkeeping is not split across widgets.
        if not self.disposed and self.layout_job is None:self.layout_job=self.scheduler.after_idle(self.sync_layout)

    def sync_layout(self):
        self.layout_job=None
        if self.disposed:return
        self.extent=max(1,self.winfo_height())
        content=self.inner.winfo_reqheight() if self.inner.winfo_children() else 0
        self.total=max(self.extent,content)
        fraction=self.requested_fraction
        if not content:self.requested_fraction=None
        self.set_offset(round(fraction*self.total) if fraction is not None else self.offset)

    def set_offset(self,offset):
        target=max(0,min(self.total-self.extent,int(offset)))
        if target!=self.offset:
            self.offset=target;self.inner.place_configure(y=-target)
        thumb=self.yview()
        if thumb!=self.last_thumb:self.last_thumb=thumb;self.scroll.set(*thumb)

    def move_pixels(self,pixels):
        self.requested_fraction=None;self.set_offset(self.offset+pixels)

    def yview(self,*args):
        if not args:return (self.offset/self.total,min(1.0,(self.offset+self.extent)/self.total))
        if args[0]=='moveto':self.yview_moveto(float(args[1]))
        elif args[0]=='scroll':self.yview_scroll(int(args[1]),args[2])

    def yview_moveto(self,fraction):
        fraction=max(0.0,min(1.0,float(fraction)))
        self.requested_fraction=fraction
        self.set_offset(round(fraction*self.total))

    def yview_scroll(self,number,what):
        self.move_pixels(number*(max(1,int(self.extent*.9)) if what=='pages' else 48))

    def destroy(self):
        self.disposed=True
        if self.layout_job is not None:
            self.scheduler.after_cancel(self.layout_job);self.layout_job=None
        super().destroy()

class RoundedPanel(ttk.Frame):
    """Canvas backdrop, ordinary packed children; no embedded Text windows."""
    def __init__(self,parent,app,*,radius=24,padding=12,edge=True):
        super().__init__(parent)
        self.app=app;self.radius=radius;self.edge=edge
        self.back=tk.Canvas(self,bd=0,highlightthickness=0,takefocus=0)
        self.back.place(x=0,y=0,relwidth=1,relheight=1)
        self.body=ttk.Frame(self,style='Card.TFrame')
        self.body.pack(fill='both',expand=True,padx=padding,pady=padding)
        self.back.tk.call('lower',str(self.back))
        self.back.bind('<Configure>',self.redraw)
        self.redraw()
    def redraw(self,event=None):
        a=self.app;c=self.back
        w=c.winfo_width();h=c.winfo_height()
        c.configure(bg=a.bg);c.delete('surface')
        if w<2 or h<2:return
        r=min(self.radius,(w-2)//2,(h-2)//2)
        if a.simple_ui.get():r=0
        x1,y1,x2,y2=1,1,w-2,h-2
        outline=blend(a.bg,a.line,.65) if self.edge else a.panel
        if r>0:
            points=[]
            for cx,cy,start in ((x2-r,y1+r,-90),(x2-r,y2-r,0),(x1+r,y2-r,90),(x1+r,y1+r,180)):
                for j in range(13):
                    angle=math.radians(start+j*7.5)
                    points.extend((cx+r*math.cos(angle),cy+r*math.sin(angle)))
            c.create_polygon(points,fill=a.panel,outline=outline,tags='surface')
        else:c.create_rectangle(x1,y1,x2,y2,fill=a.panel,outline=outline,tags='surface')


class GrassLoader(tk.Canvas):
    """Small original isometric grass block, one timer and a fixed item set."""
    def __init__(self,parent,app):
        super().__init__(parent,width=68,height=42,bd=0,highlightthickness=0,takefocus=0,bg=app.bg)
        self.app=app;self.timer=None;self.frame=0;self.offset=0
        self.shadow=self.create_oval(21,29,47,33,fill=blend(app.bg,app.fg,.18),outline='')
        self.block=[]
        def poly(points,color):
            self.block.append(self.create_polygon(points,fill=color,outline=''))
        poly((34,6,47,13,34,20,21,13),'#8fb866')
        poly((21,13,34,20,34,31,21,24),'#8b6240')
        poly((34,20,47,13,47,24,34,31),'#64462f')
        poly((21,13,34,20,34,23,21,16),'#70a04c')
        poly((34,20,47,13,47,16,34,23),'#527d39')
        for x,y,col in [(28,12,'#b4d588'),(37,13,'#6c9b4d'),(25,20,'#b88c62'),(30,25,'#704d33'),(39,23,'#936b48'),(43,19,'#785337')]:
            self.block.append(self.create_rectangle(x,y,x+2,y+2,fill=col,outline=''))
        for item in self.block:self.move(item,0,6)
        self.dots=[self.create_oval(x,38,x+3,41,fill=app.sel,outline='') for x in (4,10,16)]
    def start(self,*args):
        if self.timer is not None:return
        self.configure(bg=self.app.bg);self.itemconfigure(self.shadow,fill=blend(self.app.bg,self.app.fg,.18))
        self.frame=0;self.tick()
    def tick(self):
        # One gentle bounce per second; 12.5 frames/s is enough for pixel art.
        phase=(self.frame%12)/12
        h=round(11*abs(math.sin(math.pi*phase)))
        if self.app.simple_ui.get():h=0
        for item in self.block:self.move(item,0,self.offset-h)
        self.offset=h
        self.coords(self.shadow,21+h*.35,35,47-h*.35,39)
        for i,item in enumerate(self.dots):self.itemconfigure(item,fill=self.app.fg if i==(self.frame//4)%3 else self.app.sel)
        self.frame+=1
        if hasattr(self.app,'work_nav_tick'):self.app.work_nav_tick(self.frame)
        self.timer=self.after(80,self.tick)
    def stop(self):
        if self.timer is not None:
            self.after_cancel(self.timer);self.timer=None
        for item in self.block:self.move(item,0,self.offset)
        self.offset=0
    def destroy(self):
        self.stop();super().destroy()

def native_theme(app,widget=None):
    """Update app-owned classic widgets, including open dialogs and hidden cards."""
    root=widget or app
    def walk(w):
        try:
            if isinstance(w,(tk.Tk,tk.Toplevel,tk.Frame,tk.LabelFrame)):
                w.configure(bg=app.bg)
            elif isinstance(w,(tk.Text,tk.Entry,tk.Listbox)):
                w.configure(bg=app.panel,fg=app.fg,selectbackground=app.sel,selectforeground=app.fg,
                            highlightbackground=app.line,highlightcolor=app.accent)
                if isinstance(w,(tk.Text,tk.Entry)):w.configure(insertbackground=app.fg)
                if isinstance(w,tk.Text):w.configure(font='TkDefaultFont')
            elif isinstance(w,tk.Menu):
                w.configure(bg=app.panel,fg=app.fg,activebackground=app.sel,activeforeground=app.fg)
            elif isinstance(w,tk.Canvas):
                w.configure(bg=app.panel if isinstance(w.master,ttk.Frame) and w.master.cget('style')=='Card.TFrame' else app.bg)
                if isinstance(w.master,RoundedPanel):w.master.redraw()
            elif isinstance(w,tk.Label):w.configure(bg=app.bg,fg=app.fg)
            for child in w.winfo_children():walk(child)
        except tk.TclError:pass
    walk(root)

def defaults(app):
    # Classic Tk defaults apply to widgets created after a theme switch.
    for pattern,value in [('*Toplevel.background',app.bg),('*Menu.background',app.panel),
                          ('*Menu.foreground',app.fg),('*Menu.activeBackground',app.sel),
                          ('*Menu.activeForeground',app.fg),('*Text.background',app.panel),
                          ('*Text.foreground',app.fg),('*Text.insertBackground',app.fg),
                          ('*Frame.background',app.bg),('*Label.background',app.bg),('*Label.foreground',app.fg),
                          ('*Button.background',app.panel),('*Button.foreground',app.fg),('*Button.activeBackground',app.sel),('*Button.activeForeground',app.fg),
                          ('*Listbox.background',app.panel),('*Listbox.foreground',app.fg),
                          ('*Listbox.selectBackground',app.sel),('*Listbox.selectForeground',app.fg),
                          ('*Entry.background',app.panel),('*Entry.foreground',app.fg)]:
        app.option_add(pattern,value,80)
