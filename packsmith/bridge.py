"""Resumable target-instance handoff to Prism's official mod downloader.

No CurseForge API calls, private client data, guessed IDs or simulated clicks.
Local Prism Packwiz index is evidence of an actual downloaded file, not live
availability. The launcher performs the preflight in its normal search dialog.
"""
import hashlib,json,re,tomllib
from pathlib import Path
from . import prism
from .core import jar_info,target_mod_info,loader_matches

def norm(value):return re.sub(r'[^a-z0-9]','',str(value).lower())
def safe_filename(name):
    return isinstance(name,str) and bool(re.fullmatch(r'[^/\\:<>"|?*\x00-\x1f]{1,240}\.jar',name,re.I)) and not name.startswith('.') and name.split('.')[0].lower() not in prism.RESERVED

def make_record(plan,missing):
    wanted=[]
    for row in missing:
        token=row['token'];parsed=prism.parse_projects(token)
        if len(parsed)!=1 or row.get('ok') is not False:raise ValueError('Ungültiger offener Mod.')
        title=str(row.get('name') or token)[:200]
        wanted.append({'token':token,'name':title,**({'kind':'dependency'} if row.get('kind')=='dependency' else {})})
    if not wanted or len(wanted)>prism.MAX_PLAN_FILES or len({x['token'] for x in wanted})!=len(wanted):raise ValueError('Ungültige Downloadwarteschlange.')
    known=[]
    for f in plan.files:
        name=f['path'].removeprefix('mods/')
        if not safe_filename(name):raise ValueError('Ungültiger Dateiname.')
        known.append({'filename':name,'hashes':f['hashes']})
    return dict(schema=1,target=[plan.minecraft,plan.loader,plan.loader_version],wanted=wanted,known=known)

def read_record(connection,instance):
    current=prism.verify_instance(connection,instance);prism.checked_root(connection)
    raw=prism.small_text(current.folder/prism.BRIDGE_MARKER)
    obj=json.loads(raw)
    if not isinstance(obj,dict) or obj.get('schema')!=1 or obj.get('target')!=[current.minecraft,current.loader,current.loader_version] or not isinstance(obj.get('wanted'),list) or not isinstance(obj.get('known'),list):raise ValueError('Bridge-Daten passen nicht zur Zielinstanz.')
    if not 0<len(obj['wanted'])<=prism.MAX_PLAN_FILES or len(obj['known'])>prism.MAX_PLAN_FILES:raise ValueError('Bridge-Daten zu groß.')
    tokens=set()
    for x in obj['wanted']:
        if not isinstance(x,dict) or not isinstance(x.get('token'),str) or not isinstance(x.get('name'),str) or len(prism.parse_projects(x['token']))!=1 or x['token'] in tokens:raise ValueError('Ungültiger Bridge-Auftrag.')
        tokens.add(x['token'])
    for x in obj['known']:
        if not isinstance(x,dict) or not safe_filename(x.get('filename')) or not isinstance(x.get('hashes'),dict):raise ValueError('Ungültige Bridge-Dateiliste.')
    return current,obj,raw

def file_hashes(path,expected):
    lengths={'sha512':128,'sha256':64,'sha1':40,'md5':32}
    if not isinstance(expected,dict) or not expected or any(k not in lengths or not isinstance(v,str) or not re.fullmatch('[a-fA-F0-9]{'+str(lengths[k])+'}',v) for k,v in expected.items()):return False
    if any(prism.linked(p) for p in (path,*path.parents)) or not path.is_file():return False
    try:
        before=path.stat()
        if before.st_size>160*1024*1024:return False
        hs={k:hashlib.new(k) for k in expected};total=0
        with path.open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''):
                total+=len(chunk)
                if total>160*1024*1024:return False
                for h in hs.values():h.update(chunk)
        after=path.stat()
        return (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns) and all(h.hexdigest().lower()==expected[k].lower() for k,h in hs.items())
    except OSError:return False

def index_evidence(mods,current,infos,*,wanted_ids=None):
    index=mods/'.index';result=[]
    if not index.is_dir() or prism.linked(index):return result
    for i,p in enumerate(sorted(index.glob('*.pw.toml'))):
        if i>=prism.MAX_PLAN_FILES*2:break
        try:
            if prism.linked(p) or p.stat().st_size>256*1024:continue
            data=tomllib.loads(prism.small_text(p));name=data.get('filename')
            if not safe_filename(name) or name not in infos or not infos[name]['ids']:continue
            cf=data.get('update',{}).get('curseforge',{})
            if type(cf.get('project-id')) is not int or cf['project-id']<=0 or type(cf.get('file-id')) is not int or cf['file-id']<=0:continue
            if wanted_ids is not None and str(cf['project-id']) not in wanted_ids:continue
            if current.minecraft not in data.get('x-prismlauncher-mc-versions',[]) or current.loader not in [str(x).lower() for x in data.get('x-prismlauncher-loaders',[])]:continue
            download=data.get('download',{});algo=download.get('hash-format');digest=download.get('hash')
            if not isinstance(algo,str) or not file_hashes(mods/name,{algo:digest}):continue
            result.append(dict(filename=name,pid=str(cf['project-id']),file_id=cf['file-id'],slug=p.name.removesuffix('.pw.toml'),name=str(data.get('name','')),ids=infos[name]['ids']))
        except (OSError,ValueError,TypeError,AttributeError):continue
    return result

