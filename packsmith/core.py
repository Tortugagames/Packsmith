"""Local instance management. No third-party dependencies."""
from __future__ import annotations
import os, re, json, hashlib, shutil, tempfile, uuid, zipfile, tomllib, difflib
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime

APP_DIR = Path(os.environ.get('LOCALAPPDATA') or Path.home()/'.local/share')/'Packsmith'
TEXT_ROOTS = {'config','defaultconfigs','kubejs','scripts','resourcepacks','shaderpacks'}
TEXT_EXT = {'.cfg','.conf','.toml','.json','.json5','.js','.zs','.snbt','.txt','.properties','.yaml','.yml','.mcmeta','.lang','.ini','.csv','.xml','.md'}
ASSET_ROOTS = {'mods','resourcepacks','shaderpacks'}
MAX_TEXT = 1024*1024

def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='.packsmith-',dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f: f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(name,path)
    finally:
        if os.path.exists(name): os.unlink(name)

def digest(data): return hashlib.sha256(data).hexdigest() if data is not None else None

def filehash(path):
    if not path.exists(): return None
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def read_json(path, default=None):
    try: return json.loads(path.read_text(encoding='utf-8-sig'))
    except (OSError,ValueError): return default

def settings(): return read_json(APP_DIR/'settings.json',{}) or {}
def save_settings(data): atomic_write(APP_DIR/'settings.json',json.dumps(data,ensure_ascii=False,indent=2).encode())

def discover():
    home=Path.home(); roaming=Path(os.environ.get('APPDATA',home/'.config')); local=Path(os.environ.get('LOCALAPPDATA',home/'.local/share'))
    bases=[roaming/'.minecraft',home/'.minecraft',roaming/'PrismLauncher'/'instances',roaming/'MultiMC'/'instances',local/'ModrinthApp'/'profiles',roaming/'com.modrinth.theseus'/'profiles',home/'curseforge'/'minecraft'/'Instances',home/'Documents'/'Curse'/'Minecraft'/'Instances',home/'.local/share/PrismLauncher/instances',home/'.local/share/ModrinthApp/profiles']
    found=set()
    for base in bases:
        if not base.is_dir(): continue
        for p in [base,*[x for x in base.iterdir() if x.is_dir()]]:
            for q in (p,p/'.minecraft',p/'minecraft'):
                if (q/'mods').is_dir() or (q/'options.txt').is_file(): found.add(str(q.resolve()))
    return sorted(found,key=str.casefold)

def remember_instance(cfg, root, version, loader):
    """Keep manually selected instances and their loader/version separately."""
    path=str(Path(root).resolve())
    profiles=cfg.get('instances',{})
    if not isinstance(profiles,dict): profiles={}
    profiles[path]={'version':version,'loader':loader}
    cfg['instances']=profiles

def known_instances(cfg):
    profiles=cfg.get('instances',{})
    recent=list(profiles) if isinstance(profiles,dict) else []
    if cfg.get('root'): recent.append(cfg['root'])
    return sorted(set(discover())|{p for p in recent if isinstance(p,str) and Path(p).is_dir()},key=str.casefold)

