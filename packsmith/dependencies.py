"""Client-side JAR dependency verification without executing mod code."""
import io,json,re,tomllib,zipfile
from pathlib import Path
from dataclasses import dataclass
from .core import jar_info,target_mod_info,loader_matches,Workspace,log_report,filehash,required_dependency

BUILTINS={'minecraft','java','forge','neoforge','fabricloader','fabric-loader','quilt_loader','quilt-loader'}
ID=re.compile(r'^[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,100}$')

@dataclass
class Metadata:
    versions:dict
    requires:list
    warnings:list

def metadata(path,loader,mc):
    info=target_mod_info(jar_info(path),loader,mc)
    if info['issue'] or not loader_matches(info,loader,mc):raise ValueError(path.name+': ungültiger Loader oder Mod-Metadaten.')
    out=Metadata({},[],[]);budget=[64*1024*1024,128]
    def parse(z,depth=0):
        names=set(z.namelist());nested=[]
        def read(n,limit=512*1024):
            i=z.getinfo(n)
            if i.file_size>limit:raise ValueError('Metadaten zu groß: '+n)
            return z.read(i)
        def add(mid,version):
            if isinstance(mid,str) and ID.fullmatch(mid):
                out.versions.setdefault(mid,set()).add(str(version))
        def req(mid,rule,kind):
            if isinstance(mid,str) and ID.fullmatch(mid):
                out.requires.append((mid,rule,kind,path.name))
        if loader in ('fabric','quilt') and 'fabric.mod.json' in names and not (loader=='quilt' and 'quilt.mod.json' in names):
            obj=json.loads(read('fabric.mod.json'));version=obj.get('version','')
            if obj.get('environment')=='server':return
            add(obj.get('id'),version)
            for x in obj.get('provides',[]):add(x,version)
            for mid,rule in obj.get('depends',{}).items():req(mid,rule,'fabric')
            nested=[x.get('file') for x in obj.get('jars',[]) if isinstance(x,dict)]
        elif loader=='quilt' and 'quilt.mod.json' in names:
            obj=json.loads(read('quilt.mod.json'))['quilt_loader'];version=obj.get('version','')
            add(obj.get('id'),version)
            for x in obj.get('provides',[]):
                if isinstance(x,dict):add(x.get('id'),x.get('version',version))
            for x in obj.get('depends',[]):
                if isinstance(x,dict) and not x.get('optional') and not x.get('unless'):req(x.get('id'),x.get('versions','*'),'fabric')
                else:out.warnings.append(path.name+': komplexe Quilt-Abhängigkeit nicht vollständig prüfbar')
            nested=[x for x in obj.get('jars',[]) if isinstance(x,str)]
        elif loader in ('forge','neoforge'):
            desc='META-INF/neoforge.mods.toml' if loader=='neoforge' and 'META-INF/neoforge.mods.toml' in names else 'META-INF/mods.toml'
            if desc in names:
                obj=tomllib.loads(read(desc).decode('utf-8-sig'));manifest={}
                if 'META-INF/MANIFEST.MF' in names:
                    raw=read('META-INF/MANIFEST.MF').decode('utf-8','replace').replace('\r\n','\n').replace('\n ','')
                    manifest=dict(line.split(': ',1) for line in raw.splitlines() if ': ' in line)
                for x in obj.get('mods',[]):
                    version=x.get('version','')
                    if version=='$'+'{file.jarVersion}':version=manifest.get('Implementation-Version','')
                    add(x.get('modId'),version)
                for deps in obj.get('dependencies',{}).values():
                    for x in deps:
                        if str(x.get('side','BOTH')).upper()=='SERVER':continue
                        if required_dependency(x,loader):
                            req(x.get('modId'),x.get('versionRange','*'),'maven')
            elif 'mcmod.info' in names and depth==0:
                for mid in info['ids']:add(mid,info['version'])
            if 'META-INF/jarjar/metadata.json' in names:
                nested=[x.get('path') for x in json.loads(read('META-INF/jarjar/metadata.json')).get('jars',[]) if isinstance(x,dict)]
        for n in nested:
            if not isinstance(n,str) or n not in names or not n.endswith('.jar'):continue
            if depth>=3 or budget[1]<=0 or z.getinfo(n).file_size>budget[0]:
                out.warnings.append(path.name+': eingebettete Bibliotheken nur teilweise prüfbar');continue
            budget[1]-=1;budget[0]-=z.getinfo(n).file_size
            with zipfile.ZipFile(io.BytesIO(read(n,64*1024*1024))) as child:parse(child,depth+1)
    try:
        with zipfile.ZipFile(path) as z:parse(z)
    except (OSError,ValueError,TypeError,KeyError,AttributeError,zipfile.BadZipFile) as e:
        raise ValueError(path.name+': Abhängigkeitsmetadaten nicht lesbar: '+str(e)) from e
    return out

