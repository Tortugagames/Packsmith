"""Read launcher artwork from a locally installed executable, no bundled third-party marks."""
from pathlib import Path
import os,struct,zlib
from . import prism

def rgba_png(width,height,data):
    if not (0<width<=128 and 0<height<=128) or len(data)!=width*height*4:raise ValueError('Invalid icon.')
    def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    rows=b''.join(b'\x00'+data[y*width*4:(y+1)*width*4] for y in range(height))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b'')

def executable_icon(executable):
    if os.name!='nt' or not executable:return None
    p=Path(executable)
    if not p.is_absolute() or p.suffix.lower()!='.exe' or not p.is_file() or any(prism.linked(a) for a in (p,*p.parents)):return None
    try:return _windows_icon(p)
    except (OSError,ValueError,AttributeError):return None

def _windows_icon(path):
    import ctypes as C
    from ctypes import wintypes as W
    shell=C.WinDLL('shell32',use_last_error=True);user=C.WinDLL('user32',use_last_error=True);gdi=C.WinDLL('gdi32',use_last_error=True)
    H=C.c_void_p
    def bind(lib,name,args,result):
        f=getattr(lib,name);f.argtypes=args;f.restype=result;return f
    extract=bind(shell,'ExtractIconExW',[W.LPCWSTR,C.c_int,C.POINTER(H),C.POINTER(H),W.UINT],W.UINT)
    dc_create=bind(gdi,'CreateCompatibleDC',[H],H);dc_delete=bind(gdi,'DeleteDC',[H],W.BOOL)
    dib=bind(gdi,'CreateDIBSection',[H,H,W.UINT,C.POINTER(H),H,W.DWORD],H)
    select=bind(gdi,'SelectObject',[H,H],H);delete=bind(gdi,'DeleteObject',[H],W.BOOL)
    draw=bind(user,'DrawIconEx',[H,C.c_int,C.c_int,H,C.c_int,C.c_int,W.UINT,H,W.UINT],W.BOOL)
    destroy=bind(user,'DestroyIcon',[H],W.BOOL)
    icon=H();dc=bmp=old=None
    try:
        if extract(str(path),0,C.byref(icon),None,1)!=1 or not icon:return None
        dc=dc_create(None)
        if not dc:return None
        size=32;header=C.create_string_buffer(struct.pack('<IiiHHIIiiII',40,size,-size,1,32,0,size*size*4,0,0,0,0))
        bits=H();bmp=dib(dc,C.cast(header,H),0,C.byref(bits),None,0)
        if not bmp or not bits:return None
        old=select(dc,bmp)
        if not old or old==C.c_void_p(-1).value:return None
        C.memset(bits,0,size*size*4)
        if not draw(dc,0,0,icon,size,size,0,None,3):return None
        raw=C.string_at(bits,size*size*4);has_alpha=any(raw[3::4]);pixels=bytearray()
        for b,g,r,a in zip(raw[0::4],raw[1::4],raw[2::4],raw[3::4]):
            if not has_alpha:a=255 if r or g or b else 0
            elif 0<a<255:r,g,b=(min(255,round(x*255/a)) for x in (r,g,b))
            pixels.extend((r,g,b,a))
        return rgba_png(size,size,pixels)
    finally:
        if dc and old and old!=C.c_void_p(-1).value:select(dc,old)
        if bmp:delete(bmp)
        if dc:dc_delete(dc)
        if icon:destroy(icon)