def detect(root):
    root=Path(root); ver=''; loader=''
    for p in (root,root.parent):
        m=read_json(p/'manifest.json',{}) or {}; mc=m.get('minecraft',{})
        if isinstance(mc,dict):
            ver=ver or mc.get('version','')
            for l in mc.get('modLoaders',[]):
                loader=loader or str(l.get('id','')).split('-')[0]
        m=read_json(p/'mmc-pack.json',{}) or {}
        for c in m.get('components',[]):
            uid=c.get('uid','')
            if uid=='net.minecraft': ver=ver or c.get('version','')
            if uid in {'net.minecraftforge','net.neoforged','net.fabricmc.fabric-loader','org.quiltmc.quilt-loader'}: loader=loader or {'net.minecraftforge':'forge','net.neoforged':'neoforge','net.fabricmc.fabric-loader':'fabric','org.quiltmc.quilt-loader':'quilt'}[uid]
        m=read_json(p/'profile.json',{}) or {}
        ver=ver or m.get('game_version',''); loader=loader or m.get('loader','')
        # CurseForge installed instance metadata.
        cf=read_json(p/'minecraftinstance.json',{}) or {}
        ver=ver or cf.get('gameVersion','')
        base=cf.get('baseModLoader') or {}
        if isinstance(base,dict):
            identifier=str(base.get('name') or base.get('forgeVersion') or '').lower()
            loader=loader or next((x for x in ('neoforge','forge','fabric','quilt') if identifier.startswith(x)), '')
        # A Modrinth exported index explicitly records its dependencies.
        idx=read_json(p/'modrinth.index.json',{}) or {};deps=idx.get('dependencies',{})
        if isinstance(deps,dict):
            ver=ver or deps.get('minecraft','')
            loader=loader or next((x for k,x in [('neoforge','neoforge'),('forge','forge'),('fabric-loader','fabric'),('quilt-loader','quilt')] if k in deps),'')
    # If launcher metadata is absent, use only explicit version / loader log messages.
    if not ver or not loader:
        try:
            path=root/'logs'/'latest.log'
            if not path.is_symlink():
                with path.open('rb') as f:raw=f.read(256000).decode('utf-8','replace')
                match=re.search(r'Loading Minecraft ([0-9][A-Za-z0-9_.-]*) with (Fabric|Quilt) Loader',raw,re.I)
                if match:
                    ver=ver or match[1];loader=loader or match[2].lower()
                match=re.search(r'Minecraft Version:\s*([0-9][A-Za-z0-9_.-]*)',raw)
                if match:ver=ver or match[1]
                match=re.search(r'--fml\.mcVersion(?:[ ,=]+)([0-9][A-Za-z0-9_.-]*)',raw)
                if match:ver=ver or match[1]
                if re.search(r'--fml\.neoForgeVersion\b',raw,re.I):loader=loader or 'neoforge'
                elif re.search(r'--fml\.forgeVersion\b',raw,re.I):loader=loader or 'forge'
        except OSError:pass
    loader=str(loader or '').lower()
    return str(ver or ''),loader if loader in ('forge','neoforge','fabric','quilt') else ''

@dataclass
class Change:
    path: str
    data: bytes|None
    before: str|None
    reason: str
    group: str = ''
    meta: dict|None = None

