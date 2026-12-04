"""Bounded source resolution. No persistent JAR cache or unauthorized CF API calls."""
from pathlib import Path
import hashlib, json, os, re, urllib.parse, zipfile
from . import prism, curseforge
from .core import jar_info,target_mod_info,loader_matches
from .services import Catalog, CatalogHTTPError, api

BUILTINS={'minecraft','java','forge','neoforge','fabricloader','fabric-loader','quilt_loader','quilt-loader'}
MAX_SCAN=12000

def norm(value):
    return re.sub(r'[^a-z0-9]','',str(value).lower())

def local_index(instances,mc,loader,*,cf_ids=()):
    """Only registered, matching launcher profiles; never follows links."""
    result=[];seen=set();count=0
    for instance in instances:
        if instance.minecraft!=mc or instance.loader!=loader:continue
        try:root=prism.safe_dir(instance.game);folder=prism.safe_dir(root/'mods')
        except (OSError,ValueError):continue
        if folder in seen:continue
        seen.add(folder)
        raw=curseforge.read_profile(root)
        cf_names={}
        for addon in raw.get('installedAddons',[]) if isinstance(raw.get('installedAddons'),list) else []:
            if not isinstance(addon,dict):continue
            file=addon.get('installedFile')
            if not isinstance(file,dict):continue
            pid=addon.get('addonID') or addon.get('addonId')
            fn=file.get('fileName')
            if isinstance(fn,str) and str(pid).isdigit():cf_names[fn]=str(pid)
        start=len(result)
        for path in sorted(folder.iterdir(),key=lambda x:x.name.casefold()):
            if count>=MAX_SCAN:return result
            if path.suffix.lower()!='.jar' or prism.linked(path) or not path.is_file():continue
            count+=1
            try:
                if path.stat().st_size>160*1024*1024:continue
                info=target_mod_info(jar_info(path),loader,mc)
                if info['issue'] or not info['ids'] or not loader_matches(info,loader,mc):continue
                aliases={norm(info['name']),*(norm(x) for x in info['ids'])}
                result.append((path,info,aliases,cf_names.get(path.name),root))
            except (OSError,ValueError,TypeError):continue
        if cf_ids:
            from . import bridge
            items={row[0].name:row[1] for row in result[start:]}
            evidence=bridge.index_evidence(folder,instance,items,wanted_ids=set(cf_ids))
            for i in range(start,len(result)):
                row=result[i];matches={e['pid'] for e in evidence if e['filename']==row[0].name}
                if row[3]:matches.add(row[3])
                if matches:result[i]=(*row[:3],next(iter(matches)) if len(matches)==1 else None,row[4])
    return result

class LocalReuse:
    """Local bytes are an optional optimization of a trusted, already selected file."""
    def __init__(self, instances, mc, loader):
        self.instances=instances;self.mc=mc;self.loader=loader
        self.by_name={};self.by_size={};self.scanned=False
        self.remaining=1024*1024*1024;self.attempts=256;self.checked={}

    def scan(self):
        if self.scanned:return
        self.scanned=True;seen=set();count=0
        for instance in self.instances:
            if (instance.minecraft,instance.loader)!=(self.mc,self.loader):continue
            try:
                folder=prism.safe_dir(prism.safe_dir(instance.game)/'mods')
                if folder in seen:continue
                seen.add(folder)
                for path in folder.iterdir():
                    if count>=MAX_SCAN:return
                    if path.suffix.lower()!='.jar' or prism.linked(path) or not path.is_file():continue
                    count+=1
                    try:
                        size=path.stat().st_size
                        if not 0<size<=160*1024*1024:continue
                        self.by_name.setdefault(path.name.casefold(),[]).append((path,size))
                        self.by_size.setdefault(size,[]).append((path,size))
                    except OSError:continue
            except (OSError,ValueError):continue

    def attach(self, files):
        from .bridge import file_hashes
        result=[]
        for original in files:
            f=dict(original);f.pop('local_path',None)
            hashes={k:v for k,v in f.get('hashes',{}).items() if k in ('sha512','sha256','sha1','md5')}
            if f.get('provider') not in ('Modrinth','GitHub') or not f.get('url','').startswith('https://') or not {'sha512','sha256'}.intersection(hashes):
                result.append(f);continue
            self.scan()
            name=Path(f['path']).name.casefold();size=f.get('size')
            candidates=self.by_name.get(name,[])
            if type(size) is int and size>0:
                candidates=[x for x in candidates if x[1]==size]+self.by_size.get(size,[])
            for path,n in list(dict.fromkeys(candidates))[:12]:
                key=(path,tuple(sorted(hashes.items())))
                if key not in self.checked:
                    if self.attempts<=0 or n>self.remaining:break
                    self.attempts-=1;self.remaining-=n
                    self.checked[key]=file_hashes(path,hashes)
                if self.checked[key]:
                    f['local_path']=str(path);break
            result.append(f)
        return tuple(result)

