"""Packsmith Recovery – standalone, standard-library only. No imports from Packsmith."""
from __future__ import annotations
import base64, hashlib, io, json, os, re, shutil, stat, subprocess, sys, tempfile, time, urllib.request, urllib.parse, urllib.error, zipfile, threading, queue
from contextlib import contextmanager
from pathlib import Path

RECOVERY_VERSION = '1.0.0'
DEFAULT_REPO = 'Tortugagames/Packsmith'
MAX_BYTES = 64 * 1024 * 1024
ROOT_FILES = {'Packsmith.py','START-WINDOWS.bat','README.md','release-manifest.json'}
REQUIRED = {'Packsmith.py','START-WINDOWS.bat','packsmith/__init__.py','packsmith/core.py','packsmith/ui.py','packsmith/services.py','packsmith/updater.py','packsmith/chats.py'}
MANIFEST = 'release-manifest.json'
DATA_DIR = Path(os.environ.get('LOCALAPPDATA') or Path.home()/'.local/share')/'Packsmith'
RECOVERY_DIR = DATA_DIR.with_name('Packsmith-Recovery')
KNOWN = {"Packsmith.py":["74c434cd73581646962a86b94b5d0bd20960b894","80d2520fd688c7d75a51c33e5135bf2d06356696"],"README.md":["fd2a02a2732adebe261b07ece71364575fa1e326","0604055048736588b3eeab4e13166dce8feaf618","5e9f9e9d1872f985ddb4ebcb942cb91da1ce1f14","dfbc4bab098fbf36f2dedbe5f5474e4d75beaeaf","3424b03c76200c0d8a095d068657067a34f0bac1","c1d294b2eafb11a10c0fd5ee2c3e73a3a109d800","e8ac9702ba9ee2eda5ff9912f9f8c3778f51cd9e","9900e3013b1d3a2122fc343e480239e59d066e47","7146900d19f38a01e1c000559c25faaf2f53c757"],"START-WINDOWS.bat":["fdb8e77d93f3747b9ad326ad59f72445bd05ac33"],"packsmith/__init__.py":["48c2f6b0b33d8352c130e2af01de0dbb1ffab2d1","0e1a38d3c2dcca22c1f67c1c79d862a0189959dd","bb64aa4720b39c02e4e7d5e40fa59130dbc5b253","bcd8d54efbdf77c600688125d50c9cc4a4a801c1","51ed7c486cb0cf770abbe77cbfe470896a06893f","77f1c8e63c9e11b968a1e66b0efebd57ee2a9240","96e3ce8d9fefc0cff5d4c6d50910be6302b6ab81","19b4f1d6059df250d910fb85ab3ff5bc562489d1","58d478ab160be0a838dab2d6ce9a15ce6d80b07b"],"packsmith/artwork.py":["ec5b0920767e9a7e0da93c3ff507439038eb4f5a"],"packsmith/attachments.py":["1d0830ab34dc1414610ecbbe4563874ff39918a3"],"packsmith/chat_format.py":["9d3f50e7ccfe3c889cd507ef1928000ed5254273","ea0f55aa6e71ef98199f14d69bcf19a4bb7d09f2","05e714df93336084bfaa40da5615f559cdebb399"],"packsmith/chatgpt.py":["8c9b218e781b58831609287593f8604024ff6738","f05d1cb891176a713b6b4a7b48005d11d791db66","692f91f47f99079e77b9caa1f5893b9e2d3d9820"],"packsmith/chats.py":["707809b18a47e1ae5cb15534e6ba09bb4d965b4a","67ddad82d496689edb6b581b29f274c853afa51e","5fa281c8983b7683d0454c57d7a87cb78834854d","6c4f69defd460ae8ef24f29de6a6d6fc0cc3c484","07b4e0b02dc609580bc372221527095ea49f5409"],"packsmith/core.py":["2d1d056d5ace77d85112cb72bd3d871323a1051e","200f48ba820b6fe607ee7983957155f51e1e7031","7cb8e0d347956fd1ddc8c070d798f6a7e2751d93","a0d624aabc61bdf9abdae12e8805d201b174be33"],"packsmith/credentials.py":["d8598450fab102507c8aa5ae6cdd33255104d866"],"packsmith/design.py":["35ab12d78dcf124289e6257f231b21aa09faad8f"],"packsmith/desktop.py":["38514359460a8f32fc477943250c8dbf853ea257"],"packsmith/knowledge.py":["2d3e812c60f62144c136cbd3fe53ae647ef08a95","05d511e18d142a60283f8d32dbb829052d73d84e"],"packsmith/services.py":["a0c4c403624636a1399e6390e3f575c86c4a20f0","0352934ba74345a4ad9872fe42f163f6805ef267","df96af1acc837bc830705191c9dcebf7d03dbeb9","7c015d428788d763dfbbc47b42c3cfa058fdf336","7cabf2d886fc2cc87f67c5bf3d603de0f150760b","fa37add7e743508be9ef47e43f6a299500e1bb3c","735c8b11329675c1cbf94aad0e2ae425c0184248","4fc28d6f53cb0807ee9303db6971b088132afa28"],"packsmith/ui.py":["2431f816f1e93608f220bca5e7c8122f30bc5141","b45e9054f44f03350fcc2de384f7f271754d2abf","08f8ff76761f64c08cbee852338b945f90929504","06b33d52ecaaf43e0bed7c306f396a037c79748d","5aff576cd0bd53f14b00587a18f2b46cb586914d","719fce73eeca89522c95275cabfda80616a42951","ca5040652d3b99f79c3c37aacedb3a0bb375b6e1","0491bdcd5241daeb7a59022403e618669eadb60a"],"packsmith/updater.py":["a844fd2c38b9b688094f5a42f9abf0be0024f8c2"],"tests/test_chatgpt.py":["7249d05d71f81b001b980a8c3d45697fe85cd0b4"],"tests/test_experience.py":["55e0ae254d9b54504e60bf3660645d123e89a2df","2afea06a271859adc8257d128dcceb38bbf92cf6"],"tests/test_foundation.py":["4597b79ee0aee01a4700e771b91384a2606f6267","07fec78b1e3ed5157b23bfe77b773cf0719e5338"],"tests/test_hotfix.py":["bee3dabe36819a27d45a7cc050c296eb4d4135c2"],"tests/test_interface.py":["85e04128b7b07c8d055df798e7a447c2b9720427","581f451f77b756011fc0077dfc20b97f03b2b83d","6c17d253800652fe4e72067d3ff35122eb156168","d09c22e08a791fb36ab6bfd51dda82d0d3fea5c3"],"tests/test_packsmith.py":["ddba2db7abfb0d6aa5b8b279460c34cb6df17a6f","7ca5864bffa0361847c618b9d21965eb8a6203d5"],"tests/test_review.py":["bd1f649f3d1dcfad0981aed0b752d30c707da94f","4de8496d409e37fabc9f3ac34097c87bf34bfc4c"],"tests/test_studio.py":["81062d5ed7d3f63eca3987186aed65927c9b14c7","fb3d187c893f601259743eb732a70c6f0f7000a1"],"tests/test_updates.py":["e7a978c92307868e58ffe7c2e2798bd184b0f6a1"],"packsmith/usage.py":["65d6f6d5835d14a0fa60f8a7678d20a8cdff221b"]}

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