def compare(a,b):
    if a==b:return 0
    def parts(v):
        m=re.fullmatch(r'(\d+(?:[.-]\d+)*)(?:[-+]([A-Za-z][A-Za-z0-9_.+-]*))?',v)
        return (tuple(map(int,re.split(r'[.-]',m[1]))),m[2] or '') if m else None
    x,y=parts(a),parts(b)
    if not x or not y or x[1]!=y[1]:return None
    n=max(len(x[0]),len(y[0]));p=x[0]+(0,)*(n-len(x[0]));q=y[0]+(0,)*(n-len(y[0]))
    return (p>q)-(p<q)

def maven_compare(a,b):
    """Common Forge/Maven forms; return None for unsupported mixed syntax."""
    if a==b:return 0 if a else None
    def parse(v):
        m=re.fullmatch(r'(\d+(?:\.\d+)*)(?:(-|\+|\.)([A-Za-z][A-Za-z0-9]*(?:[.-][A-Za-z0-9]+)*|\+))?',v)
        if not m or len(v)>200:return None
        nums=tuple(map(int,m[1].split('.')))
        return nums,m[2] or '',(m[3] or '').lower()
    x,y=parse(a),parse(b)
    if not x or not y:
        # Preserve the existing comparison for numeric Minecraft-prefixed builds.
        return compare(a,b)
    n=max(len(x[0]),len(y[0]));p=x[0]+(0,)*(n-len(x[0]));q=y[0]+(0,)*(n-len(y[0]))
    if p!=q:return (p>q)-(p<q)
    # Maven does not use SemVer build-metadata semantics. Only compare common
    # suffixes where ordering is clear; '+' and arbitrary mixed suffixes stay open.
    if '+' in (x[1],y[1]) or '+' in (x[2],y[2]):return None
    aliases={'a':'alpha','b':'beta','m':'milestone','cr':'rc','ga':'','final':'','release':''}
    order=['alpha','beta','milestone','rc','snapshot','','sp']
    def qual(v):
        m=re.fullmatch(r'([a-z]+)(?:[.-]?(\d+))?',v)
        if not v:return '',0
        if not m:return None
        name=aliases.get(m[1],m[1]);return name,int(m[2] or 0)
    u,w=qual(x[2]),qual(y[2])
    if not u or not w:return None
    if u[0]==w[0] and x[1]==y[1]:return (u[1]>w[1])-(u[1]<w[1])
    if u[0] in order and w[0] in order and x[1] in ('','-') and y[1] in ('','-') and (u[0]!=w[0] or not u[1] and not w[1]):
        return (order.index(u[0])>order.index(w[0]))-(order.index(u[0])<order.index(w[0]))
    return None

