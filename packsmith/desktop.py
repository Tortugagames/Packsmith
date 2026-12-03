"""Windows integration, independent of the update-managed program files."""
from pathlib import Path
import base64, os, struct, subprocess, sys, re
from .core import APP_DIR, atomic_write


def icon_bytes(size=48):
    """An original, high-contrast Packsmith mark, rendered as a Windows ICO."""
    # Three faces of a stylised block, on a warm ivory tile.
    def inside(x,y,points):
        sign=[]
        for (ax,ay),(bx,by) in zip(points,points[1:]+points[:1]):
            sign.append((bx-ax)*(y-ay)-(by-ay)*(x-ax))
        return all(v>=0 for v in sign) or all(v<=0 for v in sign)
    faces=[([(24,7),(40,16),(24,25),(8,16)],(183,202,165)), ([(8,18),(23,27),(23,42),(8,33)],(70,91,70)), ([(25,27),(40,18),(40,33),(25,42)],(177,145,98))]
    pixels=bytearray()
    for y in reversed(range(size)):
        for x in range(size):
            xx=(x+.5)*48/size; yy=(y+.5)*48/size
            rgb=(249,244,232); alpha=255
            if (xx<3 or xx>45) and (yy<3 or yy>45):alpha=0
            for poly,color in faces:
                if inside(xx,yy,poly):rgb=color
            pixels.extend((*reversed(rgb),alpha))
    mask=bytes(((size+31)//32)*4*size)
    bmp=struct.pack('<IiiHHIIiiII',40,size,size*2,1,32,0,len(pixels),0,0,0,0)+pixels+mask
    return struct.pack('<HHHBBBBHHII',0,1,1,size,size,0,0,1,32,len(bmp),22)+bmp


def icon_path():
    p=APP_DIR/'packsmith.ico'; data=icon_bytes()
    if not p.exists() or p.read_bytes()!=data:atomic_write(p,data)
    return p


def pythonw():
    p=Path(sys.executable)
    if p.name.lower()=='pythonw.exe' and p.is_file():return p
    w=p.with_name('pythonw.exe')
    if not w.is_file():raise RuntimeError('pythonw.exe fehlt. Bitte Python mit Tcl/Tk installieren.')
    return w


def app_id():
    if os.name=='nt':
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('Tortugagames.Packsmith')


def apply_icon(window):
    if os.name=='nt':window.iconbitmap(default=str(icon_path()))


def shortcut(root, name="Packsmith"):
    if os.name!='nt':raise ValueError('Startmenü-Verknüpfungen sind nur unter Windows verfügbar.')
    if not re.fullmatch(r'[A-Za-z0-9-]{1,70}',name):raise ValueError('Ungültiger Verknüpfungsname.')
    root=Path(root).resolve(strict=True); target=pythonw(); script=root/'Packsmith.py'
    if not script.is_file():raise ValueError('Packsmith.py fehlt.')
    icon=icon_path()
    # Use the Windows known folder, not a hard-coded localised path. Paths travel as environment data.
    code=r'''$ErrorActionPreference='Stop'
$dir=[Environment]::GetFolderPath('Programs')
if (-not $dir) { throw 'Startmenü nicht verfügbar' }
[IO.Directory]::CreateDirectory($dir) | Out-Null
$path=Join-Path $dir ($env:PACKSMITH_LINK_NAME+'.lnk')
$s=(New-Object -ComObject WScript.Shell).CreateShortcut($path)
$s.TargetPath=$env:PACKSMITH_LINK_PY
$s.Arguments='"'+$env:PACKSMITH_LINK_SCRIPT+'"'
$s.WorkingDirectory=$env:PACKSMITH_LINK_ROOT
$s.IconLocation=$env:PACKSMITH_LINK_ICON+',0'
$s.Description='Packsmith Minecraft Studio'
$s.Save()
[Console]::OutputEncoding=[Text.Encoding]::UTF8
[Console]::WriteLine($path)
'''
    env={**os.environ,'PACKSMITH_LINK_PY':str(target),'PACKSMITH_LINK_SCRIPT':str(script),'PACKSMITH_LINK_ROOT':str(root),'PACKSMITH_LINK_ICON':str(icon),'PACKSMITH_LINK_NAME':name}
    result=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-EncodedCommand',base64.b64encode(code.encode('utf-16le')).decode('ascii')],env=env,capture_output=True,timeout=20,creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:raise RuntimeError('Windows konnte die Startmenü-Verknüpfung nicht erstellen.')
    path=Path(result.stdout.decode('utf-8-sig').strip())
    if not path.is_file():raise RuntimeError('Startmenü-Verknüpfung nicht gefunden.')
    return path
