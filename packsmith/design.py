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

BUTTON_STYLES=('TButton','Accent.TButton','Nav.TButton','Selected.Nav.TButton','Card.TButton','Card.Accent.TButton')

def style_round(app):
    """Compact nine-slice buttons; no overlay widgets or custom event dispatch."""
    s=app.style
    if not hasattr(app,'round_assets'):app.round_assets={}
    assets=app.round_assets
    signature=(app.bg,app.panel,app.accent,app.sel,app.fg)
    changed=getattr(app,'round_signature',None)!=signature
    def surface(key,color,outer,edge=None):
        if not changed and key in assets:return assets[key]
        fresh=rounded_image(app,color,12,edge,outer)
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
        ('Card.Accent.TButton',app.accent,app.panel,app.ink)]:
        key=name.replace('.','_')
        disabled=blend(outer,'#808080',.19);muted=blend(app.fg,disabled,.50)
        normal=surface(key+'normal',base,outer)
        active=surface(key+'active',app.sel,outer)
        off=surface(key+'off',disabled,outer)
        focus=surface(key+'focus',base,outer,app.fg)
        el='PacksmithV174.'+key+'.surface'
        if el not in s.element_names():
            # Image border controls scaling; separate padding controls button height.
            s.element_create(el,'image',normal,('disabled',off),('pressed',active),('focus',focus),('active',active),border=12,padding=(13,5),sticky='nsew')
        s.layout(name,[(el,{'sticky':'nsew','children':[('Button.label',{'sticky':'nsew'})]})])
        s.configure(name,foreground=fg,padding=0)
        s.map(name,foreground=[('disabled',muted),('active',app.fg)])
    app.round_signature=signature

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