def accepts(version,rule,kind):
    if isinstance(rule,list):
        results=[accepts(version,r,kind) for r in rule]
        return True if True in results else None if None in results else False
    if not isinstance(rule,str):return None
    rule=rule.strip()
    if rule in ('','*'):return True
    if kind=='maven':
        if rule.startswith(('[','(')) and rule.endswith((']',')')):
            body=rule[1:-1]
            if ',' not in body:
                c=maven_compare(version,body) if rule[0]=='[' and rule[-1]==']' else None
                return c==0 if c is not None else None
            if body.count(',')!=1:return None
            lo,hi=map(str.strip,body.split(','));checks=[]
            for bound,lower,inclusive in [(lo,True,rule[0]=='['),(hi,False,rule[-1]==']')]:
                if not bound:continue
                c=maven_compare(version,bound)
                checks.append(None if c is None else c>=0 if lower and inclusive else c>0 if lower else c<=0 if inclusive else c<0)
            return False if False in checks else None if None in checks else True
        return None
    checks=[]
    for part in rule.split():
        m=re.fullmatch(r'(>=|<=|>|<|=)?(.+)',part);op,bound=m.groups()
        if op is None and re.fullmatch(r'\d+(?:\.\d+)*\.[xX*]',bound):
            checks.append(version.startswith(bound[:-1]));continue
        if bound.startswith(('~','^')):return None
        c=compare(version,bound)
        checks.append(None if c is None else {'>=':c>=0,'<=':c<=0,'>':c>0,'<':c<0,'=':c==0,None:c==0}[op])
    return False if False in checks else None if None in checks else True

def assess(metas,mc,loader,lv):
    versions={};missing={};conflicts=[];warnings=[]
    for m in metas:
        for mid,values in m.versions.items():versions.setdefault(mid,set()).update(values)
        warnings.extend(m.warnings)
    for m in metas:
        for mid,rule,kind,owner in m.requires:
            if mid=='minecraft':
                check=accepts(mc,rule,kind)
                line=owner+' benötigt Minecraft '+str(rule)+'; Ziel '+mc
                if check is False:conflicts.append(line)
                elif check is None:warnings.append(line+' (nicht vollständig prüfbar)')
                continue
            if mid in BUILTINS:continue
            if mid not in versions:
                missing.setdefault(mid,[]).append(owner+' benötigt '+str(rule));continue
            checks=[accepts(v,rule,kind) for v in versions[mid]]
            if True not in checks:
                line=owner+' benötigt '+mid+' '+str(rule)+'; vorhanden '+', '.join(sorted(versions[mid]))
                (warnings if None in checks else conflicts).append(line)
    return missing,list(dict.fromkeys(conflicts)),list(dict.fromkeys(warnings))

def scan(folder,loader,mc):
    from . import prism
    folder=prism.safe_dir(folder);paths=sorted(folder.iterdir());out={};ids=set()
    if len(paths)>prism.MAX_PLAN_FILES*4:raise ValueError('Zu viele Moddateien.')
    for p in paths:
        if p.suffix.lower()!='.jar':continue
        if prism.linked(p) or not p.is_file() or p.stat().st_size>160*1024*1024:raise ValueError('Unsichere Moddatei: '+p.name)
        info=target_mod_info(jar_info(p),loader,mc)
        if ids.intersection(info['ids']):raise ValueError('Doppelte Mod-ID: '+p.name)
        ids.update(info['ids']);out[p.name]=metadata(p,loader,mc)
    return out

def resolver(instances,progress=lambda s:None):
    from . import sources,prism
    from .services import Catalog,CatalogHTTPError
    indexes={}
    def resolve(mid,plan,rules):
        progress('Pflichtabhängigkeit suchen: '+mid)
        target=(plan.minecraft,plan.loader)
        if target not in indexes:indexes[target]=sources.LocalReuse(instances,*target)
        reuse=indexes[target]
        def compatible(version):
            checks=[accepts(version,rule,kind) for rule,kind in rules]
            return False if False in checks else None if None in checks else True
        pins={f['project']:f['version'] for f in plan.files if f['provider']=='Modrinth'}
        catalog=Catalog(*target)
        try:
            project=sources.exact_project(catalog,mid)
            if not project:return ()
            candidates=catalog.versions(project['id'],'Modrinth')
            candidates=[v for v in candidates if isinstance(v.get('id'),str) and isinstance(v.get('version_number'),str) and compatible(v['version_number']) is not False]
            candidates.sort(key=lambda v:(compatible(v['version_number']) is True,v.get('version_type')=='release'),reverse=True)
            for version in candidates[:12]:
                try:return reuse.attach(catalog.plan(project['id'],'Modrinth',version_id=version['id'],pins=pins))
                except CatalogHTTPError as e:
                    if e.status!=404:raise
                except ValueError:continue
            fallback=sources.github_file(project,*target)
            return reuse.attach((fallback,)) if fallback else ()
        except CatalogHTTPError as e:
            if e.status in (401,403,429):raise
            if e.status==404:return ()
            raise
    return resolve

