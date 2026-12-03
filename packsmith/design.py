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
def rounded_image(master,fill,r=8,edge=None):
    n=2*r+5;im=tk.PhotoImage(master=master,width=n,height=n)
    for y in range(n):
        dy=max(r-y,0,y-(n-1-r))
        inset=r-int(math.sqrt(max(0,r*r-dy*dy)))
        im.put(edge or fill,to=(inset,y,n-inset,y+1))
        if edge and 0<y<n-1 and n-2*inset>2:im.put(fill,to=(inset+1,y,n-inset-1,y+1))
    return im

def style_round(app):
    """Round buttons only, never replace frame or Text geometry."""
    s=app.style
    if not hasattr(app,'round_assets'):app.round_assets={}
    assets=app.round_assets
    def surface(key,color,r,edge=None):
        fresh=rounded_image(app,color,r,edge)
        if key in assets:
            assets[key].blank()
            assets[key].tk.call(str(assets[key]),'copy',str(fresh))
        else:assets[key]=fresh
        return assets[key]
    disabled=blend(app.bg,'#808080',.22);muted=blend(app.fg,disabled,.50)
    for name,base,hover,fg in [('TButton',app.panel,app.sel,app.fg),('Accent.TButton',app.accent,app.sel,app.ink),('Nav.TButton',app.bg,app.sel,app.fg),('Selected.Nav.TButton',app.sel,app.sel,app.fg)]:
        key=name.replace('.','_');normal=surface(key+'normal',base,8);active=surface(key+'active',hover,8);off=surface(key+'off',disabled,8);focus=surface(key+'focus',base,8,app.fg)
        el='PacksmithV173.'+key+'.surface'
        if el not in s.element_names():
            s.element_create(el,'image',normal,('disabled',off),('pressed',active),('focus',focus),('active',active),border=9,sticky='nsew')
        s.layout(name,[(el,{'sticky':'nsew','children':[('Button.padding',{'sticky':'nsew','children':[('Button.label',{'sticky':'nsew'})]})]})])
        s.configure(name,foreground=fg,padding=(11,8))
        s.map(name,foreground=[('disabled',muted),('active',app.fg)])

class RoundedPanel(ttk.Frame):
    """Canvas backdrop, ordinary packed children; no embedded Text windows."""
    def __init__(self,parent,app,*,radius=14,padding=10,edge=True):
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
        if r>0:
            points=(x1+r,y1,x2-r,y1,x2,y1,x2,y1+r,x2,y2-r,x2,y2,x2-r,y2,x1+r,y2,x1,y2,x1,y2-r,x1,y1+r,x1,y1)
            c.create_polygon(points,smooth=True,splinesteps=12,fill=a.panel,outline=a.line if self.edge else a.panel,tags='surface')
        else:c.create_rectangle(x1,y1,x2,y2,fill=a.panel,outline=a.line if self.edge else a.panel,tags='surface')
