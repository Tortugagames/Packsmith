"""Client-side JAR dependency verification without executing mod code."""
import io,json,re,tomllib,zipfile
from pathlib import Path
from dataclasses import dataclass
from .core import jar_info,target_mod_info,loader_matches,Workspace,log_report,filehash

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
                        if x.get('mandatory') is True or x.get('type')=='required' or (loader=='neoforge' and 'mandatory' not in x and 'type' not in x):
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
            if ',' not in body:return compare(version,body)==0 if compare(version,body) is not None else None
            if body.count(',')!=1:return None
            lo,hi=map(str.strip,body.split(','));checks=[]
            for bound,lower,inclusive in [(lo,True,rule[0]=='['),(hi,False,rule[-1]==']')]:
                if not bound:continue
                c=compare(version,bound)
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
    def resolve(mid,plan):
        progress('Pflichtabhängigkeit suchen: '+mid)
        try:
            result=sources.unified_plan('Abhängigkeit',[('Modrinth',mid)],plan.minecraft,plan.loader,plan.loader_version,instances=instances,progress=progress)
            return result.files
        except prism.PlanCheckError as e:
            if getattr(e,'network_stopped',False):raise
            return ()
    return resolve

def snapshot(mods):
    from . import prism
    result={}
    for p in mods.iterdir():
        if p.suffix.lower()!='.jar':continue
        if prism.linked(p) or not p.is_file() or p.stat().st_size>160*1024*1024:raise ValueError('Unsichere Moddatei: '+p.name)
        result[p.name]=filehash(p)
    return result

def repair_plan(instance,instances,progress=lambda s:None):
    from . import prism
    import tempfile
    game=prism.safe_dir(instance.game);mods=prism.safe_dir(game/'mods')
    before=snapshot(mods)
    current=scan(mods,instance.loader,instance.minecraft)
    plan=prism.Plan(instance.name,instance.minecraft,instance.loader,instance.loader_version,(),())
    log=[]
    for n in sorted(prism.log_snapshot(game),key=lambda n:(game/n).stat().st_mtime_ns,reverse=True)[:3]:
        p=game/n
        if any(prism.linked(a) for a in (p,*p.parents)):continue
        with p.open('rb') as f:
            f.seek(max(0,p.stat().st_size-512*1024));log.append(log_report(f.read(512*1024).decode('utf-8','replace')))
    w=Workspace(game)
    with tempfile.TemporaryDirectory(prefix='packsmith-repair-') as d:
        folder=Path(d)
        files,missing,warnings=prism.materialize(folder,plan,progress,resolver(instances,progress),existing=current)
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