def log_requirements(text):
    """Recognize explicit missing-mod reports, not arbitrary class names."""
    result=[]
    for m in re.finditer(r"Mod ID:\s*['\"]([A-Za-z0-9_.-]+)['\"]\s*,\s*Requested by:\s*['\"]([A-Za-z0-9_.-]+)['\"]\s*,\s*Expected range:\s*['\"]([^'\"\r\n]{1,160})['\"]\s*,\s*Actual version:\s*['\"]?\[?MISSING\]?",text,re.I):
        result.append((m[2],m[1],m[3],'maven'))
    for m in re.finditer(r"Mod\s+([A-Za-z0-9_.-]+)\s+requires\s+([A-Za-z0-9_.-]+)\s+([A-Za-z0-9_.+-]+)\s+or above[^\r\n]*\r?\n[^\r\n]*Currently,\s+\2\s+is not installed",text,re.I):
        result.append((m[1],m[2],'['+m[3]+',)','maven'))
    return list(dict.fromkeys(result))

def snapshot(mods):
    from . import prism
    result={};total=0
    for p in mods.iterdir():
        if p.suffix.lower()!='.jar':continue
        if prism.linked(p) or not p.is_file() or p.stat().st_size>160*1024*1024:raise ValueError('Unsichere Moddatei: '+p.name)
        total+=p.stat().st_size
        if len(result)>=1024 or total>1024*1024*1024:raise ValueError('Modbestand überschreitet die Reparatur-Sicherheitsgrenze.')
        result[p.name]=filehash(p)
    return result

def repair_plan(instance,instances,progress=lambda s:None):
    from . import prism
    import tempfile
    game=prism.safe_dir(instance.game);mods=prism.safe_dir(game/'mods')
    before=snapshot(mods)
    current=scan(mods,instance.loader,instance.minecraft)
    plan=prism.Plan(instance.name,instance.minecraft,instance.loader,instance.loader_version,(),())
    log=[];newest=True
    for n in sorted(prism.log_snapshot(game),key=lambda n:(game/n).stat().st_mtime_ns,reverse=True)[:3]:
        p=game/n
        if any(prism.linked(a) for a in (p,*p.parents)):continue
        with p.open('rb') as f:
            f.seek(max(0,p.stat().st_size-512*1024));raw=f.read(512*1024).decode('utf-8','replace');log.append(log_report(raw))
        if newest:
            newest=False
            installed={mid for m in current.values() for mid in m.versions}
            for owner,mid,rule,kind in log_requirements(raw):
                if mid in installed or mid in BUILTINS:continue
                for filename,meta in current.items():
                    if owner in meta.versions and (mods/filename).stat().st_mtime_ns<=p.stat().st_mtime_ns and not any(x[0]==mid for x in meta.requires):
                        meta.requires.append((mid,rule,kind,filename+' (Startlog)'))
    w=Workspace(game)
    with tempfile.TemporaryDirectory(prefix='packsmith-repair-') as d:
        folder=Path(d)
        files,missing,warnings=prism.materialize(folder,plan,progress,resolver(instances,progress),existing=current,existing_hashes=before)
        if missing:raise ValueError('Noch zu beschaffen: '+', '.join(missing)+'. Keine Dateien geändert.')
        for f in files:
            p=folder/Path(f['path']).name
            dest=w.path(f['path'],write=True)
            if dest.exists() or prism.linked(dest):raise ValueError('Reparatur würde vorhandene Datei ersetzen.')
            w.stage_asset(f['path'],p.read_bytes(),'Fehlende Pflichtabhängigkeit')
            w.pending[f['path']].group='dependency-repair'
    return w,before,'\n\n'.join(log),warnings

def apply_repair(w,before):
    from . import prism
    mods=prism.safe_dir(w.root/'mods')
    if snapshot(mods)!=before:raise ValueError('Modbestand extern geändert. Reparatur erneut prüfen.')
    if any(w.path(p,write=True).exists() or w.pending[p].before is not None for p in w.pending):raise ValueError('Reparaturziel existiert bereits.')
    return w.apply()