class Workspace:
    def __init__(self,root,backup_root=None):
        self.root=Path(root).expanduser().resolve(strict=True)
        if not self.root.is_dir(): raise ValueError('Kein Ordner.')
        self.backups=Path(backup_root or APP_DIR/'backups')/hashlib.sha256(str(self.root).encode()).hexdigest()[:16]
        self.pending={}
    def path(self, rel, *, write=False, text=False):
        rel=str(rel).replace('\\','/'); parts=rel.split('/')
        if not rel or any(p in ('','.','..') or ':' in p or p.endswith((' ','.')) for p in parts): raise ValueError('Ungültiger relativer Pfad.')
        if any(p.startswith('.') or p.lower().split('.')[0] in {'con','prn','aux','nul',*(f'com{i}' for i in range(1,10)),*(f'lpt{i}' for i in range(1,10))} for p in parts): raise ValueError('Gesperrter Pfad.')
        p=self.root.joinpath(*parts)
        for a in [p,*p.parents]:
            if a==self.root: break
            if a.is_symlink() or (hasattr(a,'is_junction') and a.is_junction()): raise ValueError('Links/Junctions sind gesperrt.')
        if not p.resolve().is_relative_to(self.root): raise ValueError('Außerhalb der Instanz.')
        if write:
            if len(parts)<2 or parts[0] not in TEXT_ROOTS|ASSET_ROOTS: raise ValueError('Schreibzugriff nur auf Mods, Configs, Scripts und Packs.')
            if text and (parts[0] not in TEXT_ROOTS or p.suffix.lower() not in TEXT_EXT): raise ValueError('Nicht unterstützte Textdatei.')
            if not text and (parts[0] not in ASSET_ROOTS or not p.name.lower().endswith(('.jar','.jar.disabled','.zip','.zip.disabled'))): raise ValueError('Nicht unterstütztes Binärformat.')
        else:
            if parts[0] not in TEXT_ROOTS|{'logs','crash-reports'}: raise ValueError('Lesezugriff auf diesen Pfad nicht erlaubt.')
            if p.suffix.lower() not in TEXT_EXT|{'.log'}: raise ValueError('Nicht unterstützte Textdatei.')
        return p
    def list_text(self,folder='',limit=400):
        roots=[folder] if folder else sorted(TEXT_ROOTS|{'logs','crash-reports'})
        out=[]
        for r in roots:
            if r not in TEXT_ROOTS|{'logs','crash-reports'}: raise ValueError('Unbekannter Ordner.')
            for p in (self.root/r).rglob('*'):
                if p.is_file() and p.suffix.lower() in TEXT_EXT|{'.log'}:
                    rel=p.relative_to(self.root).as_posix()
                    try: self.path(rel)
                    except ValueError: continue
                    out.append(rel)
                    if len(out)>=limit: return sorted(out)
        return sorted(out)
    def read(self,rel,limit=60000,tail=False):
        p=self.path(rel)
        with p.open('rb') as f:
            if tail: f.seek(max(0,p.stat().st_size-limit))
            data=f.read(limit+1)
        return data[:limit].decode('utf-8',errors='replace')+ ('\n[gekürzt]' if len(data)>limit else '')
    def stage_text(self,rel,content,reason='Textänderung'):
        if not isinstance(content,str): raise ValueError('Inhalt muss Text sein.')
        data=content.encode('utf-8'); p=self.path(rel,write=True,text=True)
        if len(data)>MAX_TEXT: raise ValueError('Textdatei zu groß.')
        if p.suffix=='.json': json.loads(content)
        if p.suffix=='.toml': tomllib.loads(content)
        self._stage(rel,data,reason,p)
    def stage_asset(self,rel,data,reason):
        p=self.path(rel,write=True)
        if data is not None:
            if not isinstance(data,bytes) or not zipfile.is_zipfile(__import__('io').BytesIO(data)): raise ValueError('Kein gültiges JAR/ZIP-Archiv.')
        self._stage(rel,data,reason,p)
    def _stage(self,rel,data,reason,p):
        rel=p.relative_to(self.root).as_posix(); before=self.pending[rel].before if rel in self.pending else filehash(p)
        if before==digest(data): self.pending.pop(rel,None); return
        previous=self.pending.get(rel)
        self.pending[rel]=Change(rel,data,before,str(reason),previous.group if previous else '',previous.meta if previous else None)
    def toggle(self,name):
        if '/' in name or '\\' in name: raise ValueError('Nur Dateiname.')
        src=f'mods/{name}'; p=self.path(src,write=True)
        dest=src[:-9] if name.endswith('.disabled') else src+'.disabled'
        d=self.path(dest,write=True)
        if d.exists() or dest in self.pending or src in self.pending: raise ValueError('Ziel existiert oder Änderung bereits vorgemerkt.')
        data=p.read_bytes(); self.stage_asset(dest,data,'Mod umschalten'); self.stage_asset(src,None,'Mod umschalten')
        group=uuid.uuid4().hex
        for path in (src,dest):
            self.pending[path].group=group
            self.pending[path].meta={'name':name.removesuffix('.disabled'),'action':'Aktivieren' if name.endswith('.disabled') else 'Deaktivieren'}
    def expanded_selection(self,paths):
        selected=set(paths)&self.pending.keys()
        groups={self.pending[p].group for p in selected if self.pending[p].group}
        return {p for p,c in self.pending.items() if p in selected or (c.group and c.group in groups)}
    def discard_selected(self,paths):
        selected=self.expanded_selection(paths)
        for p in selected:self.pending.pop(p)
        return len(selected)
    def change_details(self,path):
        c=self.pending[path]
        p=self.path(c.path,write=True,text=Path(c.path).suffix.lower() in TEXT_EXT)
        if c.data is not None and p.suffix.lower() in TEXT_EXT:
            old=p.read_text(encoding='utf-8',errors='replace') if p.exists() and p.stat().st_size<=MAX_TEXT else ''
            return ''.join(difflib.unified_diff(old.splitlines(True),c.data.decode().splitlines(True),fromfile='vorher',tofile='nachher')) or '(kein Zeilendiff)'
        return 'Entfernen (gesichert)' if c.data is None else f'{len(c.data):,} Bytes, SHA-256 {digest(c.data)}'
    def preview(self):
        out=[]
        for c in self.pending.values():
            out.append(f'{c.path} — {c.reason}')
            p=self.path(c.path,write=True,text=Path(c.path).suffix.lower() in TEXT_EXT)
            if c.data is not None and p.suffix.lower() in TEXT_EXT:
                old=p.read_text(encoding='utf-8',errors='replace') if p.exists() and p.stat().st_size<=MAX_TEXT else ''
                diff=''.join(difflib.unified_diff(old.splitlines(True),c.data.decode().splitlines(True),fromfile='vorher',tofile='nachher'))
                out.append(diff or '(kein Zeilendiff)')
            else: out.append('Entfernen (gesichert)' if c.data is None else f'{len(c.data):,} Bytes, SHA-256 {digest(c.data)[:16]}…')
        return '\n\n'.join(out) or 'Keine vorgemerkten Änderungen.'
    def apply(self,paths=None):
        selected=set(self.pending) if paths is None else self.expanded_selection(paths)
        if not selected: raise ValueError('Keine Änderungen.')
        changes=[c for p,c in self.pending.items() if p in selected]; record=[]
        for c in changes:
            for dep in (c.meta or {}).get('required_paths',[]):
                d=self.pending.get(dep)
                if dep in selected:
                    if d and d.data is not None:continue
                    raise ValueError('Pflichtabhängigkeit wird entfernt: '+dep)
                if not self.path(dep,write=True).is_file():raise ValueError('Pflichtabhängigkeit fehlt: '+dep+'. Bitte zuerst vormerken/anwenden oder die abhängige Mod verwerfen.')
        for c in changes:
            p=self.path(c.path,write=True,text=Path(c.path).suffix.lower() in TEXT_EXT)
            if filehash(p)!=c.before: raise ValueError(f'Datei extern geändert: {c.path}. Plan verwerfen und neu erstellen.')
        dest=self.backups/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]); dest.mkdir(parents=True)
        for i,c in enumerate(changes):
            p=self.root/c.path
            if c.before is not None: shutil.copy2(p,dest/f'{i}.bak')
            record.append({'path':c.path,'before':c.before,'after':digest(c.data),'backup':f'{i}.bak','reason':c.reason,'meta':c.meta or {},'group':c.group})
        manifest={'root':str(self.root),'status':'prepared','changes':record}
        atomic_write(dest/'manifest.json',json.dumps(manifest,indent=2).encode())
        done=[]
        try:
            for i,c in enumerate(changes):
                p=self.path(c.path,write=True,text=Path(c.path).suffix.lower() in TEXT_EXT)
                if filehash(p)!=c.before: raise ValueError(f'Externe Änderung: {c.path}')
                if c.data is None: p.unlink()
                else: atomic_write(p,c.data)
                done.append(i)
            manifest['status']='applied'; atomic_write(dest/'manifest.json',json.dumps(manifest,indent=2).encode())
        except Exception:
            for i in reversed(done): self._restore_one(dest,record[i])
            manifest['status']='rolled_back'; atomic_write(dest/'manifest.json',json.dumps(manifest,indent=2).encode()); raise
        for p in selected:self.pending.pop(p,None)
        return dest.name
    def _restore_one(self,folder,rec):
        p=self.path(rec['path'],write=True,text=Path(rec['path']).suffix.lower() in TEXT_EXT)
        if rec['before'] is None: p.unlink(missing_ok=True)
        else:
            b=folder/rec['backup']
            if filehash(b)!=rec['before']: raise ValueError('Backup-Prüfsumme stimmt nicht.')
            atomic_write(p,b.read_bytes())
    def history(self):
        return [(p.name,(read_json(p/'manifest.json',{}) or {}).get('status','?')) for p in sorted(self.backups.glob('*'),reverse=True) if p.is_dir()]
    def restore(self,name):
        if self.pending: raise ValueError('Zuerst vorgemerkte Änderungen verwerfen/anwenden.')
        if name not in {n for n,s in self.history() if s in ('applied','prepared')}: raise ValueError('Ungültiges Backup.')
        folder=self.backups/name; m=read_json(folder/'manifest.json',{})
        if m['root']!=str(self.root): raise ValueError('Andere Instanz.')
        for rec in m['changes']:
            p=self.path(rec['path'],write=True,text=Path(rec['path']).suffix.lower() in TEXT_EXT)
            current=filehash(p)
            if current not in (rec['before'],rec['after']): raise ValueError(f'Seitdem geändert: {rec["path"]}. Wiederherstellung abgebrochen.')
            if rec['before'] is not None and filehash(folder/rec['backup'])!=rec['before']: raise ValueError('Backup beschädigt.')
        for rec in reversed(m['changes']): self._restore_one(folder,rec)
        m['status']='restored'; atomic_write(folder/'manifest.json',json.dumps(m,indent=2).encode())