class StableChanges:
    """Two equal observations before checking changed files; no repeated full scans."""
    def __init__(self,baseline):
        self.baseline=baseline;self.candidate=None
    def observe(self,stamp):
        if stamp is None or stamp==self.baseline:
            self.candidate=None;return False
        if self.candidate==stamp:return True
        self.candidate=stamp;return False
    def accept(self,stamp):
        self.baseline=stamp;self.candidate=None

def download_stamp(connection,instance):
    """Read only stat metadata of the exact pending target, including Prism index."""
    current,_,_=read_record(connection,instance)
    mods=prism.safe_dir(current.game/'mods')
    out=[]
    for folder,suffix in ((mods,'.jar'),(mods/'.index','.pw.toml')):
        if prism.linked(folder):raise ValueError('Unsicherer Bridge-Pfad.')
        if not folder.is_dir():continue
        for p in folder.iterdir():
            if len(out)>=prism.MAX_PLAN_FILES*4:raise ValueError('Zu viele Bridge-Dateien.')
            if not p.name.lower().endswith(suffix):continue
            st=p.lstat();out.append((folder.name,p.name,st.st_size,st.st_mtime_ns,st.st_ctime_ns,prism.linked(p)))
    return tuple(sorted(out))

def review(connection,instance):
    current,obj,raw=read_record(connection,instance);mods=prism.safe_dir(current.game/'mods');infos={};issues=[];ids=set();owners={}
    paths=sorted(mods.iterdir());total=0
    if len(paths)>prism.MAX_PLAN_FILES*4:raise ValueError('Zu viele Dateien für Bridge-Prüfung.')
    for p in paths:
        if p.suffix.lower()!='.jar':continue
        if prism.linked(p) or not p.is_file():issues.append(p.name+': Link oder keine Datei');continue
        try:
            size=p.stat().st_size;total+=size
            if total>1024*1024*1024:raise RuntimeError('Bridge-Gesamtplan überschreitet 1 GiB.')
            if size>160*1024*1024:issues.append(p.name+': Datei zu groß');continue
            info=target_mod_info(jar_info(p),current.loader,current.minecraft)
            if info['issue'] or not loader_matches(info,current.loader,current.minecraft):
                issues.append(p.name+': Loader oder Metadaten fehlerhaft');continue
            for mid in info['ids']:
                if mid in owners:issues.append('Doppelte Mod-ID '+mid+': '+owners[mid]+' / '+p.name)
                owners[mid]=p.name
            ids.update(info['ids']);infos[p.name]=info
        except (OSError,ValueError):issues.append(p.name+': nicht lesbar')
    for f in obj['known']:
        if f['filename'] not in infos or not file_hashes(mods/f['filename'],f['hashes']):issues.append(f['filename']+': geplante Datei fehlt oder wurde geändert')
    evidence=index_evidence(mods,current,infos);rows=[];used=set()
    for wanted in obj['wanted']:
        token=wanted['token'];pid=token.removeprefix('cf:')
        if wanted.get('kind')=='dependency':
            present=pid in ids
            rows.append({**wanted,'status':'Pflichtabhängigkeit als JAR vorhanden; Versionsprüfung unten' if present else 'Pflichtabhängigkeit fehlt','ok':present})
            continue
        matches=[e for e in evidence if (e['pid']==pid if token.startswith('cf:') else norm(pid) in (norm(e['slug']),norm(e['name'])))]
        distinct={(e['pid'],e['file_id'],e['filename']) for e in matches}
        if len(distinct)==1 and matches[0]['filename'] not in used:
            e=matches[0];used.add(e['filename']);rows.append({**wanted,'status':'Datei und Prism-CurseForge-Metadaten geprüft','ok':True,'filename':e['filename']})
        else:rows.append({**wanted,'status':'Mehrdeutiger Treffer' if matches else 'Noch nicht verifiziert · in Prism suchen / passende Version wählen','ok':False})
    from . import dependencies
    actual=[]
    for name in infos:
        try:actual.append(dependencies.metadata(mods/name,current.loader,current.minecraft))
        except ValueError as e:issues.append(str(e))
    missing,conflicts,warnings=dependencies.assess(actual,current.minecraft,current.loader,current.loader_version)
    issues.extend(conflicts)
    issues.extend(mid+': Pflichtabhängigkeit fehlt ('+'; '.join(why)+')' for mid,why in sorted(missing.items()))
    return current,rows,issues,warnings,raw

def finish(connection,instance):
    current,rows,issues,warnings,raw=review(connection,instance)
    if issues or not all(x['ok'] for x in rows):raise ValueError('Download Bridge ist noch nicht vollständig geprüft.')
    marker=current.folder/prism.BRIDGE_MARKER
    if prism.small_text(marker)!=raw:raise ValueError('Bridge-Daten wurden geändert.')
    marker.unlink()
    return current,rows,warnings