def local_cf_names(index,ids):
    result={}
    for pid in ids:
        titles={row[1]['name'] for row in index if row[3]==pid}
        if len(titles)==1:result['cf:'+pid]=next(iter(titles))
    return result

def exact_project(c,pid):
    """Never use an unrelated search result as a substitute."""
    try:obj=c.mr('project/'+pid)
    except CatalogHTTPError as e:
        if e.status!=404:raise
        hits=c.mr('search',params={'query':pid.replace('-',' '),'facets':json.dumps([['project_type:mod']]),'limit':20})['hits']
        exact=[x for x in hits if norm(pid) in (norm(x.get('slug')),norm(x.get('title')))]
        ids={x.get('project_id') for x in exact if isinstance(x.get('project_id'),str)}
        if len(ids)!=1:return None
        obj=c.mr('project/'+next(iter(ids)))
    if obj.get('project_type')!='mod' or not prism.PROJECT.fullmatch(str(obj.get('id',''))):return None
    return obj

def cf_link_confirmed(info,pid):
    """Match only a concrete public project link, not a similarly named port."""
    links=[info.get('source_url'),info.get('issues_url'),info.get('wiki_url')]
    link_urls=info.get('link_urls')
    if isinstance(link_urls,dict):links.extend(x.get('url') if isinstance(x,dict) else x for x in link_urls.values())
    body=info.get('body')
    if isinstance(body,str):links.extend(re.findall(r'https://(?:www\.)?curseforge\.com/[^\s<>"\')\]]+',body[:120000]))
    slug=prism.LEGACY_CF_SLUGS.get(pid)
    for link in links:
        if not isinstance(link,str):continue
        url=urllib.parse.urlsplit(link)
        if url.scheme!='https' or url.netloc not in ('curseforge.com','www.curseforge.com'):continue
        path=url.path.rstrip('/')
        if path=='/projects/'+pid or (slug and path=='/minecraft/mc-mods/'+slug):return True
    return False

def cf_modrinth_candidate(catalog,pid,title):
    if not title or title==prism.UNKNOWN_CF:return None
    slug=re.sub(r'[^a-zA-Z0-9]+','-',title).strip('-').lower()
    if not prism.PROJECT.fullmatch(slug):return None
    info=exact_project(catalog,slug)
    if not info or norm(title) not in (norm(info.get('title')),norm(info.get('slug'))):return None
    return info

def github_file(info,mc,loader):
    """Only an upstream linked from the exact project's catalog record."""
    url=urllib.parse.urlsplit(info.get('source_url') or '')
    parts=url.path.strip('/').split('/')
    if url.scheme!='https' or url.netloc!='github.com' or len(parts)!=2 or any(not re.fullmatch(r'[A-Za-z0-9_.-]+',v) or v in ('.','..') for v in parts):return None
    repo='/'.join(parts)
    releases=api('https://api.github.com/repos/'+repo+'/releases',params={'per_page':20},limit=4*1024*1024,timeout=15)
    for release in releases if isinstance(releases,list) else []:
        if release.get('draft') or release.get('prerelease'):continue
        candidates=[]
        for a in release.get('assets',[]):
            name=a.get('name','');digest=a.get('digest') or '';download=a.get('browser_download_url','')
            if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9_.+-]+\.jar',name,re.I):continue
            if re.search(r'(?:sources|javadoc|dev|api|slim)\.jar$',name,re.I):continue
            if not re.search(r'(?<![0-9.])'+re.escape(mc)+r'(?![0-9.])',name[:-4]):continue
            if not re.search(r'(?:^|[-_.])'+re.escape(loader)+r'(?:[-_.]|$)',name,re.I):continue
            if loader=='forge' and 'neoforge' in name.lower():continue
            if not re.fullmatch(r'sha256:[a-fA-F0-9]{64}',digest) or not download.startswith('https://github.com/'+repo+'/releases/download/'):continue
            if a.get('state')!='uploaded' or not 0<a.get('size',0)<=160*1024*1024:continue
            candidates.append(dict(path='mods/'+name,url=download,hashes={'sha256':digest[7:]},project=info['id'],version=str(release.get('tag_name','')),display_version=str(release.get('tag_name','')),provider='GitHub',depends=[],required_paths=[],size=a['size']))
        if len(candidates)==1:return candidates[0]
    return None