def required_dependency(dep,loader):
    """Forge legacy mandatory flag and NeoForge case-insensitive dependency types."""
    if 'type' in dep:return str(dep['type']).casefold()=='required'
    if 'mandatory' in dep:return dep['mandatory'] is True
    return loader=='neoforge'

def jar_info(p):
    """Parse each top-level loader descriptor independently; no class execution."""
    info={'name':p.name.removesuffix('.disabled').removesuffix('.jar'),'file':p.name,'enabled':not p.name.endswith('.disabled'),'ids':[],'version':'','loader':'?','requires':[],'issue':'','loaders':[],'variants':{},'descriptor_errors':{}}
    try:
        with zipfile.ZipFile(p) as z:
            def read(n):
                if z.getinfo(n).file_size>512*1024:raise ValueError('Metadaten zu groß')
                return z.read(n).decode('utf-8-sig')
            from collections import Counter
            counts=Counter(z.namelist());names=set(counts)
            descriptors=[('fabric','fabric.mod.json'),('quilt','quilt.mod.json'),('neoforge','META-INF/neoforge.mods.toml'),('forge','META-INF/mods.toml'),('forge','mcmod.info')]
            for loader,n in descriptors:
                if n not in names or loader in info['variants']:continue
                try:
                    if counts[n]!=1:raise ValueError('Doppelter Deskriptor')
                    if loader=='fabric':
                        m=json.loads(read(n));v=dict(name=m.get('name') or info['name'],ids=[m['id']],version=str(m.get('version','')),requires=list(m.get('depends',{})))
                    elif loader=='quilt':
                        m=json.loads(read(n))['quilt_loader'];v=dict(name=(m.get('metadata') or {}).get('name') or info['name'],ids=[m['id']],version=str(m.get('version','')),requires=[x.get('id') for x in m.get('depends',[]) if isinstance(x,dict) and x.get('id')])
                    elif n.endswith('.toml'):
                        m=tomllib.loads(read(n));mods=m.get('mods',[])
                        v=dict(name=', '.join(str(x.get('displayName') or x.get('modId','')) for x in mods) or info['name'],ids=[x['modId'] for x in mods],version=', '.join(str(x.get('version','')) for x in mods),requires=[x['modId'] for d in m.get('dependencies',{}).values() for x in d if required_dependency(x,loader)])
                    else:
                        m=json.loads(read(n));mods=m if isinstance(m,list) else m.get('modList',[])
                        v=dict(name=', '.join(str(x.get('name') or x.get('modid','')) for x in mods) or info['name'],ids=[x.get('modid','') for x in mods],version=', '.join(str(x.get('version','')) for x in mods),requires=[])
                    if not v['ids'] or not all(isinstance(x,str) and x for x in v['ids']) or not all(isinstance(x,str) for x in v['requires']) or not isinstance(v['name'],str):raise ValueError('Ungültige Mod-Metadaten')
                    if loader in info['descriptor_errors']:continue
                    info['variants'][loader]=v
                except (ValueError,TypeError,KeyError,AttributeError,RuntimeError,OSError) as e:
                    info['descriptor_errors'][loader]=n+': '+str(e)
            info['loaders']=list(info['variants'])
            if info['loaders']:
                primary=info['loaders'][0];info.update(info['variants'][primary],loader=primary)
            elif info['descriptor_errors']:info['issue']='; '.join(info['descriptor_errors'].values())
    except Exception as e:info['issue']=str(e)
    return info