def version(value):
    m = re.fullmatch(r'v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)', str(value))
    if not m: raise ValueError('Nur stabile Versionen im Format 1.2.3 werden unterstützt.')
    return tuple(map(int, m.groups()))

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
    root=Path(root).resolve()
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


def sha(data):
    return hashlib.sha256(data).hexdigest()

def known_blob(name,data):
    if name not in KNOWN:return False
    return hashlib.sha1(('blob '+str(len(data))+'\0').encode()+data).hexdigest() in KNOWN[name]

def is_link(p):
    return p.is_symlink() or bool(p.exists() and getattr(p.lstat(),'st_file_attributes',0)&0x400)

def root_path(value):
    p=Path(value).expanduser().absolute()
    if any(is_link(a) for a in (p,*p.parents)):raise ValueError('Verknüpfungen als Installationspfad werden nicht unterstützt.')
    p=p.resolve(strict=True)
    if not p.is_dir():raise ValueError('Bitte den Packsmith-Programmordner wählen.')
    for protected in (DATA_DIR.resolve(),RECOVERY_DIR.resolve()):
        if p==protected or p.is_relative_to(protected) or protected.is_relative_to(p):
            raise ValueError('Programmordner und persönliche Daten müssen getrennt sein.')
    if not ((p/'Packsmith.py').is_file() or (p/MANIFEST).is_file() or (p/'packsmith'/'__init__.py').is_file()):
        raise ValueError('Keine Packsmith-Installation erkannt. Wähle den Ordner mit Packsmith.py.')
    return p

def read_file(root,name):
    p=checked_path(root,name)
    if not p.exists():return None
    if not p.is_file() or p.stat().st_size>MAX_BYTES:raise ValueError('Unerwartete Datei: '+name)
    return p.read_bytes()

def local_manifest(root):
    raw=read_file(root,MANIFEST)
    if raw is None:return None
    try:return parse_manifest(raw)
    except (ValueError,KeyError,TypeError,AttributeError):return None

