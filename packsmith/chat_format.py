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

def render(widget,text,app):
    # A single Text widget: no embedded Tk windows, no nested geometry
    # negotiation. Tables remain selectable and scroll with the chat.
    for typ,content in blocks(text):
        if typ=='table':
            widget.insert('end','\n','md_space')
            header=content[0]
            for i,row in enumerate(content):
                tag='md_table_header' if i==0 else 'md_table_even' if i%2==0 else 'md_table_odd'
                for j,v in enumerate(row):
                    if j:widget.insert('end','  │  ',tag)
                    inline(widget,v,tag)
                widget.insert('end','\n',tag)
            widget.insert('end','\n','md_space')
        elif typ=='code':widget.insert('end',content+'\n','md_code')
        elif typ=='space':widget.insert('end','\n','md_space')
        else:
            tag={'heading':'md_heading','list':'md_list','body':'md_body'}[typ];inline(widget,content,tag);widget.insert('end','\n',tag)
