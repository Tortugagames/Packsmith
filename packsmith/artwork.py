"""Local PNG artwork, kept separate from AI context and the application."""
from pathlib import Path
import hashlib, json, zipfile, struct, tomllib, re
from .core import APP_DIR, atomic_write

def valid_png(data):
    if len(data)>800000 or len(data)<33 or data[:8]!=b'\x89PNG\r\n\x1a\n' or data[12:16]!=b'IHDR':return False
    w,h=struct.unpack('>II',data[16:24])
    return 0<w<=512 and 0<h<=512

def mod_icon(path):
    try:
        p=Path(path); st=p.stat()
        key=hashlib.sha256((str(p.resolve())+'|'+str(st.st_mtime_ns)+'|'+str(st.st_size)).encode()).hexdigest()
        target=APP_DIR/'local-icons'/(key+'.png')
        if target.is_file():return str(target)
        with zipfile.ZipFile(p) as z:
            names=set(z.namelist()); candidates=[]
            def read_meta(name):
                return z.read(name).decode('utf-8-sig') if name in names and z.getinfo(name).file_size<=512000 else ''
            if 'fabric.mod.json' in names:
                icon=json.loads(read_meta('fabric.mod.json')).get('icon')
                if isinstance(icon,dict):candidates.extend(v for k,v in sorted(icon.items(),key=lambda x:int(x[0]) if x[0].isdigit() else 0,reverse=True))
                else:candidates.append(icon)
            if 'quilt.mod.json' in names:
                icon=json.loads(read_meta('quilt.mod.json')).get('quilt_loader',{}).get('metadata',{}).get('icon')
                if isinstance(icon,str):candidates.append(icon)
                elif isinstance(icon,dict):candidates.extend(icon.values())
            for name in ('META-INF/neoforge.mods.toml','META-INF/mods.toml'):
                if name in names:
                    candidates.extend(x.get('logoFile') for x in tomllib.loads(read_meta(name)).get('mods',[]))
            if 'mcmod.info' in names:
                obj=json.loads(read_meta('mcmod.info')); rows=obj if isinstance(obj,list) else obj.get('modList',[])
                candidates.extend(x.get('logoFile') for x in rows)
            candidates.extend(['logo.png','icon.png','pack.png'])
            for name in candidates:
                if not isinstance(name,str):continue
                name=name.lstrip('/')
                if name not in names or not name.lower().endswith('.png') or z.getinfo(name).file_size>800000:continue
                data=z.read(name)
                if valid_png(data):
                    atomic_write(target,data)
                    return str(target)
    except (OSError,ValueError,TypeError,AttributeError,KeyError,zipfile.BadZipFile,RuntimeError):pass
    return None

def trim_cache():
    try:
        for folder in ('local-icons','mod-icons'):
            paths=sorted((APP_DIR/folder).glob('*.png'),key=lambda p:p.stat().st_mtime,reverse=True)
            for p in paths[150:]:p.unlink(missing_ok=True)
    except OSError:pass

def instance_icon(root):
    root=Path(root)
    candidates=[]
    for p in (root,root.parent):
        candidates.extend(p/n for n in ('icon.png','pack.png','instance.png'))
        try:
            cfg=p/'instance.cfg'
            if cfg.stat().st_size>100000:continue
            match=re.search(r'^iconKey\s*=\s*([A-Za-z0-9_.-]+)\s*$',cfg.read_text(encoding='utf-8-sig'),re.M)
            if match:
                key=match.group(1)
                if key not in ('.','..'):
                    candidates.extend([p.parent.parent/'icons'/(key+'.png'),p/(key+'.png')])
        except (OSError,UnicodeError):pass
    for p in candidates:
        try:
            if p.is_file() and not p.is_symlink() and p.stat().st_size<=800000 and valid_png(p.read_bytes()):return str(p)
        except OSError:pass
    return None