def inspect(root):
    root=root_path(root);m=local_manifest(root)
    raw=read_file(root,'packsmith/__init__.py') or b''
    match=re.fullmatch(rb"__version__\s*=\s*['\"]([0-9]+\.[0-9]+\.[0-9]+)['\"]\s*",raw)
    code=match[1].decode() if match else 'unbekannt'
    problems=[]
    if not m:problems.append('Manifest fehlt oder ist ungültig.')
    else:
        if m['version']!=code:problems.append('Versionsdatei und Manifest widersprechen sich.')
        for name,digest in m['files'].items():
            b=read_file(root,name)
            if b is None:problems.append('Fehlt: '+name)
            elif sha(b)!=digest:problems.append('Abweichend: '+name)
    tracked=set(m['files']) if m else set()
    for name in sorted(set(KNOWN)-tracked):
        b=read_file(root,name)
        if b is not None and known_blob(name,b):problems.append('Alte Programmdatei: '+name)
    return {'version':code,'manifest':m['version'] if m else 'unbekannt','problems':problems}

class GitHubRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        p=urllib.parse.urlsplit(newurl)
        if p.scheme!='https' or p.netloc not in {'github.com','api.github.com','release-assets.githubusercontent.com','objects.githubusercontent.com','github-releases.githubusercontent.com'}:
            raise ValueError('Unerwartete Download-Weiterleitung.')
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def request(url,limit,timeout=30):
    p=urllib.parse.urlsplit(url)
    if p.scheme!='https' or p.netloc not in {'github.com','api.github.com'}:raise ValueError('Unerlaubte Downloadquelle.')
    req=urllib.request.Request(url,headers={'User-Agent':'Packsmith-Recovery/'+RECOVERY_VERSION,'Accept':'application/vnd.github+json' if p.netloc=='api.github.com' else 'application/octet-stream'})
    with urllib.request.build_opener(GitHubRedirect()).open(req,timeout=timeout) as response:
        data=response.read(limit+1)
    if len(data)>limit:raise ValueError('Download zu groß.')
    return data

def release_info(r):
    if r.get('draft') or r.get('prerelease'):return None
    tag=r.get('tag_name','')
    try:v='.'.join(map(str,version(tag)))
    except ValueError:return None
    filename=f'Packsmith-{v}.zip'
    assets={a['name']:a for a in r.get('assets',[]) if a.get('state')=='uploaded'}
    a=assets.get(filename)
    if not a:return None
    prefix=f'https://github.com/{DEFAULT_REPO}/releases/download/{tag}/'
    def url(asset):
        if asset.get('browser_download_url')!=prefix+asset['name']:raise ValueError('Unerwartete Release-Adresse.')
        return asset['browser_download_url']
    digest=a.get('digest') or ''
    digest=digest[7:].lower() if re.fullmatch(r'sha256:[a-fA-F0-9]{64}',digest) else None
    checksum=assets.get(filename+'.sha256')
    if not digest and not checksum:return None
    return {'version':v,'url':url(a),'sha':digest,'checksum_url':url(checksum) if checksum else None,'size':a.get('size',0)}

def releases():
    out={}
    for page in range(1,21):
        rows=json.loads(request(f'https://api.github.com/repos/{DEFAULT_REPO}/releases?per_page=100&page={page}',8*1024*1024))
        if not isinstance(rows,list):raise ValueError('GitHub-Release-Liste nicht verfügbar.')
        for row in rows:
            info=release_info(row)
            if info:out[info['version']]=info
        if len(rows)<100:break
    return sorted(out.values(),key=lambda x:version(x['version']),reverse=True)

def checksum(text):
    parts=text.decode('ascii').split()
    if not parts or not re.fullmatch(r'[a-fA-F0-9]{64}',parts[0]):raise ValueError('Ungültige SHA-256-Prüfsumme.')
    return parts[0].lower()

def download(info):
    digest=info['sha'] or checksum(request(info['checksum_url'],4096))
    data=request(info['url'],MAX_BYTES,90)
    if sha(data)!=digest:raise ValueError('Download-Prüfsumme stimmt nicht.')
    unpack(data,'0.0.0',info['version'])
    return data

def offline(path):
    p=Path(path);side=Path(str(p)+'.sha256')
    if not p.is_file() or p.stat().st_size>MAX_BYTES or not side.is_file() or side.stat().st_size>4096:
        raise ValueError('ZIP und passende .zip.sha256-Datei müssen nebeneinander liegen.')
    data=p.read_bytes()
    if sha(data)!=checksum(side.read_bytes()):raise ValueError('Lokale ZIP-Prüfsumme stimmt nicht.')
    return data

