"""Viewport-sized card display: no embedded windows, no moving child widgets."""
import tkinter as tk
from tkinter import ttk,font as tkfont
from dataclasses import dataclass,field
import math,bisect

@dataclass
class CardAction:
    text:str
    command:object
    accent:bool=False
    enabled:bool=True

@dataclass
class CardRow:
    key:str
    title:str
    lines:tuple=()
    actions:list=field(default_factory=list)
    image:object=None
    fallback:str=''
    badge:str=''
    badge_image:object=None

class CardViewport(tk.Canvas):
    def __init__(self,parent,app):
        super().__init__(parent,bg=app.bg,highlightthickness=0,bd=0,takefocus=1)
        self.app=app;self.scheduler=self._root();self.disposed=False
        self.rows=[];self.empty='';self.starts=[0];self.total=1;self.extent=1
        self.offset=0;self.render_job=None;self.layout_key=None;self.revision=0
        self.selected=0;self.action_index=0;self.pressed=None;self.hitboxes=[];self.visible_rows=[]
        self.scroll=ttk.Scrollbar(parent,orient='vertical',command=self.yview)
        self.scroll.pack(side='right',fill='y');self.pack(side='left',fill='both',expand=True)
        for widget in (self,self.scroll):
            widget.bind('<MouseWheel>',self.wheel,add='+')
            widget.bind('<Button-4>',self.wheel,add='+');widget.bind('<Button-5>',self.wheel,add='+')
        self.bind('<Configure>',self.request_render,add='+');self.bind('<Map>',self.request_render,add='+')
        self.bind('<FocusIn>',self.request_render,add='+');self.bind('<FocusOut>',self.request_render,add='+')
        self.bind('<Button-1>',self.press);self.bind('<ButtonRelease-1>',self.release)
        self.bind('<Button-3>',self.context_menu);self.bind('<Control-c>',self.copy_selected)
        self.bind('<Return>',self.invoke_selected);self.bind('<space>',self.invoke_selected)
        for seq,step in (('<Up>',-1),('<Down>',1)):
            self.bind(seq,lambda e,s=step:self.select_row(self.selected+s))
        for seq,step in (('<Left>',-1),('<Right>',1)):
            self.bind(seq,lambda e,s=step:self.action_step(s))
        for seq,step in (('<Prior>',-1),('<Next>',1)):
            self.bind(seq,lambda e,s=step:self.page_step(s))
        self.bind('<Home>',lambda e:self.select_row(0));self.bind('<End>',lambda e:self.select_row(len(self.rows)-1))

    def set_rows(self,rows,empty='',reset=False):
        selected_key=self.rows[self.selected].key if self.rows and 0<=self.selected<len(self.rows) else None
        self.rows=list(rows);self.empty=empty;self.revision+=1;self.pressed=None
        self.selected=next((i for i,row in enumerate(self.rows) if row.key==selected_key),min(self.selected,max(0,len(self.rows)-1)))
        self.action_index=0;self.layout_key=None
        if reset:self.offset=0;self.selected=0
        self.measure();self.request_render()

    def measure(self):
        normal=tkfont.nametofont('TkDefaultFont',root=self)
        bold=tkfont.nametofont('PacksmithBold',root=self)
        line=max(normal.metrics('linespace'),bold.metrics('linespace'))+4
        key=(self.revision,line)
        if key!=self.layout_key:
            self.layout_key=key;self.line=line;self.button_height=max(30,line+10)
            self.starts=[0]
            for row in self.rows:
                content=max(44 if row.image is not None or row.fallback else 0,line*(1+len(row.lines)))
                self.starts.append(self.starts[-1]+24+content+(self.button_height+8 if row.actions else 0)+8)
        self.extent=max(1,self.winfo_height());self.total=max(self.extent,self.starts[-1],1)
        self.offset=max(0,min(self.total-self.extent,self.offset))
        self.scroll.set(*self.yview())

    def yview(self,*args):
        if not args:return (self.offset/self.total,min(1.0,(self.offset+self.extent)/self.total))
        if args[0]=='moveto':self.yview_moveto(float(args[1]))
        elif args[0]=='scroll':self.yview_scroll(int(args[1]),args[2])
    def set_offset(self,offset):
        target=max(0,min(self.total-self.extent,int(offset)))
        if target!=self.offset:
            self.offset=target;self.pressed=None;self.scroll.set(*self.yview());self.request_render()
    def yview_moveto(self,fraction):
        self.measure();self.set_offset(round(max(0,min(1,float(fraction)))*self.total))
    def yview_scroll(self,number,what):
        self.set_offset(self.offset+number*(max(1,int(self.extent*.9)) if what=='pages' else 48))
    def wheel(self,e):
        num=getattr(e,'num',None)
        if num in (4,5):pixels=-48 if num==4 else 48
        else:
            delta=getattr(e,'delta',0)
            if not delta:return 'break'
            factor=12 if self.tk.call('tk','windowingsystem')=='aqua' else .4
            pixels=-int(math.copysign(max(1,round(abs(delta)*factor)),delta))
        self.set_offset(self.offset+pixels);return 'break'
    def request_render(self,event=None):
        if not self.disposed and self.render_job is None:self.render_job=self.scheduler.after_idle(self.render_now)
    def theme_changed(self):
        self.configure(bg=self.app.bg);self.layout_key=None;self.request_render()
    def fit(self,text,width,font):
        text=' '.join(str(text).split())
        if width<=0:return ''
        if font.measure(text)<=width:return text
        lo,hi=0,len(text)
        while lo<hi:
            mid=(lo+hi+1)//2
            if font.measure(text[:mid]+'…')<=width:lo=mid
            else:hi=mid-1
        return text[:lo]+'…' if font.measure('…')<=width else ''
    def rounded(self,x1,y1,x2,y2,fill,outline='',radius=10):
        r=min(radius,max(0,(x2-x1)/2),max(0,(y2-y1)/2))
        if self.app.simple_ui.get() or r<=0:
            return self.create_rectangle(x1,y1,x2,y2,fill=fill,outline=outline,tags='card-render')
        points=(x1+r,y1,x1+r,y1,x2-r,y1,x2-r,y1,x2,y1,x2,y1+r,x2,y1+r,x2,y2-r,x2,y2-r,x2,y2,x2-r,y2,x2-r,y2,x1+r,y2,x1+r,y2,x1,y2,x1,y2-r,x1,y2-r,x1,y1+r,x1,y1+r,x1,y1)
        return self.create_polygon(points,smooth=True,splinesteps=8,fill=fill,outline=outline,tags='card-render')
    def render_now(self):
        if self.render_job is not None:
            self.scheduler.after_cancel(self.render_job);self.render_job=None
        if self.disposed:return
        self.measure()
        width=max(1,self.winfo_width());self.delete('card-render');self.hitboxes=[];self.visible_rows=[]
        if width<8 or not self.winfo_ismapped():return
        a=self.app;normal=tkfont.nametofont('TkDefaultFont',root=self);bold=tkfont.nametofont('PacksmithBold',root=self)
        if not self.rows:
            self.create_text(12,14,text=self.empty,anchor='nw',width=max(1,width-24),fill=a.muted,font=normal,tags='card-render')
            return
        start=max(0,bisect.bisect_right(self.starts,self.offset)-1)
        stop=min(len(self.rows),bisect.bisect_left(self.starts,self.offset+self.extent))
        focused=self.focus_get()==self
        for i in range(start,stop):
            row=self.rows[i];y=self.starts[i]-self.offset;bottom=self.starts[i+1]-self.offset-8
            self.visible_rows.append(i)
            self.rounded(2,y+2,width-4,bottom,a.panel,a.accent if focused and i==self.selected else '',12)
            x=14;top=y+12
            if row.image is not None:
                self.create_image(x+20,top+20,image=row.image,tags='card-render');x+=52
            elif row.fallback:
                self.create_text(x+20,top+20,text=row.fallback,fill=a.muted,font=bold,tags='card-render');x+=52
            right=width-16
            if row.badge and width>=260:
                badge_width=max(52,normal.measure(row.badge)+16)+(28 if row.badge_image is not None else 0);right-=badge_width+8
                color={'Prism':'#5078a0','CurseForge':'#b65427','Lokal':'#626c63'}.get(row.badge,'#626c63')
                self.rounded(right+8,top,width-12,top+self.line+5,color,'',9)
                if row.badge_image is not None:self.create_image(right+23,top+(self.line+5)/2,image=row.badge_image,tags='card-render')
                self.create_text((right+8+width-12)/2+(14 if row.badge_image is not None else 0),top+(self.line+5)/2,text=row.badge,fill='#ffffff',font=normal,tags='card-render')
            self.create_text(x,top,text=self.fit(row.title,right-x,bold),anchor='nw',fill=a.fg,font=bold,tags='card-render')
            for n,line in enumerate(row.lines,1):
                self.create_text(x,top+n*self.line,text=self.fit(line,right-x,normal),anchor='nw',fill=a.muted,font=normal,tags='card-render')
            if row.actions:
                by=bottom-10-self.button_height;gap=6
                available=max(1,width-28-gap*(len(row.actions)-1))
                desired=[max(42,normal.measure(action.text)+24) for action in row.actions]
                scale=min(1,available/max(1,sum(desired)));bx=14
                for j,action in enumerate(row.actions):
                    bw=max(1,int(desired[j]*scale));enabled=action.enabled and not a.busy
                    fill=(a.sel if action.accent else a.bg) if enabled else '#777777' if a.simple_ui.get() else a.line
                    fg=a.fg if enabled else a.muted
                    self.rounded(bx,by,bx+bw,by+self.button_height,fill,a.fg if focused and i==self.selected and j==self.action_index else '',9)
                    self.create_text(bx+bw/2,by+self.button_height/2,text=self.fit(action.text,bw-10,normal),font=normal,fill=fg,tags='card-render')
                    self.hitboxes.append((i,j,bx,by,bx+bw,by+self.button_height));bx+=bw+gap
    def hit(self,x,y):
        for i,j,x1,y1,x2,y2 in self.hitboxes:
            if x1<=x<=x2 and y1<=y<=y2:return (i,j)
        return None
    def row_at(self,y):
        i=bisect.bisect_right(self.starts,self.offset+y)-1
        return i if 0<=i<len(self.rows) else None
    def press(self,e):
        if self.render_job is not None:self.render_now()
        self.focus_set();i=self.row_at(e.y);target=self.hit(e.x,e.y)
        if i is not None:self.selected=i;self.action_index=target[1] if target else 0
        self.pressed=target;self.request_render()
    def release(self,e):
        target=self.pressed;self.pressed=None
        if self.render_job is not None:self.render_now()
        if target is not None and target==self.hit(e.x,e.y):self.invoke(*target)
    def invoke(self,i,j):
        if self.app.busy or not 0<=i<len(self.rows) or not 0<=j<len(self.rows[i].actions):return
        action=self.rows[i].actions[j]
        if action.enabled:self.app.safe(action.command)
    def invoke_selected(self,e=None):
        self.invoke(self.selected,self.action_index);return 'break'
    def select_row(self,index):
        if not self.rows:return 'break'
        self.selected=max(0,min(len(self.rows)-1,index));self.action_index=0
        top,end=self.starts[self.selected:self.selected+2]
        if top<self.offset:self.set_offset(top)
        elif end>self.offset+self.extent:self.set_offset(end-self.extent)
        self.request_render();return 'break'
    def action_step(self,step):
        if self.rows:self.action_index=max(0,min(len(self.rows[self.selected].actions)-1,self.action_index+step));self.request_render()
        return 'break'
    def page_step(self,step):
        self.yview_scroll(step,'pages')
        i=self.row_at(0)
        if i is not None:self.selected=i;self.action_index=0;self.request_render()
        return 'break'
    def copy_selected(self,e=None):
        if self.rows and 0<=self.selected<len(self.rows):
            row=self.rows[self.selected];self.app.copy('\n'.join((row.title,*row.lines)))
        return 'break'
    def context_menu(self,e):
        i=self.row_at(e.y)
        if i is None:return
        self.selected=i;self.action_index=0;self.focus_set();self.request_render()
        menu=tk.Menu(self,tearoff=False)
        menu.add_command(label='Kartentext kopieren',command=self.copy_selected)
        for j,action in enumerate(self.rows[i].actions):
            menu.add_command(label=action.text,state='normal' if action.enabled and not self.app.busy else 'disabled',command=lambda k=j:self.invoke(i,k))
        try:menu.tk_popup(e.x_root,e.y_root)
        finally:menu.grab_release();menu.destroy()
    def destroy(self):
        self.disposed=True
        if self.render_job is not None:self.scheduler.after_cancel(self.render_job);self.render_job=None
        super().destroy()
