"""Small, safe Markdown renderer for Tk."""
import re
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk
import math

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
        trimmed=line.strip()
        if trimmed.startswith(chr(96)*3):
            language=trimmed[3:].strip().lower();code=[]
            while i<len(lines) and not lines[i].strip().startswith(chr(96)*3):code.append(lines[i]);i+=1
            if i<len(lines):i+=1
            if language in ('chart','pie','line') and chart_rows(code):yield language,chart_rows(code)
            elif language=='graph' and graph_edges(code):yield 'graph',graph_edges(code)
            elif language=='flow' and 2<=len(code)<=12 and all(0<len(x.strip())<=140 for x in code):yield 'flow',[x.strip() for x in code]
            else:yield 'code','\n'.join(code)
            continue
        if '|' in line and i<len(lines) and separator(lines[i]):
            header=cells(line)
            if len(header)==len(cells(lines[i])) and 2<=len(header)<=6:
                i+=1;rows=[header]
                while i<len(lines) and '|' in lines[i] and len(cells(lines[i]))==len(header) and len(rows)<100:
                    rows.append(cells(lines[i]));i+=1
                yield 'table',rows;continue
        im=re.fullmatch(r'!\[([^\]\n]*)\]\((https://[^)\s]+)\)',trimmed)
        if im:yield 'image',(im[1],im[2]);continue
        from .knowledge import image_url
        bare=re.fullmatch(r'(https://[^\s]+\.(?:png|jpe?g|webp|gif))',trimmed,re.I)
        link=re.fullmatch(r'\[([^\]\n]+)\]\((https://[^)\s]+\.(?:png|jpe?g|webp|gif))\)',trimmed,re.I)
        if bare and image_url(bare[1]):yield 'image',('Bild',bare[1]);continue
        if link and image_url(link[2]):yield 'image',(link[1],link[2]);continue
        m=re.match(r'^(#{1,6})\s+(.+)$',trimmed)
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

def wrap_pixels(value,measure,width):
    """Wrap words at a pixel width; split long tokens without dropping characters."""
    lines=[];line=''
    for word in str(value).split():
        candidate=(line+' '+word).lstrip()
        if measure(candidate)<=width:line=candidate;continue
        if line:lines.append(line);line=''
        while word and measure(word)>width:
            lo,hi=1,len(word)
            while lo<hi:
                mid=(lo+hi+1)//2
                if measure(word[:mid])<=width:lo=mid
                else:hi=mid-1
            lines.append(word[:lo]);word=word[lo:]
        line=word
    if line or not lines:lines.append(line)
    return lines


def user_lines(text,measure,width):
    """Visual line breaks preserve whitespace and every original character."""
    out=[]
    for line in text.split('\n'):
        while measure(line)>width and line:
            lo,hi=1,len(line)
            while lo<hi:
                mid=(lo+hi+1)//2
                if measure(line[:mid])<=width:lo=mid
                else:hi=mid-1
            cut=lo
            space=line.rfind(' ',0,cut)
            if space>0:cut=space+1
            out.append(line[:cut]);line=line[cut:]
        out.append(line)
    return out

def render_user(widget,text,app):
    """Draw only lightweight image strips around native, selectable Text glyphs.
    Bound the number of images; unusually large or complex messages use word wrap.
    No extra Text widgets, nested windows, or native platform hooks.
    """
    if app.simple_ui.get() or len(text)>1600 or any(c in text for c in ('\t','\r','\x00')) or app.bubble_count>=16:
        widget.insert('end',text+'\n','user_fallback');return
    f=tkfont.nametofont('TkDefaultFont')
    width=widget.winfo_width()
    if width<120:width=600
    usable=max(100,min(680,int((width-70)*.74)))
    lines=user_lines(text,f.measure,usable)
    if len(lines)>18:
        widget.insert('end',text+'\n','user_fallback');return
    radius=13;pad=15;lh=f.metrics('linespace')
    widths=[f.measure(line) for line in lines]
    w=max(2*pad+1,max(widths,default=0)+2*pad)
    color=app.bubble_color
    def image(kind,iw,ih):
        key=(kind,iw,ih)
        if key in app.bubble_images:return app.bubble_images[key]
        im=tk.PhotoImage(master=widget,width=iw,height=ih)
        if kind=='strip':im.put(color,to=(0,0,iw,ih))
        else:
            im.put(app.panel,to=(0,0,iw,ih))
            for y in range(ih):
                dy=ih-y-.5 if kind=='top' else y+.5
                inset=int(radius-math.sqrt(max(0,radius*radius-dy*dy))+.5)
                im.put(color,to=(inset,y,iw-inset,y+1))
        app.bubble_images[key]=im
        return im
    start=widget.index('end-1c')
    try:
        # The overall Text uses wrap=none in Studio mode; ordinary answer tags
        # explicitly use word wrap. This avoids Tk wrapping the image strips.
        def cap(kind):
            at=widget.index('end-1c')
            widget.image_create('end-1c',image=image(kind,w,radius))
            widget.insert('end','\n',())
            widget.tag_add('bubble_cap',at,'end-1c')
        cap('top')
        for line,lw in zip(lines,widths):
            at=widget.index('end-1c')
            widget.image_create('end-1c',image=image('strip',pad,lh))
            widget.insert('end-1c',line,'user_message')
            widget.image_create('end-1c',image=image('strip',max(pad,w-pad-lw),lh))
            widget.insert('end','\n',())
            widget.tag_add('bubble_line',at,'end-1c')
        cap('bottom')
        app.bubble_count+=1
    except tk.TclError:
        widget.delete(start,'end-1c')
        widget.insert('end',text+'\n','user_fallback')