def preview(root,data,expected=None):
    root=root_path(root);v,files=unpack(data,'0.0.0',expected)
    m=local_manifest(root);old=m['files'] if m else {}
    replace=[];remove=[];preserve=[];conflicts=[]
    for name in sorted(set(KNOWN)|set(old)|set(files)):
        b=read_file(root,name)
        if name in files:
            if b!=files[name]:
                replace.append(name)
                if b is not None and name!=MANIFEST and not known_blob(name,b) and sha(b)!=old.get(name):
                    conflicts.append(name)
        elif b is not None:
            if known_blob(name,b) or sha(b)==old.get(name):remove.append(name)
            else:preserve.append(name)
    fingerprints={name:sha(b) if b is not None else None for name in set(replace)|set(remove) if (b:=read_file(root,name)) is not None}
    return {'version':v,'replace':replace,'remove':remove,'preserve':preserve,'conflicts':conflicts,'fingerprints':fingerprints}

def transaction_path(root):
    if any(is_link(a) for a in (RECOVERY_DIR,*RECOVERY_DIR.parents)):raise ValueError('Verknüpfung im Recovery-Ordner.')
    return RECOVERY_DIR.resolve()/'transactions'/sha(os.path.normcase(str(Path(root).resolve())).encode())[:32]

def clear_cache(root):
    for folder in (root/'packsmith',root/'tests'):
        cache=folder/'__pycache__'
        if is_link(folder) or is_link(cache):raise ValueError('Verknüpfung im Programmcache.')
        if cache.is_dir():
            for p in cache.glob('*.pyc'):
                if p.is_file() and not is_link(p):p.unlink()

def smoke(root):
    # This tests imports, not a fully interactive Windows UI startup.
    exe=Path(sys.executable)
    if os.name=='nt' and exe.name.lower()=='pythonw.exe' and exe.with_name('python.exe').is_file():exe=exe.with_name('python.exe')
    proc=subprocess.run([str(exe),'-B',str(root/'Packsmith.py'),'--self-test'],cwd=root,capture_output=True,timeout=35,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if proc.returncode:raise RuntimeError('Import-Selbsttest fehlgeschlagen.')

def rollback(root,journal):
    root=root_path(root);journal=Path(journal).absolute()
    if not journal.is_dir() or any(is_link(a) for a in (journal,*journal.parents)):raise ValueError('Keine sichere Sicherung vorhanden.')
    journal=journal.resolve(strict=True)
    if is_link(journal/'journal.json') or is_link(journal/'backup'):raise ValueError('Verknüpfung in der Sicherung.')
    raw=(journal/'journal.json').read_bytes()
    if len(raw)>1024*1024:raise ValueError('Sicherungsmanifest zu groß.')
    record=json.loads(raw)
    if not isinstance(record.get('root'),str) or Path(record['root']).resolve()!=root or not isinstance(record.get('files'),dict) or len(record['files'])>200:raise ValueError('Sicherung passt nicht zur Installation.')
    restore={}
    for name,digest in record['files'].items():
        checked_path(root,name)
        if digest is None:restore[name]=None
        else:
            p=checked_path(journal/'backup',name)
            if not isinstance(digest,str) or not p.is_file() or p.stat().st_size>MAX_BYTES:raise ValueError('Sicherung unvollständig.')
            b=p.read_bytes()
            if sha(b)!=digest:raise ValueError('Sicherungsdatei beschädigt: '+name)
            restore[name]=b
    for name,b in sorted(restore.items(),key=lambda kv:(kv[0]==MANIFEST,kv[0]=='packsmith/__init__.py',kv[0])):
        p=checked_path(root,name)
        if b is None:p.unlink(missing_ok=True)
        else:replace_file(p,b)
    clear_cache(root)
    shutil.rmtree(journal)

def install(root,data,expected=None,*,allow_conflicts=False,validate=smoke,journal=None,approved=None):
    """Caller must hold the shared application lock. Only exact app paths are touched."""
    root=root_path(root);journal=Path(journal or transaction_path(root)).absolute()
    if any(is_link(a) for a in (journal,*journal.parents)):raise ValueError('Verknüpfung im Recovery-Ordner.')
    journal=journal.resolve()
    if journal.exists():raise RuntimeError('Unvollständige Reparatur vorhanden. Zuerst Sicherung wiederherstellen.')
    plan=preview(root,data,expected)
    if approved is not None and plan!=approved:raise RuntimeError('Dateizustand hat sich geändert. Bitte erneut prüfen.')
    if plan['conflicts'] and not allow_conflicts:raise ValueError('Abweichende Dateien benötigen ausdrückliche Bestätigung: '+', '.join(plan['conflicts']))
    v,files=unpack(data,'0.0.0',plan['version'])
    targets=set(plan['replace'])|set(plan['remove'])
    if not targets:
        clear_cache(root)
        if validate:validate(root)
        return plan
    existing={name:read_file(root,name) for name in targets}
    if sum(len(b) for b in existing.values() if b is not None)>MAX_BYTES:raise ValueError('Sicherung zu groß.')
    if any(is_link(a) for a in (journal.parent,*journal.parent.parents)):raise ValueError('Verknüpfung im Recovery-Ordner.')
    journal.parent.mkdir(parents=True,exist_ok=True)
    # Prepare the complete journal before touching the installation. Atomic rename
    # distinguishes a finished journal from a crash during backup creation.
    staging=Path(tempfile.mkdtemp(prefix='prepare-',dir=journal.parent))
    try:
        for name,b in existing.items():
            if b is not None:replace_file(staging/'backup'/name,b)
        replace_file(staging/'journal.json',json.dumps({'root':str(root),'files':{n:sha(b) if b is not None else None for n,b in existing.items()}},indent=2).encode())
        os.replace(staging,journal)
    finally:
        if staging.exists():shutil.rmtree(staging,ignore_errors=True)
    try:
        for name in sorted(targets,key=lambda x:(x==MANIFEST,x=='packsmith/__init__.py',x)):
            p=checked_path(root,name)
            if name in files:replace_file(p,files[name])
            else:p.unlink(missing_ok=True)
        clear_cache(root)
        for name,b in files.items():
            if read_file(root,name)!=b:raise RuntimeError('Integritätsprüfung fehlgeschlagen: '+name)
        if validate:validate(root)
    except BaseException as e:
        try:rollback(root,journal)
        except Exception as failure:raise RuntimeError(f'Reparatur und Wiederherstellung fehlgeschlagen. Sicherung: {journal}. {failure}') from e
        raise
    shutil.rmtree(journal)
    return plan

def windowless_python():
    exe=Path(sys.executable)
    if os.name=='nt' and exe.with_name('pythonw.exe').is_file():return str(exe.with_name('pythonw.exe'))
    return str(exe)

def launch(root,safe=False):
    root=root_path(root)
    if transaction_path(root).exists():raise RuntimeError('Zuerst die unterbrochene Reparatur wiederherstellen.')
    status=inspect(root)
    if any(not p.startswith('Alte Programmdatei: ') for p in status['problems']):raise ValueError('Installation ist nicht vollständig. Bitte zuerst reparieren.')
    if version(status['version'])<(1,4,0):raise ValueError('Diese Archivversion verwendet die separate kostenpflichtige KI-API. Nicht über Recovery starten.')
    if safe and version(status['version'])<(1,7,1):raise ValueError('Sicherer Start ist erst ab 1.7.1 verfügbar.')
    subprocess.Popen([windowless_python(),str(root/'Packsmith.py')]+(['--safe-mode'] if safe else []),cwd=root,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))