def same_payload(a,b):
    common=set(a['hashes'])&set(b['hashes'])
    if common:return all(str(a['hashes'][k]).lower()==str(b['hashes'][k]).lower() for k in common)
    local=a if a.get('local_path') else b if b.get('local_path') else None
    if local is None:return False
    remote=b if local is a else a
    path=Path(local['local_path'])
    if any(prism.linked(x) for x in (path,*path.parents)) or not path.is_file():return False
    algorithms=set(remote['hashes'])&{'sha512','sha256','sha1','md5'}
    if not algorithms:return False
    hashes={k:hashlib.new(k) for k in algorithms}
    try:
        if path.stat().st_size>160*1024*1024:return False
        with path.open('rb') as stream:
            for part in iter(lambda:stream.read(1024*1024),b''):
                for h in hashes.values():h.update(part)
    except OSError:return False
    return all(h.hexdigest().lower()==str(remote['hashes'][k]).lower() for k,h in hashes.items())

def merge_identical(a,b):
    if not same_payload(a,b):raise ValueError('Dateikonflikt: '+b['path'])
    # Preserve catalog dependency/conflict metadata while using the local bytes.
    local=a if a.get('local_path') else b if b.get('local_path') else None
    catalog=next((x for x in (a,b) if x['provider']=='Modrinth'),None)
    out=dict(catalog or local or a)
    out['hashes']={**a['hashes'],**b['hashes']}
    if local:out.update(local_path=local['local_path'],expected_ids=local.get('expected_ids',[]))
    return out

def infer_target(projects,mc,loader,instances,known,fetch,progress):
    # Prefer catalog-confirmed targets. A unique profile may suggest a target,
    # but never a file/version; the normal catalog check still runs afterwards.
    if known:
        try:
            a,b,_,_=prism.recommend(known,mc,loader,fetch=fetch)
            return a,b
        except (CatalogHTTPError,ValueError) as e:
            if any(x in str(e) for x in ('HTTP 401','HTTP 403','HTTP 429')):return None
    options={(i.minecraft,i.loader) for i in instances if prism.valid_token(i.minecraft) and i.minecraft!='unbekannt' and i.loader in prism.UIDS and (not mc or mc==i.minecraft) and (not loader or loader==i.loader)}
    return next(iter(options)) if len(options)==1 else None

