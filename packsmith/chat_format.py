"""Small, safe Markdown renderer for Tk."""
import re
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

INLINE=re.compile(r'(\*\*[^*\n]+\*\*|__[^_\n]+__|\x60[^\x60\n]+\x60|\[[^\]\n]+\]\(https?://[^)\s]+\)|(?<!\*)\*[^*\n]+\*)')
def cells(line):
    return [x.strip().replace(r'\|','|') for x in re.split(r'(?<!\\)\|',line.strip().strip('|'))]
def separator(line):
    parts=cells(line)
    return len(parts)>1 and all(re.fullmatch(r':?-{3,}:?',p) for p in parts)
def blocks(text):
    lines=str(text).splitlines();i=0
    while i<len(lines):
        line=lines[i];i+=1
        if line.startswith(chr(96)*3):
            code=[]
            while i<len(lines) and not lines[i].startswith(chr(96)*3):code.append(lines[i]);i+=1
            if i<len(lines):i+=1
            yield 'code','\n'.join(code);continue
        if '|' in line and i<len(lines) and separator(lines[i]):
            header=cells(line)
            if len(header)==len(cells(lines[i])) and 2<=len(header)<=6:
                i+=1;rows=[header]
                while i<len(lines) and '|' in lines[i] and len(cells(lines[i]))==len(header) and len(rows)<100:
                    rows.append(cells(lines[i]));i+=1
                yield 'table',rows;continue
        m=re.match(r'^(#{1,6})\s+(.+)$',line)
        if m:yield 'heading',m[2];continue
        m=re.match(r'^\s*[-*+]\s+(.+)$',line)
        if m:yield 'list','•  '+m[1];continue
        m=re.match(r'^\s*(\d+)[.)]\s+(.+)$',line)
        if m:yield 'list',m[1]+'.  '+m[2];continue
        if re.fullmatch(r'\s*([-*_])\1{2,}\s*',line):yield 'space','';continue
        yield ('body' if line else 'space'),line
def plain(text):
    return re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)',r'\1',text).replace('**','').replace('__','').replace(chr(96),'')
def inline(widget,text,base):
    pos=0
    for m in INLINE.finditer(text):
        widget.insert('end',text[pos:m.start()],base);v=m.group()
        if v.startswith(('**','__')):widget.insert('end',v[2:-2],(base,'md_bold'))
        elif v.startswith(chr(96)):widget.insert('end',v[1:-1],(base,'md_inline'))
        elif v.startswith('['):
            label,url=v[1:].split('](',1);widget.insert('end',label+' ('+url[:-1]+')',(base,'md_link'))
        else:widget.insert('end',v[1:-1],(base,'md_em'))
        pos=m.end()
    widget.insert('end',text[pos:],base)
def readonly(widget,scroll_target=None):
    """Explicit selection bindings work even on disabled Tk Text on Windows."""
    widget.configure(cursor='xterm',exportselection=False,state='disabled')
    def at(e):return widget.index('@%d,%d'%(e.x,e.y))
    def begin(e):
        widget.focus_set();widget.tag_remove('sel','1.0','end');widget.mark_set('select_anchor',at(e));return 'break'
    def drag(e):
        i=at(e);a=widget.index('select_anchor');widget.tag_remove('sel','1.0','end')
        if widget.compare(a,'<',i):widget.tag_add('sel',a,i)
        else:widget.tag_add('sel',i,a)
        if e.y<0:widget.yview_scroll(-1,'units')
        elif e.y>widget.winfo_height():widget.yview_scroll(1,'units')
        return 'break'
    def double(e):
        widget.focus_set();i=at(e);widget.tag_remove('sel','1.0','end');widget.tag_add('sel',i+' wordstart',i+' wordend');widget.mark_set('select_anchor',i+' wordstart');return 'break'
    def copy(e=None):
        try:
            v=widget.get('sel.first','sel.last');widget.clipboard_clear();widget.clipboard_append(v)
        except tk.TclError:pass
        return 'break'
    def all_(e=None):
        widget.tag_add('sel','1.0','end-1c');return 'break'
    widget.bind('<Button-1>',begin);widget.bind('<B1-Motion>',drag);widget.bind('<Double-Button-1>',double)
    widget.bind('<Control-c>',copy);widget.bind('<Control-a>',all_)
    if scroll_target:bind_scroll(widget,scroll_target)

def bind_scroll(widget,target):
    def wheel(e):
        delta=getattr(e,'delta',0)
        step=-1 if delta>0 or getattr(e,'num',0)==4 else 1
        target.yview_scroll(step*max(1,abs(delta)//120)*3,'units');return 'break'
    for event in ('<MouseWheel>','<Button-4>','<Button-5>'):widget.bind(event,wheel)

def selectable_cell(frame,value,app,width,header=False):
    f=tkfont.nametofont('PacksmithBold' if header else 'TkDefaultFont')
    px=max(45,width-18);lines=0
    for line in str(value).splitlines() or ['']:
        # Approximate wrapped line count conservatively from actual font metrics.
        lines+=max(1,(f.measure(line)+px-1)//px)
    w=tk.Text(frame,height=max(1,lines+1),width=max(5,width//max(5,f.measure('0'))),wrap='word',relief='flat',bd=0,highlightthickness=0,padx=7,pady=4,bg=app.bg if header else app.panel,fg=app.fg,font=f,selectbackground=app.sel,selectforeground=app.fg)
    w.insert('1.0',plain(str(value)));readonly(w,app.chat);return w

def render(widget,text,app):
    for typ,content in blocks(text):
        if typ=='table':
            frame=tk.Frame(widget,bg=app.line,bd=0);n=len(content[0])
            width=max(260,min(760,widget.winfo_width()-65 if widget.winfo_width()>100 else 620))
            for col in range(n):frame.grid_columnconfigure(col,weight=1,uniform='table')
            for row,values in enumerate(content):
                for col,v in enumerate(values):
                    l=selectable_cell(frame,v,app,width//n,row==0)
                    l.grid(row=row,column=col,sticky='nsew',padx=1,pady=1)
            ttk.Button(frame,text='Tabelle kopieren',command=lambda rows=content:app.copy('\n'.join('\t'.join(plain(v) for v in row) for row in rows))).grid(row=len(content),column=0,columnspan=n,sticky='e',pady=2)
            bind_scroll(frame,widget)
            for child in frame.winfo_children():bind_scroll(child,widget)
            widget.window_create('end',window=frame,padx=12,pady=5);widget.insert('end','\n','md_body')
            app.chat_tables.append(frame)
        elif typ=='code':
            widget.insert('end',content+'\n','md_code')
            b=ttk.Button(widget,text='Code kopieren',command=lambda v=content:app.copy(v));bind_scroll(b,widget);widget.window_create('end',window=b,padx=18,pady=3);widget.insert('end','\n');app.chat_tables.append(b)
        elif typ=='space':widget.insert('end','\n','md_space')
        else:
            tag={'heading':'md_heading','list':'md_list','body':'md_body'}[typ];inline(widget,content,tag);widget.insert('end','\n',tag)