def install_copy():
    if any(is_link(a) for a in (RECOVERY_DIR,*RECOVERY_DIR.parents)):raise ValueError('Verknüpfung im Recovery-Ordner.')
    RECOVERY_DIR.mkdir(parents=True,exist_ok=True)
    target=RECOVERY_DIR/'Packsmith-Recovery.pyw'
    source=Path(__file__).resolve()
    if is_link(target):raise ValueError('Recovery-Datei ist eine Verknüpfung.')
    if target.resolve()!=source:
        if target.exists() and target.read_bytes()!=source.read_bytes():
            old=re.search(rb"^RECOVERY_VERSION = '([0-9.]+)'",target.read_bytes(),re.M)
            if not old:raise ValueError('Vorhandene Recovery-Datei ist unbekannt.')
            if version(old[1].decode())>version(RECOVERY_VERSION):return target
        replace_file(target,source.read_bytes())
    return target

def shortcut():
    if os.name!='nt':raise ValueError('Startmenü nur unter Windows.')
    target=install_copy()
    code=r"""$ErrorActionPreference='Stop'
$dir=[Environment]::GetFolderPath('Programs')
[IO.Directory]::CreateDirectory($dir) | Out-Null
$s=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $dir 'Packsmith Recovery.lnk'))
$s.TargetPath=$env:PSR_PY
$s.Arguments='"'+$env:PSR_SCRIPT+'"'
$s.WorkingDirectory=$env:PSR_DIR
$s.IconLocation=$env:PSR_PY+',0'
if (Test-Path $env:PSR_ICON) { $s.IconLocation=$env:PSR_ICON+',0' }
$s.Description='Packsmith Recovery'
$s.Save()
"""
    env={**os.environ,'PSR_PY':windowless_python(),'PSR_SCRIPT':str(target),'PSR_DIR':str(target.parent),'PSR_ICON':str(DATA_DIR/'packsmith.ico')}
    p=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-EncodedCommand',base64.b64encode(code.encode('utf-16le')).decode('ascii')],env=env,capture_output=True,timeout=25,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if p.returncode:raise RuntimeError('Startmenü-Verknüpfung konnte nicht erstellt werden.')
    return target


