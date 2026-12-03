"""Explicit, GitHub-release based updates; standalone installer runs after UI exits."""
from __future__ import annotations
import hashlib, json, os, re, shutil, stat, subprocess, sys, tempfile, time, urllib.request, urllib.error, zipfile
from contextlib import contextmanager
from pathlib import Path

DEFAULT_REPO = "Tortugagames/Packsmith"
MAX_BYTES = 64 * 1024 * 1024
ROOT_FILES = {'Packsmith.py', 'START-WINDOWS.bat', 'README.md', 'release-manifest.json'}
REQUIRED = {'Packsmith.py', 'START-WINDOWS.bat', 'packsmith/__init__.py', 'packsmith/core.py', 'packsmith/ui.py', 'packsmith/services.py', 'packsmith/updater.py', 'packsmith/chats.py'}
LEGACY = {'Packsmith.py', 'START-WINDOWS.bat', 'README.md', 'packsmith/__init__.py', 'packsmith/core.py', 'packsmith/ui.py', 'packsmith/services.py', 'tests/test_packsmith.py'}
MANIFEST = 'release-manifest.json'

@contextmanager
def app_lock(path=None):
    """One Packsmith writer per OS account; also held during updates."""
    path=Path(path or (Path(os.environ.get('LOCALAPPDATA') or Path.home()/'.local/share')/'Packsmith'/'app.lock'))
    path.parent.mkdir(parents=True,exist_ok=True)
    f=path.open('a+b'); locked=False
    try:
        f.seek(0,2)
        if f.tell()==0:f.write(b'0');f.flush()
        f.seek(0)
        try:
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
            locked=True
        except OSError:raise RuntimeError('Packsmith läuft bereits oder wird gerade aktualisiert.') from None
        yield
    finally:
        if locked:
            f.seek(0)
            if os.name=='nt':msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
            else:fcntl.flock(f.fileno(),fcntl.LOCK_UN)
        f.close()

def smoke(root):
    p=subprocess.run([sys.executable,'-B',str(root/'Packsmith.py'),'--self-test'],cwd=root,capture_output=True,timeout=30)
    if p.returncode:raise RuntimeError('Die neue Version konnte nicht geladen werden. Update wird zurückgesetzt.')

def version(value):
    m = re.fullmatch(r'v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)', str(value))
    if not m: raise ValueError('Nur stabile Versionen im Format 1.2.3 werden unterstützt.')
    return tuple(map(int, m.groups()))

def repo_name(value):
    s = str(value).strip().rstrip('/')
    s = re.sub(r'^https://github\.com/', '', s, flags=re.I)
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+', s) or s.split('/')[1] in ('.','..'):
        raise ValueError('GitHub-Repository als Besitzer/Name oder https://github.com/Besitzer/Name eingeben.')
    return s

def request(url, limit, timeout=30):
    req = urllib.request.Request(url, headers={'User-Agent':'Packsmith-Updater/1.1', 'Accept':'application/vnd.github+json' if url.startswith('https://api.github.com/') else 'application/octet-stream'})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        if not response.url.startswith('https://'): raise ValueError('Unsichere Weiterleitung.')
        data = response.read(limit+1)
    if len(data)>limit: raise ValueError('Update-Datei ist zu groß.')
    return data

def latest(repo, current):
    repo = repo_name(repo)
    try: r = json.loads(request(f'https://api.github.com/repos/{repo}/releases/latest', 2*1024*1024))
    except urllib.error.HTTPError as e:
        if e.code == 404: raise ValueError('Noch keine öffentliche stabile Release gefunden oder Repository nicht erreichbar.') from e
        raise
    tag = r['tag_name']; v = '.'.join(map(str,version(tag)))
    if r.get('draft') or r.get('prerelease') or version(v)<=version(current): return None
    assets = {x['name']:x for x in r.get('assets',[]) if x.get('state')=='uploaded'}
    filename = f'Packsmith-{v}.zip'
    if filename not in assets: raise ValueError(f'Release enthält nicht {filename}.')
    a=assets[filename]; prefix=f'https://github.com/{repo}/releases/download/{tag}/'
    def url(asset):
        u=asset.get('browser_download_url','')
        if u != prefix+asset['name']: raise ValueError('Unerwartete Download-Adresse.')
        return u
    sha = a.get('digest') or ''
    if sha.startswith('sha256:'): sha=sha[7:]
    else: sha=''
    checksum_url=None
    if not re.fullmatch(r'[a-fA-F0-9]{64}',sha):
        if filename+'.sha256' not in assets: raise ValueError('Release enthält keine SHA-256-Prüfsumme.')
        checksum_url=url(assets[filename+'.sha256']); sha=None
    return {'version':v,'notes':str(r.get('body') or '')[:5000], 'url':url(a),'sha':sha,'checksum_url':checksum_url,'repo':repo}