def target_mod_info(info,loader,minecraft=''):
    """Return a target-specific view, keeping incompatible or corrupt files visible."""
    variants=info.get('variants',{});errors=info.get('descriptor_errors',{})
    chosen=loader if loader in variants else None
    if loader in errors:return {**info,'issue':errors[loader]}
    if chosen is None and loader=='quilt' and 'fabric' in variants:chosen='fabric'
    if chosen is None and loader=='neoforge' and 'forge' in variants:
        if minecraft=='1.20.1' or 'neoforge' in variants['forge']['requires']:chosen='forge'
    if chosen is not None:return {**info,**variants[chosen],'loader':chosen,'issue':''}
    return info

def loader_matches(info,loader,minecraft=''):
    if loader in info.get('descriptor_errors',{}):return False
    actual=target_mod_info(info,loader,minecraft)
    if actual.get('issue'):return False
    return (actual['loader'] in ('?',loader) or loader=='quilt' and actual['loader']=='fabric' or
            loader=='neoforge' and actual['loader']=='forge' and (minecraft=='1.20.1' or 'neoforge' in actual['requires']))

# Stat-keyed metadata only; never cache the actual JAR contents or trust this
# cache for write authorization. Each inventory enumerates the real directory.
from collections import OrderedDict
from threading import RLock
import copy as _copy
import stat as _stat
_inventory_cache=OrderedDict()
_inventory_lock=RLock()
INVENTORY_LIMIT=4096
INVENTORY_DISK_LIMIT=8*1024*1024