def unified_plan(name,projects,mc='',loader='',lv='',*,instances=(),report=None,fetch=None,progress=lambda s:None,names=None):
    """Resolve automatically, never silently remove unresolved projects."""
    rows=report if report is not None else []
    names=names or {}
    cf_ids={pid for provider,pid in projects if provider=='CurseForge'}
    if not projects:return prism.make_plan(name,projects,mc,loader,lv,fetch=fetch,report=rows)
    if len(projects)>prism.MAX_PLAN_FILES:raise ValueError('Zu viele Projekte.')
    fetch=fetch or prism.metadata
    if not prism.valid_name(name.strip()):raise ValueError('Gültigen Namen eingeben.')
    # Automatic target choice is still the catalog's common-version solver.
    if not mc or not loader:
        try:
            public=[(provider,pid) for provider,pid in projects if provider=='Modrinth']
            if not public:raise ValueError('Ziel aus lokalen Profilen ermitteln')
            baseline=prism.make_plan(name,public,mc,loader,lv,fetch=fetch,report=rows)
            if not cf_ids:return prism.replace(baseline,files=LocalReuse(instances,baseline.minecraft,baseline.loader).attach(baseline.files))
            mc,loader,lv=baseline.minecraft,baseline.loader,baseline.loader_version;rows.clear()
        except (ValueError,CatalogHTTPError) as e:
            known=[(provider,pid) for provider,pid in projects if provider=='Modrinth' and any(x.get('token')==pid and x.get('ok') is True for x in rows)]
            rows.clear()
            target=None if any(x in str(e) for x in ('HTTP 429','HTTP 403','HTTP 401')) else infer_target(projects,mc,loader,instances,known,fetch,progress)
            if target:mc,loader=target
            else:
                rows.extend(dict(token=('cf:' if s=='CurseForge' else '')+pid,name=prism.project_display_name(('cf:' if s=='CurseForge' else '')+pid,names),provider='Offen',status='Minecraft-Version und Loader für weitere Quellen festlegen',ok=False) for s,pid in projects)
                raise prism.PlanCheckError('Bitte Ziel-Minecraft-Version und Loader festlegen, damit lokale und externe Dateien eindeutig geprüft werden können. '+str(e),rows)
    if loader not in prism.UIDS or not prism.valid_token(mc):raise ValueError('Gültige Zielversion und Modloader erforderlich.')
    releases={x['version'] for x in fetch('net.minecraft') if x.get('type')=='release'}
    if mc not in releases:raise ValueError('Minecraft-Version nicht als Release bestätigt.')
    versions=prism.loader_choices(mc,loader,fetch)
    if not versions or lv and lv not in versions:raise ValueError('Loader-Version nicht bestätigt.')
    lv=lv or versions[0]
    # Local CF index is only a display-name hint, never a source of versions.
    unknown={pid for pid in cf_ids if prism.project_display_name('cf:'+pid,names)==prism.UNKNOWN_CF}
    local_names=local_cf_names(local_index(instances,mc,loader,cf_ids=unknown),unknown) if unknown else {}
    reuse=LocalReuse(instances,mc,loader)
    catalog=Catalog(mc,loader)
    files={};canonical=[];missing=[];stop_network=False;blocked=False
    def merge(new):
        staged=dict(files)
        projects={(f['provider'],f['project']):f['version'] for f in staged.values()}
        for f in new:
            project=(f['provider'],f['project'])
            if project in projects and projects[project]!=f['version']:raise ValueError('Widersprüchliche Abhängigkeitsversionen: '+str(f['project']))
            projects[project]=f['version'];key=f['path'].casefold();old=staged.get(key)
            staged[key]=merge_identical(old,f) if old else f
        if len(staged)>prism.MAX_PLAN_FILES:raise ValueError('Installationsplan zu groß.')
        files.update(staged)
    for provider,pid in projects:
        token=('cf:' if provider=='CurseForge' else '')+pid
        title=local_names.get(token) or prism.project_display_name(token,names)
        row=dict(token=token,name=title,provider='CurseForge / Prism' if provider=='CurseForge' else 'Extern',status='Externe Beschaffung über Prism noch nicht verifiziert',ok=False)
        progress('Mod prüfen: '+title)
        try:
            if not stop_network:
                info=exact_project(catalog,pid) if provider=='Modrinth' else cf_modrinth_candidate(catalog,pid,title)
                if info and provider=='CurseForge' and not cf_link_confirmed(info,pid):
                    row.update(status='Namensgleicher Modrinth-Treffer · Identität nicht bestätigt; über Ersetzen prüfen',candidate=info['id'])
                    info=None
                if info:
                    title=info.get('title') or pid;row.update(name=title,icon_url=info.get('icon_url'))
                    pins={f['project']:f['version'] for f in files.values() if f['provider']=='Modrinth'}
                    try:
                        found=catalog.plan(info['id'],'Modrinth',pins=pins)
                    except (CatalogHTTPError,ValueError) as err:
                        # Only an absent root release permits a linked developer fallback.
                        if isinstance(err,CatalogHTTPError) or str(err)!='Keine passende Version: '+info['id']:raise
                        github=github_file(info,mc,loader)
                        if github:
                            merge([github]);canonical.append(('GitHub',info['id'],title));row.update(provider='GitHub',status='Original-Release mit SHA-256; JAR-Abhängigkeiten bei Erstellung prüfen',ok=True)
                        else:row['status']='Keine bestätigte Datei; externe Installation ausstehend'
                    else:
                        merge(found);canonical.append(('Modrinth',info['id'],title));row.update(provider='Modrinth',status='Konkrete Version und Pflichtabhängigkeiten geprüft',ok=True)
            if not row['ok']:missing.append(row['name'])
        except (CatalogHTTPError,OSError,ValueError,TypeError) as e:
            if isinstance(e,CatalogHTTPError) and e.status in (401,403,429):stop_network=True
            if any(x in str(e) for x in ('Widersprüchliche','Dateikonflikt','Inkompatible Version')):blocked=True
            row['status']='Noch offen: '+str(e);missing.append(row['name'])
        rows.append(row)
    if missing and stop_network:
        error=prism.PlanCheckError('Katalogzugriff gestoppt; offene Mods: '+', '.join(missing),rows)
        error.target=(mc,loader,lv);error.network_stopped=True
        raise error
    # Preserve the existing published incompatibility check for Modrinth files.
    seen={(f['provider'],f['project']):f['version'] for f in files.values()}
    for f in files.values():
        if f['provider']!='Modrinth':continue
        v=catalog.mr('version/'+f['version'])
        for d in v.get('dependencies',[]):
            if d.get('dependency_type')!='incompatible':continue
            other=seen.get(('Modrinth',d.get('project_id')))
            if (other and (not d.get('version_id') or other==d['version_id'])) or (d.get('version_id') and d['version_id'] in [ver for (provider,_),ver in seen.items() if provider=='Modrinth']):
                raise prism.PlanCheckError('Veröffentlichter Modkonflikt im Plan.',rows)
    if blocked:raise prism.PlanCheckError('Widersprüchlicher Installationsplan. Versionen oder Modauswahl erneut prüfen.',rows)
    progress('Exakt geplante Dateien lokal suchen')
    plan=prism.Plan(name.strip(),mc,loader,lv,tuple(canonical),reuse.attach(files.values()))
    if missing:
        error=prism.PlanCheckError('Noch zu beschaffen: '+', '.join(missing)+'. Gewünschte Mods bleiben ausgewählt.',rows)
        error.target=(mc,loader,lv);error.network_stopped=stop_network
        if not stop_network:error.partial_plan=plan
        raise error
    return plan