def download(release):
    sha=release['sha']
    if not sha:
        s=request(release['checksum_url'],4096).decode('ascii').split()
        if not s or not re.fullmatch(r'[a-fA-F0-9]{64}',s[0]): raise ValueError('Ungültige SHA-256-Prüfsumme.')
        sha=s[0]
    data=request(release['url'],MAX_BYTES,90)
    if hashlib.sha256(data).hexdigest()!=sha.lower(): raise ValueError('Download-Prüfsumme stimmt nicht. Update abgebrochen.')
    return data

def allowed(name):
    return name in ROOT_FILES or bool(re.fullmatch(r'(?:packsmith|tests)/[a-zA-Z_][a-zA-Z0-9_]*\.py',name))

def parse_manifest(data):
    m=json.loads(data); version(m['version']); files=m['files']
    if not isinstance(files,dict) or not REQUIRED <= set(files) or MANIFEST in files or len(files)>100 or any(not allowed(k) or not isinstance(v,str) or not re.fullmatch(r'[a-f0-9]{64}',v) for k,v in files.items()):
        raise ValueError('Ungültiges Update-Manifest.')
    if len({k.casefold() for k in files})!=len(files): raise ValueError('Mehrdeutige Dateinamen.')
    return m

def unpack(data, current, expected=None):
    import io
    if len(data)>MAX_BYTES: raise ValueError('Update zu groß.')
    files={}; seen=set(); total=0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if len(z.infolist())>150: raise ValueError('Zu viele Archiveinträge.')
        for entry in z.infolist():
            n=entry.filename
            if entry.is_dir():
                if n not in ('Packsmith/','Packsmith/packsmith/','Packsmith/tests/'): raise ValueError('Unerwarteter Archivordner.')
                continue
            if not n.startswith('Packsmith/') or not allowed(n[10:]) or stat.S_ISLNK(entry.external_attr>>16): raise ValueError('Unerlaubte Datei im Update: '+n)
            n=n[10:]; total+=entry.file_size
            if n.casefold() in seen or total>MAX_BYTES: raise ValueError('Mehrdeutiges oder zu großes Archiv.')
            seen.add(n.casefold()); files[n]=z.read(entry)
    m=parse_manifest(files[MANIFEST]); v=m['version']
    if version(v)<=version(current) or (expected and version(v)!=version(expected)): raise ValueError('Update-Version passt nicht oder ist nicht neuer.')
    if set(files)!=set(m['files'])|{MANIFEST}: raise ValueError('Dateiliste stimmt nicht mit Manifest überein.')
    for name, sha in m['files'].items():
        if hashlib.sha256(files[name]).hexdigest()!=sha: raise ValueError('Prüfsumme stimmt nicht: '+name)
    if not re.fullmatch(r"__version__\s*=\s*['\"]"+re.escape(v)+r"['\"]\s*",files['packsmith/__init__.py'].decode('utf-8')): raise ValueError('Versionsdatei stimmt nicht.')
    for name, content in files.items():
        if name.endswith('.py'): compile(content,name,'exec')
    return v, files

def checked_path(root, name):
    if not allowed(name): raise ValueError('Nicht verwaltete Datei.')
    p=root/name
    for a in (p,*p.parents):
        if a==root: break
        if a.is_symlink() or (hasattr(a,'is_junction') and a.is_junction()) or (os.name=='nt' and a.exists() and getattr(a.lstat(),'st_file_attributes',0)&0x400): raise ValueError('Verknüpfung im Programmordner: '+str(a))
    if not p.resolve().is_relative_to(root): raise ValueError('Datei außerhalb des Programmordners.')
    return p