def table_layout(rows,measure,available):
    """One Tk Text, real pixel-aligned tab stops and bounded cell wrapping."""
    n=len(rows[0]);gap=max(14,measure(' │ ')+8)
    available=max(n*48+(n-1)*gap,available)
    usable=available-(n-1)*gap
    wants=[max(48,min(360,max(measure(plain(r[j])) for r in rows)+10)) for j in range(n)]
    base=min(80,usable//n);free=max(0,usable-base*n);weight=sum(wants)
    widths=[base+free*w//weight for w in wants]
    stops=[];offset=0
    for w in widths[:-1]:
        stops.extend((offset+w+3,offset+w+gap));offset+=w+gap
    formatted=[]
    for row in rows:
        cols=[wrap_pixels(plain(v),measure,max(30,widths[j]-8)) for j,v in enumerate(row)]
        formatted.append(['\t│\t'.join(col[i] if i<len(col) else '' for col in cols) for i in range(max(map(len,cols)))])
    return stops,formatted

def graph_edges(lines):
    if not 1<=len(lines)<=20:return []
    edges=[]
    for line in lines:
        a,sep,b=line.partition('|');a=a.strip();b=b.strip()
        if not sep or not a or not b or a==b or max(len(a),len(b))>70 or '|' in b:return []
        edges.append((a,b))
    from .visuals import graph_layout
    return edges if graph_layout(edges) else []

def chart_rows(lines):
    rows=[]
    if not 1<=len(lines)<=12:return []
    for line in lines:
        label,sep,value=line.partition('|')
        if not sep or not label.strip() or len(label)>70 or not re.fullmatch(r'\s*\d+(?:\.\d+)?\s*',value):return []
        n=float(value)
        if not math.isfinite(n):return []
        rows.append((label.strip(),n,value.strip()))
    return rows

def render(widget,text,app):
    # No Text.window_create or embedded cells: one selectable, scrollable surface.
    normal=tkfont.nametofont('TkDefaultFont');bold=tkfont.nametofont('PacksmithBold')
    measure=lambda v:max(normal.measure(v),bold.measure(v))
    for typ,content in blocks(text):
        if typ=='table':
            widget.insert('end','\n','md_space');start=widget.index('end-1c')
            width=widget.winfo_width()
            if width<120:width=600
            minimum=len(content[0])*48+(len(content[0])-1)*max(14,measure(' │ ')+8)
            if app.simple_ui.get() or width-80<minimum:
                for i,row in enumerate(content):
                    tag='md_table_header' if i==0 else 'md_table_even' if i%2==0 else 'md_table_odd'
                    widget.insert('end','  │  '.join(plain(v) for v in row)+'\n',tag)
            else:
                # Text padding and paragraph margins are excluded from tab stops.
                stops,rows=table_layout(content,measure,min(850,max(240,width-80)))
                layout='ps_table_'+str(len(app.table_tags))
                app.table_tags.append(layout)
                widget.tag_configure(layout,tabs=tuple(stops),tabstyle='wordprocessor',wrap='none')
                for i,row in enumerate(rows):
                    tag='md_table_header' if i==0 else 'md_table_even' if i%2==0 else 'md_table_odd'
                    for line in row:widget.insert('end',line+'\n',(tag,layout))
                    if i==0:
                        from .visuals import table_rule
                        table_rule(widget,app,min(850,max(240,width-80)))
            app.copy_regions.append(('table',start,widget.index('end-1c'),'\n'.join('\t'.join(plain(v) for v in row) for row in content)))
            widget.insert('end','\n','md_space')
        elif typ=='image':
            label,url=content
            if not hasattr(app,'inline_chat_image') or not app.inline_chat_image(widget,url,label):
                widget.insert('end',(label or 'Bild')+' (Vorschau nicht verfügbar)\n','md_body')
                if url.startswith('https://'):widget.insert('end',url+'\n','md_link')
        elif typ=='graph':
            start=widget.index('end-1c')
            from . import visuals
            if app.simple_ui.get() or not visuals.graph(widget,content,app):
                for a,b in content:widget.insert('end',a+' → '+b+'\n','md_flow')
            app.copy_regions.append(('table',start,widget.index('end-1c'),'\n'.join(a+'\t'+b for a,b in content)))
        elif typ=='flow':
            start=widget.index('end-1c')
            from . import visuals
            if app.simple_ui.get() or not visuals.flow(widget,content,app):
                for i,label in enumerate(content):
                    if i:widget.insert('end','    ↓\n','md_arrow')
                    widget.insert('end','  '+label+'  \n','md_flow')
            app.copy_regions.append(('table',start,widget.index('end-1c'),'\n'.join(content)))
        elif typ in ('chart','pie','line'):
            start=widget.index('end-1c')
            from . import visuals
            drawn=not app.simple_ui.get() and visuals.chart(widget,content,typ,app)
            if not drawn:
                maximum=max((r[1] for r in content),default=1) or 1
                for label,n,value in content:
                    widget.insert('end',label+'  ·  '+value+'\n','md_table_header')
                    widget.insert('end','█'*max(0,round(24*n/maximum))+'\n','md_chart')
            app.copy_regions.append(('table',start,widget.index('end-1c'),'\n'.join(label+'\t'+value for label,_,value in content)))
        elif typ=='code':
            start=widget.index('end-1c');widget.insert('end',content+'\n','md_code');app.copy_regions.append(('code',start,widget.index('end-1c'),content))
        elif typ=='space':widget.insert('end','\n','md_space')
        else:
            tag={'heading':'md_heading','list':'md_list','body':'md_body'}[typ];inline(widget,content,tag);widget.insert('end','\n',tag)