def manifest_pairs(path,mc,loader,lv):
    """Read only the bounded manifest from a user-exported ZIP, never extract files."""
    path=Path(path).absolute()
    if any(prism.linked(p) for p in (path,*path.parents)) or not path.is_file():raise ValueError('Ungültiger Exportpfad.')
    with zipfile.ZipFile(path) as z:
        if z.namelist().count('manifest.json')!=1 or z.getinfo('manifest.json').file_size>2*1024*1024:raise ValueError('Ungültiges Manifest.')
        obj=json.loads(z.read('manifest.json'))
    target=obj.get('minecraft',{})
    if target.get('version')!=mc or not any(isinstance(x,dict) and x.get('id')==loader+'-'+lv for x in target.get('modLoaders',[])):
        raise ValueError('Export passt nicht zur Zielversion.')
    result={}
    for f in obj.get('files',[]):
        pid,vid=f.get('projectID'),f.get('fileID')
        if type(pid)!=int or type(vid)!=int or pid<=0 or vid<=0:raise ValueError('Ungültige Projekt-/Datei-ID.')
        if pid in result and result[pid]!=vid:raise ValueError('Widersprüchliche Datei-IDs.')
        result[pid]=vid
    if len(result)>prism.MAX_PLAN_FILES:raise ValueError('Manifest zu groß.')
    return result

def write_manifest(path,name,mc,loader,lv,pairs):
    if not prism.valid_name(name) or not prism.valid_token(mc) or loader not in prism.UIDS or not prism.valid_token(lv) or not pairs or len(pairs)>prism.MAX_PLAN_FILES:raise ValueError('Ungültiges Manifest.')
    if any(type(p)!=int or type(v)!=int or p<=0 or v<=0 for p,v in pairs.items()):raise ValueError('Ungültige IDs.')
    manifest={'minecraft':{'version':mc,'modLoaders':[{'id':loader+'-'+lv,'primary':True}]},'manifestType':'minecraftModpack','manifestVersion':1,'name':name,'version':'1.0','author':'','files':[{'projectID':p,'fileID':v,'required':True} for p,v in sorted(pairs.items())],'overrides':'overrides'}
    with zipfile.ZipFile(path,'x',compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('manifest.json',json.dumps(manifest));z.writestr('overrides/','')


def source_stamp(cfg):
    """Stat-only snapshot for an open unresolved draft; no content or network reads."""
    roots=[]
    for discover,instances in ((prism.discover,prism.instances),(curseforge.discover,curseforge.instances)):
        try:roots.extend(instances(discover(cfg)))
        except (OSError,ValueError):continue
    result=[];seen=set();count=0
    for instance in roots:
        try:folder=prism.safe_dir(instance.game/'mods')
        except (OSError,ValueError):continue
        if folder in seen:continue
        seen.add(folder)
        try:
            for p in sorted(folder.iterdir(),key=lambda x:x.name.casefold()):
                if count>=MAX_SCAN:return tuple(result)
                if p.suffix.lower()!='.jar' or prism.linked(p) or not p.is_file():continue
                try:st=p.stat();result.append((str(p),st.st_size,st.st_mtime_ns));count+=1
                except OSError:continue
        except OSError:continue
    return tuple(result)