def remembered_root():
    p=RECOVERY_DIR/'recovery-settings.json'
    try:
        if is_link(p) or p.stat().st_size>32768:return ''
        value=json.loads(p.read_bytes()).get('root','')
        return str(root_path(value)) if value else ''
    except (OSError,ValueError,TypeError,AttributeError):return ''

def remember_root(root):
    if any(is_link(a) for a in (RECOVERY_DIR,*RECOVERY_DIR.parents)):raise ValueError('Verknüpfung im Recovery-Ordner.')
    p=RECOVERY_DIR/'recovery-settings.json'
    if is_link(p):raise ValueError('Verknüpfung im Recovery-Speicher.')
    replace_file(p,json.dumps({'root':str(root)},ensure_ascii=False).encode())

def gui(initial=None,*,test=False):
    import tkinter as tk
    from tkinter import ttk,filedialog,messagebox
    app=tk.Tk();app.title('Packsmith · Recovery');app.geometry('760x640');app.minsize(630,550)
    bg='#e9dfce';panel='#fcf9f1';ink='#202b24';sage='#c0d0b1'
    app.configure(bg=bg)
    style=ttk.Style(app);style.theme_use('clam')
    style.configure('.',background=bg,foreground=ink,font=('Segoe UI' if os.name=='nt' else 'DejaVu Sans',11))
    style.configure('TButton',background=panel,padding=(10,8))
    style.map('TButton',background=[('disabled','#d4d3cd'),('active',sage)],foreground=[('disabled','#777c75')])
    style.configure('Accent.TButton',background=sage)
    style.configure('TEntry',fieldbackground=panel);style.configure('TCombobox',fieldbackground=panel)
    style.configure('Card.TFrame',background=panel);style.configure('Card.TLabel',background=panel)
    style.configure('Title.TLabel',font=('Segoe UI' if os.name=='nt' else 'DejaVu Sans',23,'bold'))
    style.configure('Section.TLabel',font=('Segoe UI' if os.name=='nt' else 'DejaVu Sans',12,'bold'))
    outer=ttk.Frame(app,padding=20);outer.pack(fill='both',expand=True)
    top=ttk.Frame(outer);top.pack(fill='x')
    ttk.Label(top,text='packsmith.',style='Title.TLabel').pack(side='left');ttk.Label(top,text='RECOVERY  '+RECOVERY_VERSION).pack(side='left',padx=10)
    path=tk.StringVar(value=str(initial or remembered_root()));target=tk.StringVar();status=tk.StringVar(value='Wähle deinen Packsmith-Programmordner.');version_label=tk.StringVar(value='Keine Installation gewählt')
    choices={};events=queue.Queue();locked=[];busy=False
    def row(parent=outer):
        f=ttk.Frame(parent);f.pack(fill='x',pady=5);return f
    def button(parent,label,fn,accent=False):
        b=ttk.Button(parent,text=label,command=lambda:safe(fn),style='Accent.TButton' if accent else 'TButton')
        locked.append(b);return b
    def safe(fn):
        try:return fn()
        except Exception as e:messagebox.showerror('Recovery',str(e),parent=app)
    def task(label,fn,done):
        nonlocal busy
        if busy:return
        busy=True;status.set(label);bar.start(12)
        for b in locked:b.state(['disabled'])
        def run():
            try:events.put((done,fn(),None))
            except Exception as e:events.put((done,None,str(e)))
        threading.Thread(target=run,daemon=False).start()
    def poll():
        nonlocal busy
        try:
            done,value,error=events.get_nowait();busy=False;bar.stop()
            for b in locked:b.state(['!disabled'])
            if error:status.set('Vorgang fehlgeschlagen');messagebox.showerror('Recovery',error,parent=app)
            else:status.set('Bereit');safe(lambda:done(value))
        except queue.Empty:pass
        app.after(100,poll)
    def root():return root_path(path.get())
    def choose():
        p=filedialog.askdirectory(parent=app,title='Packsmith-Programmordner auswählen')
        if p:path.set(p);scan()
    def output(value):
        details.configure(state='normal');details.delete('1.0','end');details.insert('1.0',value);details.configure(state='disabled')
    def show_scan(d):
        remember_root(root())
        version_label.set('Installiert: '+d['version']+'  ·  Manifest: '+d['manifest'])
        output('\n'.join(d['problems']) or 'Alle verwalteten Programmdateien stimmen mit dem lokalen Manifest überein.')
        if transaction_path(root()).exists():
            status.set('Unterbrochene Reparatur erkannt. Sicherung wiederherstellen.')
    def scan():
        p=root();task('Installation prüfen…',lambda:inspect(p),show_scan)
    def list_done(items):
        choices.clear();choices.update({i['version']:i for i in items})
        combo.configure(values=list(choices))
        if choices and target.get() not in choices:target.set(next(iter(choices)))
        status.set(f'{len(choices)} verfügbare Versionen')
        warn()
    def load_versions():task('GitHub-Releases werden geladen…',releases,list_done)
    def warn(*args):
        v=target.get()
        if v=='1.7.0':note.set('Bekannter Windows-Startfehler – 1.7.1 oder neuer empfohlen.')
        elif v and version(v)<(1,4,0):note.set('Archivversion mit kostenpflichtiger KI-API. Nicht für Plus-Nutzung starten.')
        else:note.set('Ältere Versionen können neuere Datenformate nicht vollständig verstehen.')
    def plan_text(plan):
        parts=[]
        for key,label in [('replace','Ersetzen / neu installieren'),('remove','Veraltete Programmdateien entfernen'),('preserve','Unbekannte oder veränderte Dateien beibehalten'),('conflicts','Abweichende Zieldateien (werden gesichert)')]:
            values=plan[key]
            if values:parts.append(f'{label} ({len(values)}):\n'+'\n'.join('  '+x for x in values))
        return '\n\n'.join(parts) or 'Keine abweichenden Programmdateien.'
    def confirm_plan(p,data,plan):
        output(plan_text(plan));v=plan['version']
        extra=''
        if version(v)<(1,4,0):extra+='\n\nWARNUNG: Diese Archivversion kann kostenpflichtige KI-API-Anfragen auslösen. Recovery startet sie nicht.'
        if v=='1.7.0':extra+='\n\nWARNUNG: Bekannter Startfehler unter Windows.'
        if plan['conflicts']:extra+='\n\nAbweichende Zieldateien werden nur nach deiner Zustimmung überschrieben. Sie stehen in der Vorschau.'
        if not messagebox.askyesno('Version installieren',f'Version {v} vollständig prüfen/installieren?\n\n{len(plan["replace"])} Dateien ersetzen, {len(plan["remove"])} alte Programmdateien entfernen.\nPersönliche Daten werden nicht bearbeitet. Packsmith muss geschlossen sein.\nBei Downgrades können ältere Programme neuere Datenformate anders behandeln.'+extra,parent=app):return
        def apply():
            with app_lock():return install(p,data,v,allow_conflicts=bool(plan['conflicts']),approved=plan)
        def done(result):
            show_scan(inspect(p));status.set('Version '+result['version']+' installiert · Importtest bestanden')
            messagebox.showinfo('Recovery','Installation abgeschlossen. Du kannst Packsmith jetzt starten.',parent=app)
        task('Programmdateien werden gesichert und ersetzt…',apply,done)
    def online():
        p=root();info=choices.get(target.get())
        if not info:raise ValueError('Zuerst Versionen laden und eine Zielversion auswählen.')
        if transaction_path(p).exists():raise ValueError('Zuerst die vorhandene Sicherung wiederherstellen.')
        def work():
            data=download(info);return data,preview(p,data,info['version'])
        task('Download und Prüfsummen…',work,lambda result:confirm_plan(p,*result))
    def local():
        p=root();file=filedialog.askopenfilename(parent=app,filetypes=[('Release ZIP','*.zip')])
        if not file:return
        if not messagebox.askyesno('Offline-Reparatur','Nur offizielle Release-ZIP und zugehörige SHA-256-Datei verwenden. Lokale Prüfsummen sind kein Herkunftsnachweis. Fortfahren?',parent=app):return
        def work():
            data=offline(file);return data,preview(p,data)
        task('Lokale Release-Datei prüfen…',work,lambda result:confirm_plan(p,*result))
    def restore():
        p=root();journal=transaction_path(p)
        if not journal.exists():raise ValueError('Keine unterbrochene Reparatur für diesen Ordner vorhanden.')
        if not messagebox.askyesno('Sicherung wiederherstellen','Vorherige Programmdateien wiederherstellen? Packsmith muss geschlossen sein.',parent=app):return
        def work():
            with app_lock():rollback(p,journal)
            return inspect(p)
        task('Sicherung wird wiederhergestellt…',work,show_scan)
    def add_shortcut():
        task('Startmenü-Verknüpfung erstellen…',shortcut,lambda p:messagebox.showinfo('Recovery','Packsmith Recovery ist jetzt unabhängig von Packsmith im Startmenü verfügbar.',parent=app))
    ttk.Label(outer,text='Installation',style='Section.TLabel').pack(anchor='w',pady=(15,2))
    r=row();entry=ttk.Entry(r,textvariable=path);entry.pack(side='left',fill='x',expand=True);locked.append(entry)
    button(r,'Ordner wählen',choose).pack(side='left',padx=5);button(r,'Prüfen',scan).pack(side='right')
    card=ttk.Frame(outer,style='Card.TFrame',padding=12);card.pack(fill='x',pady=6)
    ttk.Label(card,textvariable=version_label,style='Card.TLabel').pack(anchor='w')
    ttk.Label(card,text='Chats, Anmeldung, Modpacks und Backups bleiben separat.',style='Card.TLabel').pack(anchor='w',pady=(5,0))
    ttk.Label(outer,text='Zielversion',style='Section.TLabel').pack(anchor='w',pady=(8,0))
    r=row();combo=ttk.Combobox(r,textvariable=target,state='readonly');combo.pack(side='left',fill='x',expand=True);locked.append(combo)
    button(r,'Versionen laden',load_versions).pack(side='right',padx=(8,0))
    note=tk.StringVar(value='');ttk.Label(outer,textvariable=note,wraplength=680).pack(anchor='w');target.trace_add('write',warn)
    r=row();button(r,'Installieren / reparieren',online,True).pack(side='left');button(r,'Offline ZIP…',local).pack(side='left',padx=6);button(r,'Sicherung wiederherstellen',restore).pack(side='right')
    frame=ttk.Frame(outer);frame.pack(fill='both',expand=True,pady=8)
    details=tk.Text(frame,bg=panel,fg=ink,wrap='word',relief='flat',height=7,padx=10,pady=10,state='disabled')
    scroll=ttk.Scrollbar(frame,command=details.yview);details.configure(yscrollcommand=scroll.set);scroll.pack(side='right',fill='y');details.pack(fill='both',expand=True)
    r=row();button(r,'Packsmith starten',lambda:launch(root())).pack(side='left');button(r,'Sicherer Start',lambda:launch(root(),True)).pack(side='left',padx=6)
    if os.name=='nt':button(r,'Zum Startmenü hinzufügen',add_shortcut).pack(side='right')
    bar=ttk.Progressbar(outer,mode='indeterminate');bar.pack(fill='x',pady=(8,3));ttk.Label(outer,textvariable=status,wraplength=680).pack(anchor='w')
    def close():
        if busy:messagebox.showinfo('Recovery','Ein Vorgang läuft. Das Fenster bleibt bis zum Abschluss geöffnet.',parent=app)
        else:app.destroy()
    app.protocol('WM_DELETE_WINDOW',close)
    if test:return app
    app.after(100,poll)
    if path.get():app.after(150,lambda:safe(scan))
    else:app.after(150,load_versions)
    app.mainloop()

