"""Bounded local raster graphics. No browser, script execution or embedded windows."""
import math
import tkinter as tk
from .design import blend

PALETTE=('#4d9168','#467fb3','#b78a40','#a46ba6','#bd655d','#419d9d','#8a9853','#7584a7','#b56f92','#b18c64','#6b7b68','#557f87')

def rgb(c):
    return bytes.fromhex(c.lstrip('#'))

class Raster:
    def __init__(self,w,h,bg):
        self.w=w;self.h=h;self.data=bytearray(rgb(bg)*(w*h))
    def rect(self,x1,y1,x2,y2,c):
        x1=max(0,min(self.w,int(x1)));x2=max(0,min(self.w,int(x2)))
        y1=max(0,min(self.h,int(y1)));y2=max(0,min(self.h,int(y2)))
        if x1>=x2 or y1>=y2:return
        row=rgb(c)*(x2-x1)
        for y in range(y1,y2):
            start=(y*self.w+x1)*3;self.data[start:start+len(row)]=row
    def line(self,x1,y1,x2,y2,c,t=2):
        steps=max(abs(int(x2-x1)),abs(int(y2-y1)),1)
        for i in range(steps+1):
            x=x1+(x2-x1)*i/steps;y=y1+(y2-y1)*i/steps
            self.rect(x-t//2,y-t//2,x+t//2+1,y+t//2+1,c)
    def circle(self,x,y,r,c):
        for dy in range(-r,r+1):
            dx=int(math.sqrt(max(0,r*r-dy*dy)))
            self.rect(x-dx,y+dy,x+dx+1,y+dy+1,c)
    def rounded(self,x,y,w,h,r,c):
        for j in range(h):
            dy=max(r-j-.5,0,j+.5-(h-r))
            inset=int(r-math.sqrt(max(0,r*r-dy*dy))+.5)
            self.rect(x+inset,y+j,x+w-inset,y+j+1,c)
    def ppm(self):
        return f'P6\n{self.w} {self.h}\n255\n'.encode()+bytes(self.data)

def raster_chart(rows,kind,width,panel,line,fg,accent):
    """Finite positive numeric inputs only; colors and axes are theme-aware."""
    w=max(180,min(640,int(width)));n=len(rows)
    if not 1<=n<=12 or any(not math.isfinite(v) or v<0 for _,v,_ in rows):raise ValueError('Ungültige Diagrammdaten')
    h=230 if kind in ('line','pie') else max(105,n*23+26)
    r=Raster(w,h,panel);values=[x[1] for x in rows]
    scale=max(values) or 1
    if kind=='pie':
        # Normalize before summing to prevent overflow for finite large values.
        weights=[v/scale for v in values];total=sum(weights)
        if not total:return None
        ends=[];acc=0
        for v in weights:acc+=v/total*2*math.pi;ends.append(acc)
        cx=w//2;cy=h//2;radius=min(w//2-10,h//2-12)
        for y in range(cy-radius,cy+radius+1):
            dy=y-cy;dx=int(math.sqrt(max(0,radius*radius-dy*dy)))
            for x in range(cx-dx,cx+dx+1):
                angle=(math.atan2(dy,x-cx)+math.pi/2)%(2*math.pi)
                k=next((i for i,e in enumerate(ends) if angle<e),n-1)
                r.rect(x,y,x+1,y+1,PALETTE[k])
        r.circle(cx,cy,max(1,radius//3),panel)
    elif kind=='line':
        left=18;right=w-18;top=16;bottom=h-20
        for j in range(5):
            y=top+(bottom-top)*j//4;r.rect(left,y,right+1,y+1,line)
        r.rect(left,top,left+1,bottom+1,fg)
        points=[(left+(right-left)*i/max(1,n-1),bottom-(bottom-top)*v/scale) for i,v in enumerate(values)]
        for (x1,y1),(x2,y2) in zip(points,points[1:]):r.line(x1,y1,x2,y2,accent,3)
        for x,y in points:r.circle(int(x),int(y),4,fg);r.circle(int(x),int(y),2,accent)
    else:
        left=10;right=w-10
        for j in range(5):
            x=left+(right-left)*j//4;r.rect(x,7,x+1,h-8,line)
        for i,v in enumerate(values):
            y=12+i*23;r.rounded(left,y,right-left,15,5,blend(panel,line,.32))
            length=round((right-left)*v/scale)
            if length>0:r.rounded(left,y,max(1,length),15,min(5,length//2),PALETTE[i])
    return r

def append_raster(widget,raster,tag):
    refs=getattr(widget,'_visual_refs',[])
    if len(refs)>=64:return False
    im=tk.PhotoImage(master=widget,data=raster.ppm(),format='PPM')
    pos=widget.index('end-1c');widget.image_create(pos,image=im);widget.insert('end','\n',tag)
    widget.tag_add(tag,pos,'end-1c');refs.append(im);widget._visual_refs=refs
    return True

def chart(widget,rows,kind,app):
    if not all(hasattr(app,k) for k in ('panel','line','fg','accent')):return False
    width=widget.winfo_width();width=max(180,min(600,(width if width>120 else 600)-80))
    start=widget.index('end-1c')
    try:
        # Keep native labels/values selectable and original data available to copy.
        if kind=='chart' and len(getattr(widget,'_visual_refs',[]))+len(rows)>64:return False
        if kind!='pie':widget.insert('end','0 bis '+str(max(r[1] for r in rows))+'\n','md_chart')
        if kind=='chart':
            # Each horizontal bar has its selectable label above it.
            scale=max(r[1] for r in rows) or 1
            for i,(label,n,value) in enumerate(rows):
                widget.insert('end',label+'  ·  '+value+'\n','md_table_header')
                r=Raster(width,19,app.panel);r.rounded(2,2,width-4,15,5,blend(app.panel,app.line,.32))
                length=round((width-4)*n/scale)
                if length:r.rounded(2,2,length,15,min(5,length//2),PALETTE[i])
                append_raster(widget,r,'md_chart')
        else:
            r=raster_chart(rows,kind,width,app.panel,app.line,app.fg,app.accent)
            if r is None or not append_raster(widget,r,'md_chart'):raise ValueError('Keine Grafik')
            for i,(label,n,value) in enumerate(rows):
                tag='ps_legend_'+str(i)
                widget.tag_configure(tag,foreground=PALETTE[i] if kind=='pie' else app.fg)
                widget.insert('end',('● ' if kind=='pie' else str(i+1)+'. '),(tag,'md_body'))
                widget.insert('end',label+'  ·  '+value+'\n','md_body')
        return True
    except (tk.TclError,ValueError,OverflowError):
        widget.delete(start,'end-1c');return False

def flow(widget,labels,app):
    if not all(hasattr(app,k) for k in ('panel','line','fg','accent','sel')):return False
    if len(getattr(widget,'_visual_refs',[]))+3*len(labels)>64:return False
    start=widget.index('end-1c');width=widget.winfo_width()
    width=max(160,min(480,(width if width>120 else 600)-100))
    try:
        for i,label in enumerate(labels):
            if i:
                arrow=Raster(width,23,app.panel);x=width//2
                arrow.line(x,0,x,15,app.fg,2);arrow.line(x-6,10,x,17,app.fg,2);arrow.line(x+6,10,x,17,app.fg,2)
                append_raster(widget,arrow,'md_image')
            top=Raster(width,7,app.panel);top.rounded(0,0,width,14,7,app.sel)
            append_raster(widget,top,'md_image')
            widget.insert('end','  '+label+'  \n','md_flow')
            bottom=Raster(width,7,app.panel)
            for y in range(7):
                dy=y+.5;inset=int(7-math.sqrt(max(0,49-dy*dy))+.5)
                bottom.rect(inset,y,width-inset,y+1,app.sel)
            append_raster(widget,bottom,'md_image')
        return True
    except (tk.TclError,ValueError,OverflowError):
        widget.delete(start,'end-1c');return False

_DIGITS=('111101101101111','010110010010111','111001111100111','111001111001111','101101111001001','111100111001111','111100111101111','111001001001001','111101111101111','111101111001111')
def number(r,x,y,n,color):
    chars=str(n);x=int(x)-len(chars)*4+1;y=int(y)-5
    for ch in chars:
        for i,p in enumerate(_DIGITS[int(ch)]):
            if p=='1':r.rect(x+(i%3)*2,y+(i//3)*2,x+(i%3)*2+2,y+(i//3)*2+2,color)
        x+=8

def graph_layout(edges):
    """Bounded directed acyclic graph; reject cycles instead of inventing a layout."""
    nodes=list(dict.fromkeys(x for edge in edges for x in edge))
    if not 2<=len(nodes)<=12 or not 1<=len(edges)<=20:return None
    depth={};todo=list(nodes)
    while todo:
        ready=[n for n in todo if all(a in depth for a,b in edges if b==n)]
        if not ready:return None
        for n in ready:
            depth[n]=max((depth[a]+1 for a,b in edges if b==n),default=0);todo.remove(n)
    groups=[[n for n in nodes if depth[n]==i] for i in range(max(depth.values())+1)]
    return nodes,groups

def graph(widget,edges,app):
    if not all(hasattr(app,k) for k in ('panel','line','fg','accent','sel')):return False
    layout=graph_layout(edges)
    if not layout:return False
    nodes,groups=layout;width=widget.winfo_width();w=max(180,min(600,(width if width>120 else 600)-80))
    h=28+len(groups)*64;r=Raster(w,h,app.panel);pos={}
    for i,group in enumerate(groups):
        for j,node in enumerate(group):
            pos[node]=(round((j+.5)*w/len(group)),32+i*64)
    size=max(16,min(26,(w//max(map(len,groups))-7)//2))
    for a,b in edges:
        x1,y1=pos[a];x2,y2=pos[b];mid=(y1+y2)//2
        r.line(x1,y1+size//2,x1,mid,app.line,2);r.line(x1,mid,x2,mid,app.line,2);r.line(x2,mid,x2,y2-size//2,app.line,2)
        r.line(x2-4,y2-size//2-5,x2,y2-size//2,app.fg,1);r.line(x2+4,y2-size//2-5,x2,y2-size//2,app.fg,1)
    for i,node in enumerate(nodes,1):
        x,y=pos[node];r.rounded(x-size,y-size//2,2*size,size,5,app.sel);number(r,x,y,i,app.fg)
    start=widget.index('end-1c')
    try:
        if not append_raster(widget,r,'md_image'):return False
        for i,node in enumerate(nodes,1):widget.insert('end',f'{i}. {node}\n','md_body')
        return True
    except tk.TclError:
        widget.delete(start,'end-1c');return False

def table_rule(widget,app,width):
    if not hasattr(app,'panel') or not hasattr(app,'line'):return
    try:
        w=max(100,min(850,int(width)));r=Raster(w,3,app.panel)
        r.rect(0,1,w,2,app.line);append_raster(widget,r,'md_image')
    except (tk.TclError,ValueError):pass