def _inventory_stamp(st):
    return [st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_ino,st.st_dev]

def _inventory_valid(info,name):
    return (isinstance(info,dict) and info.get('file')==name and
            info.get('enabled')==(not name.endswith('.disabled')) and not info.get('issue') and
            all(isinstance(info.get(k),str) for k in ('name','version','loader','issue')) and
            all(isinstance(info.get(k),list) and all(isinstance(v,str) for v in info[k]) for k in ('ids','requires','loaders')) and isinstance(info.get('variants'),dict) and isinstance(info.get('descriptor_errors'),dict) and
            set(info['loaders'])==set(info['variants']) and all(k in ('forge','neoforge','fabric','quilt') and isinstance(v,dict) and isinstance(v.get('name'),str) and isinstance(v.get('version'),str) and all(isinstance(v.get(key),list) and all(isinstance(x,str) for x in v[key]) for key in ('ids','requires')) for k,v in info['variants'].items()) and all(isinstance(v,str) for v in info['descriptor_errors'].values()))

def inventory(root,*,persistent=False,force=False):
    root=Path(root).resolve()
    directory=APP_DIR/'inventory-cache'
    cache_path=directory/(hashlib.sha256(str(root).encode()).hexdigest()[:32]+'.json')
    disk={}
    if persistent and not force:
        try:
            if cache_path.stat().st_size<=INVENTORY_DISK_LIMIT:
                obj=read_json(cache_path,{})
                if isinstance(obj,dict) and obj.get('schema')==3 and isinstance(obj.get('entries'),dict):disk=obj['entries']
        except (OSError,ValueError):pass
    fresh={};result=[]
    for p in sorted((root/'mods').glob('*'),key=lambda p:p.name.lower()):
        if not p.name.lower().endswith(('.jar','.jar.disabled')):continue
        try:
            st=p.lstat()
            if not _stat.S_ISREG(st.st_mode) or p.is_symlink():continue
        except OSError:continue
        stamp=_inventory_stamp(st);key=(str(p),tuple(stamp));info=None
        if not force:
            with _inventory_lock:
                info=_inventory_cache.get(key)
                if info is not None:_inventory_cache.move_to_end(key)
            entry=disk.get(p.name)
            if info is None and isinstance(entry,list) and len(entry)==2 and entry[0]==stamp and _inventory_valid(entry[1],p.name):
                info=entry[1]
        if info is None:info=jar_info(p)
        if _inventory_valid(info,p.name):
            # Do not publish a cache entry if a launcher changed the archive
            # while we were reading its metadata.
            try:stable=_inventory_stamp(p.lstat())==stamp
            except OSError:stable=False
            if stable:
                with _inventory_lock:
                    _inventory_cache[key]=_copy.deepcopy(info);_inventory_cache.move_to_end(key)
                    while len(_inventory_cache)>INVENTORY_LIMIT:_inventory_cache.popitem(last=False)
                if len(fresh)<INVENTORY_LIMIT:fresh[p.name]=[stamp,info]
        result.append(_copy.deepcopy(info))
    if persistent and fresh!=disk:
        try:
            payload=json.dumps({'schema':3,'entries':fresh},ensure_ascii=False,separators=(',',':')).encode()
            if len(payload)<=INVENTORY_DISK_LIMIT:
                atomic_write(cache_path,payload)
                paths=sorted(directory.glob('*.json'),key=lambda p:p.stat().st_mtime_ns,reverse=True)
                for p in paths[8:]:p.unlink(missing_ok=True)
        except (OSError,ValueError):pass
    return result