def helper():
    root,current,expected,pid=sys.argv[2:];work=Path(__file__).resolve().parent
    try:
        if Path(__file__).name!='install.py' or work.parent!=Path(tempfile.gettempdir()).resolve() or not work.name.startswith('packsmith-update-') or is_link(work/'update.zip'):
            raise ValueError('Ungültiger Update-Arbeitsordner.')
        wait_parent(int(pid));data=(work/'update.zip').read_bytes()
        with app_lock():
            status=inspect(root)
            if status['version']!=current or version(expected)<=version(current):raise ValueError('Installierte Version hat sich geändert. Recovery manuell öffnen.')
            install(root,data,expected)
    except Exception as e:
        import tkinter as tk
        from tkinter import messagebox
        app=tk.Tk();app.withdraw();messagebox.showerror('Packsmith Recovery',f'Update fehlgeschlagen: {e}\nSicherung (falls vorhanden): {transaction_path(Path(root).resolve())}\nRecovery kann die Installation prüfen und erneut installieren.');app.destroy()
        return
    os.chdir(root);shutil.rmtree(work,ignore_errors=True)
    try:launch(root)
    except Exception as e:
        import tkinter as tk
        from tkinter import messagebox
        app=tk.Tk();app.withdraw();messagebox.showwarning('Packsmith Recovery','Update installiert. Automatischer Start nicht möglich: '+str(e));app.destroy()

if __name__=='__main__':
    if len(sys.argv)==6 and sys.argv[1]=='--apply':helper()
    elif '--self-test' not in sys.argv:gui(sys.argv[1] if len(sys.argv)>1 else None)