def replace_file(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd, tmp=tempfile.mkstemp(prefix='.packsmith-update-',dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f: f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def install(root, data, current, expected, recovery, validate=None):
    root=Path(root).resolve(strict=True); recovery=Path(recovery)
    if not (root/'Packsmith.py').is_file(): raise ValueError('Packsmith-Installation fehlt.')
    v, files=unpack(data,current,expected)
    oldmanifest=checked_path(root,MANIFEST)
    old=set(parse_manifest(oldmanifest.read_bytes())['files'])|{MANIFEST} if oldmanifest.exists() else LEGACY.copy()
    if oldmanifest.exists() and version(parse_manifest(oldmanifest.read_bytes())['version'])!=version(current): raise ValueError('Installierte Version hat sich geändert.')
    targets=set(files)|old; existing={}
    for name in sorted(targets):
        p=checked_path(root,name)
        if p.exists():
            if not p.is_file() or name not in old: raise ValueError('Unverwaltete Datei würde überschrieben: '+name)
            existing[name]=p.read_bytes()
    # Temporäre Sicherung; nur Programmdateien. Bei Erfolg vollständig entfernt.
    recovery.mkdir(parents=True,exist_ok=True)
    for name, content in existing.items():
        p=recovery/name; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(content)
    (recovery/'restore.json').write_text(json.dumps({'root':str(root),'existing':sorted(existing),'targets':sorted(targets)}),encoding='utf-8')
    changed=[]
    try:
        for name in sorted(targets,key=lambda x:(x==MANIFEST,x=='packsmith/__init__.py',x)):
            p=checked_path(root,name)
            if name in files: replace_file(p,files[name]); changed.append(name)
            elif p.exists(): p.unlink(); changed.append(name)
        # Avoid stale bytecode after same-size changes within one second.
        for folder in (root/'packsmith',root/'tests'):
            cache=folder/'__pycache__'
            if cache.is_dir() and not cache.is_symlink() and not (getattr(cache.lstat(),'st_file_attributes',0)&0x400):
                for p in cache.glob('*.pyc'):
                    if p.is_file() and not p.is_symlink(): p.unlink()
        if validate:validate(root)
    except BaseException:
        errors=[]
        for name in reversed(changed):
            try:
                p=checked_path(root,name)
                if name in existing: replace_file(p,existing[name])
                else: p.unlink(missing_ok=True)
            except Exception as e: errors.append(str(e))
        if errors: raise RuntimeError(f'Rollback unvollständig. Sicherung: {recovery}. '+ '; '.join(errors))
        raise
    return v

def wait_parent(pid):
    if os.name=='nt':
        import ctypes
        k=ctypes.WinDLL('kernel32',use_last_error=True); k.OpenProcess.argtypes=[ctypes.c_ulong,ctypes.c_int,ctypes.c_ulong]; k.OpenProcess.restype=ctypes.c_void_p
        k.WaitForSingleObject.argtypes=[ctypes.c_void_p,ctypes.c_ulong]; k.WaitForSingleObject.restype=ctypes.c_ulong; k.CloseHandle.argtypes=[ctypes.c_void_p]
        h=k.OpenProcess(0x00100000,False,pid)
        if not h:
            if ctypes.get_last_error()==87: return
            raise OSError('Packsmith-Prozess konnte nicht geprüft werden.')
        try:
            if k.WaitForSingleObject(h,60000)!=0: raise TimeoutError('Packsmith wurde nicht rechtzeitig geschlossen.')
        finally: k.CloseHandle(h)
    else:
        for _ in range(600):
            try: os.kill(pid,0)
            except ProcessLookupError: return
            time.sleep(.1)
        raise TimeoutError('Packsmith wurde nicht rechtzeitig geschlossen.')

def handoff(root, data, current, expected):
    unpack(data,current,expected)
    temp=Path(tempfile.mkdtemp(prefix='packsmith-update-'))
    try:
        (temp/'update.zip').write_bytes(data); shutil.copy2(Path(__file__).with_name('recovery.py'),temp/'install.py')
        subprocess.Popen([sys.executable,str(temp/'install.py'),'--apply',str(root),current,expected,str(os.getpid())],cwd=temp)
    except BaseException: shutil.rmtree(temp,ignore_errors=True); raise

def helper():
    root,current,expected,pid=sys.argv[2:]; work=Path(__file__).resolve().parent
    try:
        wait_parent(int(pid))
        with app_lock():install(root,(work/'update.zip').read_bytes(),current,expected,work/'backup',validate=smoke)
    except Exception as e:
        try:
            import tkinter as tk
            from tkinter import messagebox
            r=tk.Tk(); r.withdraw(); messagebox.showerror('Packsmith-Update',f'Update fehlgeschlagen: {e}\nTemporäre Sicherung (falls erstellt): {work}'); r.destroy()
        except Exception: print(e,file=sys.stderr)
        return
    # Leave cwd before deleting temporary files on Windows.
    os.chdir(root); shutil.rmtree(work,ignore_errors=True)
    subprocess.Popen([sys.executable,str(Path(root)/'Packsmith.py')],cwd=root)

if __name__=='__main__' and len(sys.argv)==6 and sys.argv[1]=='--apply': helper()
