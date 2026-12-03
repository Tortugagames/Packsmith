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
    n=r*2+5;im=tk.PhotoImage(master=master,width=n,height=n)
    for y in range(n):
        for x in range(n):
            dx=max(r-x,0,x-(n-1-r));dy=max(r-y,0,y-(n-1-r))
            d=math.hypot(dx,dy)
            if d<=r+.1:im.put(edge if edge and (d>r-1 or x in (0,n-1) or y in (0,n-1)) else fill,(x,y))
    return im

def style_round(app):
    """Unique element names per root; nine-slice images preserve corners."""
    s=app.style
    if not hasattr(app,'round_assets'):app.round_assets={}
    assets=app.round_assets
    def surface(key,color,r,edge=None):
        # Repaint existing PhotoImages rather than registering more elements.
        fresh=rounded_image(app,color,r,edge)
        if key in assets:
            assets[key].blank()
            assets[key].tk.call(str(assets[key]),'copy',str(fresh))
        else:assets[key]=fresh
        return assets[key]
    disabled=blend(app.bg,'#808080',.22);muted=blend(app.fg,disabled,.45)
    for name,base,hover,fg in [('TButton',app.panel,app.sel,app.fg),('Accent.TButton',app.accent,app.sel,app.ink),('Nav.TButton',app.bg,app.sel,app.fg),('Selected.Nav.TButton',app.sel,app.sel,app.fg)]:
        key=name.replace('.','_');normal=surface(key+'normal',base,8);active=surface(key+'active',hover,8);off=surface(key+'off',disabled,8);focus=surface(key+'focus',base,8,app.fg)
        el='Packsmith.'+key+'.surface'
        if el not in s.element_names():s.element_create(el,'image',normal,('disabled',off),('pressed',active),('active',active),('focus',focus),border=10,sticky='nsew')
        s.layout(name,[(el,{'sticky':'nsew','children':[('Button.padding',{'sticky':'nsew','children':[('Button.label',{'sticky':'nsew'})]})]})])
        s.configure(name,foreground=fg,padding=(11,8))
        s.map(name,foreground=[('disabled',muted),('active',app.fg)])
    card=surface('card',app.panel,6)
    bubble=surface('bubble',app.bg,15)
    composer=surface('composer',app.panel,15,app.line)
    for name,image,border in [('Card.TFrame',card,8),('Bubble.TFrame',bubble,17),('Composer.TFrame',composer,17)]:
        el='Packsmith.'+name.replace('.','_')+'.surface'
        if el not in s.element_names():s.element_create(el,'image',image,border=border,sticky='nsew')
        s.layout(name,[(el,{'sticky':'nsew','children':[('Frame.padding',{'sticky':'nsew'})]})])
        s.configure(name,background=app.bg if name=='Bubble.TFrame' else app.panel)