def diagnose(root,loader=''):
    mods=inventory(root); active=[target_mod_info(m,loader) if loader else m for m in mods if m['enabled']]; ids={}; warnings=[]
    for m in active:
        for mid in m['ids']: ids.setdefault(mid,[]).append(m['file'])
        if m['issue']: warnings.append(f'Metadaten/Archiv: {m["file"]}: {m["issue"]}')
        if loader and not m['issue'] and not loader_matches(m,loader): warnings.append(f'Loader prüfen: {m["file"]} ({m["loader"]}, Instanz {loader})')
    for mid,files in ids.items():
        if len(files)>1: warnings.append(f'Doppelte Mod-ID {mid}: '+', '.join(files))
    ignore={'minecraft','java','forge','neoforge','fabricloader','quilt_loader','fabric-loader'}
    for m in active:
        for dep in set(m['requires'])-ids.keys()-ignore: warnings.append(f'Abhängigkeit prüfen: {m["file"]} → {dep} (kann eingebettet/virtuell sein)')
    return warnings

def log_report(text):
    patterns=[('Mixin-Konflikt',r'MixinApplyError|MixinTransformerError|InvalidMixinException|InjectionError'),('Fehlende Klasse/Abhängigkeit',r'NoClassDefFoundError|ClassNotFoundException|MissingModsException|requires .* currently'),('Java-Version',r'UnsupportedClassVersionError'),('Speicher',r'OutOfMemoryError|Could not reserve enough space'),('Versions-/API-Konflikt',r'NoSuchMethodError|NoSuchFieldError|IncompatibleClassChangeError'),('Grafik/Rendering',r'GL_INVALID|OpenGL Error|Rendering overlay|Rendering screen'),('Mod-Ladefehler',r'ModLoadingException|ModResolutionException|DuplicateModsFoundException')]
    out=[]
    for name,pat in patterns:
        hits=[line.strip()[:500] for line in text.splitlines() if re.search(pat,line,re.I)]
        if hits: out.append(name+'\n  '+'\n  '.join(dict.fromkeys(hits[-5:])))
    causes=[line.strip()[:500] for line in text.splitlines() if 'Caused by:' in line]
    if causes: out.append('Ursachenkette\n  '+'\n  '.join(causes[-12:]))
    return '\n\n'.join(out) or 'Keine bekannten Fehlermuster gefunden. Das beweist nicht, dass die Instanz fehlerfrei ist.'

def redact(text):
    text=re.sub(r'(?i)((?:access.?token|api.?key|authorization|password|session.?id|client.?token)\s*[=:]\s*["\']?)([^\s,;"\']+)',r'\1[REDACTED]',text)
    text=re.sub(r'(?i)(--(?:accessToken|clientToken|password|uuid)\s+)(\S+)',r'\1[REDACTED]',text)
    text=re.sub(r'(?i)\bBearer\s+[A-Za-z0-9._~+/-]+','Bearer [REDACTED]',text)
    text=re.sub(r'\bsk-[A-Za-z0-9_-]{12,}\b','[REDACTED]',text)
    return text.replace(str(Path.home()),'[HOME]')
