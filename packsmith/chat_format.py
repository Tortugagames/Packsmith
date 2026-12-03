"""Small, safe Markdown renderer for Tk."""
import re
import tkinter as tk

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
def render(widget,text,app):
    for typ,content in blocks(text):
        if typ=='table':
            frame=tk.Frame(widget,bg=app.line,bd=0);n=len(content[0])
            width=max(260,min(760,widget.winfo_width()-65 if widget.winfo_width()>100 else 620))
            for col in range(n):frame.grid_columnconfigure(col,weight=1,uniform='table')
            for row,values in enumerate(content):
                for col,v in enumerate(values):
                    l=tk.Label(frame,text=plain(v),anchor='nw',justify='left',wraplength=max(50,width//n-18),padx=8,pady=8,bg=app.bg if row==0 else app.panel,fg=app.fg,font='PacksmithBold' if row==0 else 'TkDefaultFont')
                    l.grid(row=row,column=col,sticky='nsew',padx=1,pady=1)
            widget.window_create('end',window=frame,padx=12,pady=5);widget.insert('end','\n','md_body')
            app.chat_tables.append(frame)
        elif typ=='code':widget.insert('end',content+'\n','md_code')
        elif typ=='space':widget.insert('end','\n','md_space')
        else:
            tag={'heading':'md_heading','list':'md_list','body':'md_body'}[typ];inline(widget,content,tag);widget.insert('end','\n',tag)
