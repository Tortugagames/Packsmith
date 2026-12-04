"""Prism Studio: isolated instance creation, discovery and test launch."""
from dataclasses import dataclass,replace
from pathlib import Path
import hashlib,json,os,re,shutil,subprocess,sys,tempfile,uuid,zipfile
from .core import jar_info,target_mod_info,loader_matches,log_report,redact
from .services import Catalog,api,request,CatalogHTTPError

UIDS={'forge':'net.minecraftforge','neoforge':'net.neoforged','fabric':'net.fabricmc.fabric-loader','quilt':'org.quiltmc.quilt-loader'}
META='https://meta.prismlauncher.org/v1/'
TOKEN=re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.+-]{0,100}$')
PROJECT=re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,100}$')
SAFE_NAME=re.compile(r'^[\w][\w .()-]{0,79}$',re.UNICODE)
RESERVED={'con','prn','aux','nul',*(f'com{i}' for i in range(1,10)),*(f'lpt{i}' for i in range(1,10))}
def linked(p):
    return p.is_symlink() or (hasattr(p,'is_junction') and p.is_junction())
def safe_dir(p):
    if not p:raise ValueError('Ordner fehlt.')
    p=Path(p).expanduser().absolute()
    if any(linked(a) for a in (p,*p.parents)) or not p.is_dir():raise ValueError('Ordner fehlt oder ist ein Link/Junction.')
    return p.resolve()
def small_text(p):
    if any(linked(a) for a in (p,*p.parents)) or not p.is_file():raise ValueError('Datei fehlt oder ist ein Link.')
    with p.open('rb') as f:raw=f.read(1024*1024+1)
    if len(raw)>1024*1024:raise ValueError('Metadaten zu groß.')
    return raw.decode('utf-8-sig')
def ini_value(path,key):
    try:
        for line in small_text(path).splitlines():
            if line.startswith(key+'='):return line.split('=',1)[1].strip().strip('"')
    except (OSError,ValueError):pass
    return ''
@dataclass(frozen=True)
class Connection:
    executable:str
    data:str
    instances:str
    def command(self):
        p=Path(self.executable)
        if not self.executable or not p.is_absolute() or not p.is_file():raise ValueError('Prism-Programmdatei auswählen.')
        if p.suffix.lower() in ('.bat','.cmd','.ps1','.sh','.lnk') or (os.name=='nt' and p.suffix.lower()!='.exe'):raise ValueError('Direkte Prism-Programmdatei auswählen.')
        if os.name!='nt' and not os.access(p,os.X_OK):raise ValueError('Prism-Datei ist nicht ausführbar.')
        checked_root(self)
        return [str(p),'--dir',self.data]
def checked_root(connection):
    data=safe_dir(connection.data);root=safe_dir(connection.instances)
    raw=ini_value(data/'prismlauncher.cfg','InstanceDir') or 'instances'
    expected=Path(raw).expanduser()
    if not expected.is_absolute():expected=data/expected
    if safe_dir(expected)!=root:raise ValueError('Instanzordner stimmt nicht mit Prism überein. Unter Prism → Einstellungen → Ordner korrigieren.')
    if root==data or data.is_relative_to(root):raise ValueError('Ungültiger Instanzordner.')
    return root

def discover(cfg):
    home=Path.home();exe=cfg.get('prism_executable','')
    if not exe:
        candidates=[shutil.which('prismlauncher'),shutil.which('prismlauncher.exe')]
        if os.name=='nt':
            for key in ('ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA'):
                if os.environ.get(key):
                    b=Path(os.environ[key]);candidates.extend([b/'PrismLauncher'/'prismlauncher.exe',b/'Programs'/'PrismLauncher'/'prismlauncher.exe'])
            candidates.append(home/'scoop/apps/prismlauncher/current/prismlauncher.exe')
        elif sys.platform=='darwin':candidates.append(Path('/Applications/Prism Launcher.app/Contents/MacOS/prismlauncher'))
        exe=next((str(Path(p).absolute()) for p in candidates if p and Path(p).is_file()),'')
    data=cfg.get('prism_data','')
    if not data:
        roots=([Path(exe).parent] if exe else [])+[Path(os.environ.get('APPDATA',home/'.config'))/'PrismLauncher',home/'scoop/persist/prismlauncher',home/'.local/share/PrismLauncher',home/'.var/app/org.prismlauncher.PrismLauncher/data/PrismLauncher',home/'Library/Application Support/PrismLauncher']
        data=next((str(p.absolute()) for p in roots if (p/'prismlauncher.cfg').is_file() or (p/'instances').is_dir()),'')
    if not data:return Connection(exe,'','')
    root=safe_dir(data);raw=ini_value(root/'prismlauncher.cfg','InstanceDir')
    folder=Path(cfg.get('prism_instances') or raw or 'instances').expanduser()
    if not folder.is_absolute():folder=root/folder
    return Connection(exe,str(root),str(folder.absolute()))
@dataclass(frozen=True)
class Instance:
    id:str
    name:str
    folder:Path
    game:Path
    minecraft:str
    loader:str
    loader_version:str
    mods:int
def inspect_instance(folder):
    folder=safe_dir(folder)
    if folder.name.startswith(('.','-')):raise ValueError('Keine startbare Instanz.')
    cfg=folder/'instance.cfg'
    if linked(cfg) or not cfg.is_file():raise ValueError('Keine Prism-Instanz.')
    m=json.loads(small_text(folder/'mmc-pack.json'))
    if not isinstance(m,dict) or not isinstance(m.get('components'),list):raise ValueError('Ungültiges Manifest.')
    components={c.get('uid'):c.get('version','') for c in m['components'] if isinstance(c,dict)}
    mc=components.get('net.minecraft','')
    if not isinstance(mc,str) or not mc:raise ValueError('Minecraft-Version unbekannt.')
    found=[k for k,v in UIDS.items() if v in components]
    loader=found[0] if len(found)==1 else 'vanilla' if not found else 'unbekannt'
    game=next((folder/n for n in ('minecraft','.minecraft') if (folder/n).is_dir()),None)
    if game is None:
        game=folder/'minecraft'
        if linked(game) or game.exists():raise ValueError('Spielordner ungültig.')
    else:game=safe_dir(game)
    mods=game/'mods'
    count=sum(1 for p in mods.iterdir() if p.name.lower().endswith(('.jar','.jar.disabled')) and not linked(p) and p.is_file()) if mods.is_dir() and not linked(mods) else 0
    return Instance(folder.name,ini_value(cfg,'name') or folder.name,folder,game,mc,loader,str(components.get(UIDS.get(loader),'')),count)
def instances(connection):
    if not connection.instances or not Path(connection.instances).exists():return []
    root=safe_dir(connection.instances);result=[]
    for p in sorted(root.iterdir(),key=lambda x:x.name.casefold()):
        if p.name.startswith('.') or linked(p) or not p.is_dir():continue
        try:result.append(inspect_instance(p))
        except (OSError,ValueError,TypeError):continue
    return result
def verify_instance(connection,instance):
    root=safe_dir(connection.instances)
    if instance.folder.parent!=root:raise ValueError('Instanz gehört nicht zum gewählten Prism-Ordner.')
    if not instance.id or Path(instance.id).name!=instance.id or instance.id in ('.','..'):raise ValueError('Ungültige Instanz-ID.')
    current=inspect_instance(root/instance.id)
    if current.game!=instance.game:raise ValueError('Instanz hat sich geändert. Liste aktualisieren.')
    return current
def launch(connection,instance):
    current=verify_instance(connection,instance)
    if bridge_pending(current):raise ValueError('Download Bridge noch offen. Erst fehlende Mods prüfen.')
    return subprocess.Popen([*connection.command(),'--launch',current.id],shell=False)
BRIDGE_MARKER='packsmith-bridge.json'
def bridge_pending(instance):
    marker=instance.folder/BRIDGE_MARKER
    return marker.exists() or linked(marker)

def show_instance(connection,instance):
    current=verify_instance(connection,instance)
    return subprocess.Popen([*connection.command(),'--show',current.id],shell=False)

def import_manifest(connection,path):
    path=Path(path).absolute()
    if path.suffix.lower()!='.zip' or any(linked(a) for a in (path,*path.parents)) or not path.is_file():raise ValueError('Ungültige Manifest-ZIP.')
    # This helper only accepts a manifest-only archive generated by Packsmith.
    with zipfile.ZipFile(path) as z:
        if sorted(z.namelist())!=['manifest.json','overrides/'] or z.getinfo('manifest.json').file_size>2*1024*1024:raise ValueError('Nur Packsmith-Manifest ohne eingebettete Dateien importieren.')
    return subprocess.Popen([*connection.command(),'--import',str(path)],shell=False)

def log_snapshot(game):
    game=Path(game)
    if not game.exists() and not linked(game):return {}
    game=safe_dir(game);result={}
    for folder in (game/'logs',game/'crash-reports'):
        if not folder.is_dir() or linked(folder):continue
        paths=[p for p in folder.iterdir() if p.is_file() and not linked(p) and p.suffix in ('.log','.txt')]
        for p in sorted(paths,key=lambda p:p.stat().st_mtime_ns,reverse=True)[:12]:
            st=p.stat()
            with p.open('rb') as f:
                f.seek(max(0,st.st_size-4096));tail=f.read(4096)
            result[str(p.relative_to(game))]=(st.st_mtime_ns,st.st_size,hashlib.sha256(tail).hexdigest())
    return result
def test_report(game,before):
    game=Path(game);after=log_snapshot(game)
    changed=[k for k,v in after.items() if before.get(k)!=v]
    if not changed:return 'Seit dem Teststart keine neuen oder geänderten Logs erkannt. Kein Nachweis eines erfolgreichen Minecraft-Starts.'
    out=['Seit Teststart neue/geänderte Dateien (letzte 512 KiB):']
    for name in sorted(changed,key=lambda k:after[k][0],reverse=True)[:5]:
        p=game/name
        if any(linked(a) for a in (p,*p.parents)):continue
        with p.open('rb') as f:
            f.seek(max(0,p.stat().st_size-512*1024));data=f.read(512*1024).decode('utf-8','replace')
        out.extend([name,redact(log_report(data))])
    out.append('Heuristische Hinweise. Auch ein leerer Fehlerbericht oder Launcher-Exitcode 0 beweist keinen erfolgreichen Spielstart.')
    return '\n\n'.join(out)
def metadata(uid):
    if uid not in {'net.minecraft','net.fabricmc.intermediary',*UIDS.values()}:raise ValueError('Unbekannte Metadatenkomponente.')
    try:obj=api(META+uid+'/index.json',limit=24*1024*1024,timeout=35)
    except CatalogHTTPError as e:raise ValueError(f'Prism: Versionsliste {uid} nicht abrufbar. {e}') from None
    if obj.get('uid')!=uid or not isinstance(obj.get('versions'),list):raise ValueError('Ungültiger Prism-Metadatenindex.')
    return obj['versions']
def valid_token(value):
    return isinstance(value,str) and TOKEN.fullmatch(value) is not None
def loader_choices(mc,loader,fetch):
    if not valid_token(mc):raise ValueError('Ungültige Minecraft-Version.')
    if loader=='vanilla':return ['']
    rows=fetch(UIDS[loader])
    if loader in ('fabric','quilt') and not any(x.get('version')==mc for x in fetch('net.fabricmc.intermediary')):return []
    valid=[]
    for x in rows:
        v=x.get('version');req=[r for r in x.get('requires',[]) if r.get('uid')=='net.minecraft']
        if not valid_token(v):continue
        if req and not all(r.get('equals')==mc for r in req):continue
        if loader in ('forge','neoforge') and not req:continue
        if x.get('type') not in (None,'release') and not x.get('recommended'):continue
        valid.append(x)
    valid.sort(key=lambda x:(bool(x.get('recommended')),x.get('releaseTime','')),reverse=True)
    return list(dict.fromkeys(x['version'] for x in valid))
MAX_PLAN_FILES=1024  # Technical safety bound, not a 16-mod selection cap.

def parse_projects(text):
    result=[];seen=set()
    for token in re.split(r'[\s,;]+',text.strip()):
        if not token:continue
        provider,pid=('CurseForge',token[3:]) if token.startswith('cf:') else ('Modrinth',token.removeprefix('mr:'))
        if not PROJECT.fullmatch(pid) or provider=='CurseForge' and not pid.isdigit():raise ValueError('Modrinth-ID/Slug oder cf:Zahl verwenden, keine URLs.')
        if (provider,pid) not in seen:seen.add((provider,pid));result.append((provider,pid))
    return result
# Verified public names of the four legacy project IDs reported in v1.9.3.
# Identity migration only: no version, availability or API cache.
LEGACY_CF_NAMES={'226410':'ProjectE','289412':'FTB Quests','404465':'FTB Library','404468':'FTB Teams'}
LEGACY_CF_SLUGS={'226410':'projecte','289412':'ftb-quests-forge','404465':'ftb-library-forge','404468':'ftb-teams-forge'}
UNKNOWN_CF='Unbekanntes CurseForge-Projekt'

def clean_project_names(names,tokens):
    if not isinstance(names,dict):return {}
    result={}
    for token in list(dict.fromkeys(tokens))[:MAX_PLAN_FILES]:
        name=names.get(token)
        if not isinstance(name,str):continue
        name=name.strip()
        if not name or len(name)>160 or any(ord(c)<32 for c in name) or name.isdigit() or name==token or name.startswith('Unbekanntes ') or '://' in name or redact(name)!=name:continue
        result[token]=name
    return result

def project_display_name(token,names=None):
    if token.startswith('cf:'):
        return LEGACY_CF_NAMES.get(token[3:]) or clean_project_names(names,[token]).get(token) or UNKNOWN_CF
    value=token.removeprefix('mr:')
    return clean_project_names(names,[token]).get(token) or (value.replace('-',' ').replace('_',' ') if not value.isdigit() and not re.fullmatch(r'(?=.*[A-Z])(?=.*[a-z])[A-Za-z0-9]{8}',value) else 'Unbekanntes Modrinth-Projekt')

def project_search_term(token,name=None):
    title=project_display_name(token,{token:name})
    return token.removeprefix('cf:').removeprefix('mr:') if title.startswith('Unbekanntes ') else title

def concept(session,model,prompt,history=(),cancel=None,*,target=None):
    if not session.ready or not model:raise ValueError('ChatGPT-Anmeldung, Credit-Sperre und Modell erforderlich.')
    if not prompt.strip() or len(prompt)>4000 or redact(prompt)!=prompt:raise ValueError('Konzepttext fehlt, ist zu lang oder enthält mögliche Geheimnisse.')
    from .chatgpt import check_cancel
    check_cancel(cancel)
    items=[{'role':m['role'],'content':redact(str(m['content']))[:8000]} for m in list(history)[-12:] if m.get('role') in ('user','assistant')]
    items.append({'role':'user','content':prompt})
    answer=session.response(model,items,
        'Entwirf oder überarbeite gemeinsam mit dem Nutzer ein Minecraft-Modpack-Konzept. Berücksichtige bisherige Chat-Entscheidungen; erkläre kurz und einfach auf Niveau der 10. Klasse. Wähle für den ersten Entwurf eine konkrete veröffentlichte Minecraft-Version und einen Loader (forge, neoforge, fabric, quilt oder vanilla); beachte explizite Nutzervorgaben. Gib zusätzlich minecraft und loader als JSON-Felder zurück. Zeige keine technischen Projekt-IDs im Konzepttext. Gib ausschließlich JSON mit name (kurzer Name), concept (deutscher Entwurf mit Progression, Markdown-Überschriften und Tabellen wenn sinnvoll; für Diagramme Codeblöcke chart, pie oder line mit Beschriftung | Zahl, für Abläufe flow mit einem Schritt pro Zeile; Questbook-Texte immer Englisch), mods (Liste gewünschter verständlicher Modnamen als Slugs unabhängig vom Anbieter; cf:Zahl nur bei sicher bekannter CurseForge-ID für einen sonst nicht eindeutig identifizierbaren Mod), mod_names (JSON-Objekt: jeder Eintrag aus mods als Schlüssel, vollständiger menschenlesbarer Modname als Wert; niemals Zahlen als Namen; keine erfundenen IDs, keine künstliche Mengenbegrenzung, nur notwendige Mods) zurück. Keine URLs, lokalen Pfade, Befehle oder behauptete Kompatibilität. Packsmith prüft Vorschläge separat. Keine Werkzeuge.'+(' Festes Ziel dieses Entwurfs: Minecraft '+target[0]+' / '+target[1]+'. Dieses Ziel niemals ändern.' if target and any(target) else ''),[],**({'cancel':cancel} if cancel is not None else {}))
    check_cancel(cancel)
    raw='\n'.join(c.get('text','') for o in answer.get('output',[]) if o.get('type')=='message' for c in o.get('content',[]) if c.get('type')=='output_text').strip()
    if raw.startswith(chr(96)*3):raw=re.sub(r'^'+re.escape(chr(96)*3)+r'(?:json)?\s*|\s*'+re.escape(chr(96)*3)+r'$', '',raw)
    obj=json.loads(raw)
    if not isinstance(obj,dict) or not isinstance(obj.get('name'),str) or not isinstance(obj.get('concept'),str) or not isinstance(obj.get('mods'),list):raise ValueError('KI-Konzept hat kein gültiges Format.')
    mods=[]
    for token in obj['mods']:
        if not isinstance(token,str) or not (PROJECT.fullmatch(token) or re.fullmatch(r'cf:[0-9]{1,101}',token)):continue
        mods.append(token)
    mc=obj.get('minecraft','');loader=obj.get('loader','')
    # Honor an unambiguous explicit version/loader in the initial user prompt.
    if not history:
        versions=set(re.findall(r'(?<![\w.])(?:1\.\d{1,2}(?:\.\d{1,2})?|\d{2}\.\d{1,2}(?:\.\d{1,2})?)(?![\w.])',prompt))
        loaders=set(x.lower() for x in re.findall(r'\b(neoforge|forge|fabric|quilt|vanilla)\b',prompt,re.I))
        if len(versions)==1:mc=next(iter(versions))
        if len(loaders)==1:loader=next(iter(loaders))
    if target:mc,loader=target[0] or mc,target[1] or loader
    if not isinstance(mc,str) or not re.fullmatch(r'\d+\.\d+(?:\.\d+)?',mc):mc=''
    if not isinstance(loader,str) or loader not in {*UIDS,'vanilla'}:loader=''
    return {'name':redact(obj['name'])[:80],'concept':redact(obj['concept'])[:8000],'mods':list(dict.fromkeys(mods)),'mod_names':clean_project_names(obj.get('mod_names'),mods),'minecraft':mc,'loader':loader}
def catalog_search(query,mc='',loader='',cf_key=''):
    """Public search across configured sources; results require explicit selection."""
    c=Catalog(mc or 'unknown',loader if loader in UIDS else 'forge',cf_key)
    rows=[];warnings=[]
    facets=[['project_type:mod']]
    if mc:facets.append(['versions:'+mc])
    if loader in UIDS:facets.append(['categories:'+loader])
    try:
        for x in c.mr('search',params={'query':query,'facets':json.dumps(facets),'limit':12})['hits']:
            pid=x.get('project_id')
            if isinstance(pid,str) and PROJECT.fullmatch(pid):
                rows.append(dict(token=pid,name=x.get('title') or pid,description=x.get('description',''),icon_url=x.get('icon_url'),provider='Modrinth',status='Noch nicht geprüft',ok=None))
    except (CatalogHTTPError,ValueError,OSError) as e:warnings.append('Modrinth: '+str(e))
    if cf_key:
        params={'gameId':432,'classId':6,'searchFilter':query,'pageSize':12}
        if mc:params['gameVersion']=mc
        if loader in UIDS:params['modLoaderType']=c.cf_loader
        try:
            for x in c.cf('mods/search',params=params):
                pid=str(x.get('id',''))
                if pid.isdigit():
                    rows.append(dict(token='cf:'+pid,name=x.get('name') or pid,description=x.get('summary',''),icon_url=(x.get('logo') or {}).get('thumbnailUrl'),provider='CurseForge',status='Noch nicht geprüft',ok=None))
        except (CatalogHTTPError,ValueError,OSError) as e:warnings.append('CurseForge: '+str(e))
    else:warnings.append('CurseForge-Projekte können im offiziellen Prism-Downloadfenster gesucht werden.')
    return rows,warnings

def catalog_card(token,cf_key='',*,names=None):
    """Resolve metadata only. Never change selection or approve a plan."""
    parsed=parse_projects(token)
    if len(parsed)!=1:raise ValueError('Ungültige Projektkennung.')
    provider,pid=parsed[0]
    c=Catalog('unknown','forge',cf_key)
    row=dict(token=token,name=project_display_name(token,names),provider=provider,icon_url=None,status='Noch nicht geprüft',ok=None)
    if provider=='CurseForge' and not cf_key:
        row.update(status='Über Prism beschaffbar prüfen · noch nicht verifiziert',ok=None)
        return row
    try:
        if provider=='Modrinth':
            data=c.mr('project/'+pid)
            if data.get('project_type')!='mod':raise ValueError('Kein Mod-Projekt.')
            row.update(name=data.get('title') or row['name'],icon_url=data.get('icon_url'))
        else:
            data=c.cf('mods/'+str(int(pid)))
            row.update(name=data.get('name') or row['name'],icon_url=(data.get('logo') or {}).get('thumbnailUrl'))
    except (CatalogHTTPError,ValueError,OSError) as e:
        row.update(status='Metadaten noch nicht bestätigt'+(' · über Prism suchen' if provider=='Modrinth' and isinstance(e,CatalogHTTPError) and e.status==404 else ' · '+str(e)),ok=None)
    return row

def version_key(v):
    return tuple(int(x) for x in v.split('.')) if re.fullmatch(r'\d+(?:\.\d+)*',v) else ()
class PlanCheckError(ValueError):
    def __init__(self,message,rows):
        super().__init__(message);self.rows=list(rows)

def recommend(projects,mc='',loader='',cf_key='',fetch=None,report=None):
    fetch=fetch or metadata
    if len(projects)>MAX_PLAN_FILES:raise ValueError(f'Technische Sicherheitsgrenze: {MAX_PLAN_FILES} Projekte.')
    if mc and not valid_token(mc):raise ValueError('Ungültige Minecraft-Version.')
    if loader and loader not in {*UIDS,'vanilla'}:raise ValueError('Unbekannter Loader.')
    if projects and loader=='vanilla':raise ValueError('Mods benötigen einen Modloader.')
    if any(p=='CurseForge' for p,_ in projects) and not (mc and loader):raise ValueError('Für CurseForge Minecraft-Version und Loader ausdrücklich auswählen.')
    base=Catalog('unknown','forge',cf_key);canonical=[];common=None
    rows_report=report if report is not None else []
    errors=[]
    for provider,pid in projects:
        original=pid;title=project_display_name(('cf:' if provider=='CurseForge' else '')+pid);icon=None
        try:
            if provider=='Modrinth':
                info=base.mr('project/'+pid)
                title=str(info.get('title') or pid);icon=info.get('icon_url')
                if info.get('project_type')!='mod' or not PROJECT.fullmatch(str(info.get('id',''))):raise ValueError('Kein Mod-Projekt.')
                pid=info['id'];rows=base.mr('project/'+pid+'/version',limit=24*1024*1024)
                combos={(g,l) for v in rows if v.get('version_type')=='release' for g in v.get('game_versions',[]) if valid_token(g) for l in v.get('loaders',[]) if l in UIDS and (not mc or mc==g) and (not loader or loader==l)}
                if not combos:raise ValueError('Keine passende stabile Version. Version oder Loader ändern.')
                common=combos if common is None else common&combos
            else:
                if not cf_key:raise ValueError('Externe Beschaffung über Prism noch nicht geprüft.')
                c=Catalog(mc,loader,cf_key);info=c.cf('mods/'+str(int(pid)))
                title=str(info.get('name') or pid);icon=(info.get('logo') or {}).get('thumbnailUrl')
                if not c.versions(pid,provider):raise ValueError('Keine passende CurseForge-Version.')
            canonical.append((provider,pid,title))
            rows_report.append({'token':('cf:' if provider=='CurseForge' else '')+original,'name':title,'icon_url':icon,'status':'Projekt gefunden','ok':True})
        except (CatalogHTTPError,ValueError) as e:
            msg=str(e)
            if isinstance(e,CatalogHTTPError) and e.status==404:msg=f'{provider}: Projekt oder Version nicht gefunden. '+('Auch im offiziellen Prism-Client suchen; ' if provider=='Modrinth' else '')+'Mod ersetzen oder entfernen.'
            rows_report.append({'token':('cf:' if provider=='CurseForge' else '')+original,'name':title,'icon_url':icon,'status':msg,'ok':False})
            errors.append(title+': '+msg)
            if isinstance(e,CatalogHTTPError) and e.status==429:break
    if errors:raise PlanCheckError('Plan nicht freigegeben:\n'+'\n'.join(errors),rows_report)
    canonical=list(dict.fromkeys(canonical))
    releases={x['version'] for x in fetch('net.minecraft') if x.get('type')=='release' and valid_token(x.get('version'))}
    if common is None:common={(v,l) for v in releases for l in ([loader] if loader else ['fabric'])}
    options=[(g,l) for g,l in common if g in releases and (not mc or mc==g) and (not loader or loader==l)]
    options.sort(key=lambda p:(version_key(p[0]),p[0],p[1]),reverse=True)
    if not options:raise PlanCheckError('Keine gemeinsame veröffentlichte Minecraft-/Loader-Version. Modauswahl ändern.',rows_report)
    cached={}
    def cached_fetch(uid):
        if uid not in cached:cached[uid]=fetch(uid)
        return cached[uid]
    for g,l in options[:30]:
        versions=loader_choices(g,l,cached_fetch)
        if versions:return g,l,versions,canonical
    raise PlanCheckError('Kein bestätigter Prism-Loader für die geprüften Kandidaten.',rows_report)
@dataclass(frozen=True)
class Plan:
    name:str
    minecraft:str
    loader:str
    loader_version:str
    projects:tuple
    files:tuple
def valid_name(name):
    return isinstance(name,str) and SAFE_NAME.fullmatch(name) and not name.endswith(('.', ' ')) and name.split('.')[0].lower() not in RESERVED
def make_plan(name,projects,mc='',loader='',loader_version='',cf_key='',fetch=None,report=None):
    name=name.strip()
    if not valid_name(name):raise ValueError('Kurzen, gültigen Instanznamen eingeben.')
    mc,loader,versions,canonical=recommend(projects,mc,loader,cf_key,fetch,report) if report is not None else recommend(projects,mc,loader,cf_key,fetch)
    lv=loader_version or versions[0]
    if lv not in versions:raise ValueError('Loader-Version nicht in bestätigten Prism-Metadaten.')
    files={};seen={}
    if canonical:
        catalog=Catalog(mc,loader,cf_key)
        for provider,pid,title in canonical:
            try:planned=catalog.plan(pid,provider)
            except (CatalogHTTPError,ValueError) as e:
                for row in report or []:
                    if row['name']==title:row['ok']=False;row['status']='Dateien oder Pflichtabhängigkeiten nicht auflösbar: '+str(e)
                raise PlanCheckError(f'{title}: Dateien oder Pflichtabhängigkeiten nicht auflösbar. {e}',report or []) from None
            for f in planned:
                k=(provider,f['project'])
                if k in seen and seen[k]!=f['version']:raise ValueError('Widersprüchliche Abhängigkeitsversionen.')
                seen[k]=f['version'];path=f['path'].casefold()
                if path in files and files[path]!=f:raise ValueError('Kollidierende Installationsdateien.')
                files[path]=f
                if len(files)>MAX_PLAN_FILES:raise ValueError(f'Installationsplan überschreitet {MAX_PLAN_FILES} Dateien.')
        for f in files.values():
            if f['provider']=='Modrinth':
                try:v=catalog.mr('version/'+f['version'])
                except CatalogHTTPError as e:raise PlanCheckError(f'{f["path"]}: Versionsprüfung fehlgeschlagen. {e}',report or []) from None
                for d in v.get('dependencies',[]):
                    if d.get('dependency_type')!='incompatible':continue
                    other=seen.get(('Modrinth',d.get('project_id')))
                    if (other and (not d.get('version_id') or other==d['version_id'])) or (d.get('version_id') and d['version_id'] in [ver for (provider,_),ver in seen.items() if provider=='Modrinth']):raise ValueError('Veröffentlichter Modkonflikt im Plan.')
    if report is not None:
        for row in report:row['status']='Passende Version und Pflichtabhängigkeiten geprüft'
    return Plan(name,mc,loader,lv,tuple(canonical),tuple(files.values()))
def describe(plan):
    return '\n'.join([plan.name,f'Minecraft {plan.minecraft} · {plan.loader} {plan.loader_version}',
        f'{len(plan.projects)} gewünschte Projekte · {len(plan.files)} Installationsdateien (inkl. Pflichtabhängigkeiten)',
        '',*[f'{title} ({provider})' for provider,pid,title in plan.projects],
        '',*[f"{f['path']} · {f['display_version']} · {('Lokale Kopie · '+f['provider']+' verifiziert') if f.get('local_path') and f['provider'] in ('Modrinth','GitHub') else f['provider']}" for f in plan.files],
        '', 'Versions-/Abhängigkeitsmetadaten geprüft; keine Laufzeitgarantie. JARs enthalten ausführbaren Code. Prism lädt Minecraft/Java/Loader beim Start selbst.'])
def materialize(mods,plan,progress=lambda s:None,resolve=None,*,existing=None,existing_hashes=None):
    from . import dependencies
    metas=dict(existing or {});owners={mid:name for name,m in metas.items() for mid in m.versions};digests=dict(existing_hashes or {});origins={name:'Vorhanden' for name in metas};names={'mods/'+n.casefold() for n in metas};total=0;completed=[];attempted=set();queue=list(plan.files);expected=set()
    while True:
        for n,f in enumerate(queue,len(completed)+1):
            rel=f['path']
            if not isinstance(rel,str) or not rel.startswith('mods/') or rel.count('/')!=1 :raise ValueError('Unsicherer Dateiname.')
            filename=rel.split('/',1)[1]
            if not filename or len(filename)>240 or filename.startswith('.') or not filename.lower().endswith('.jar') or re.search(r'[\\:<>"|?*\x00-\x1f]',filename):raise ValueError('Unsicherer Dateiname.')
            if filename.split('.')[0].lower() in RESERVED:raise ValueError('Reservierter Dateiname.')
            hashes={k:v for k,v in f['hashes'].items() if k in ('sha512','sha256','sha1','md5')}
            if not hashes:raise ValueError('Datei ohne Prüfsumme.')
            progress(f'Moddatei {n}: {filename}')
            blob=None
            if f.get('local_path'):
                source=Path(f['local_path'])
                try:
                    if f['provider'] not in ('Lokal','Modrinth','GitHub') or not source.is_absolute() or source.parent.name!='mods' or any(linked(a) for a in (source,*source.parents)) or not source.is_file():raise ValueError('Lokale Quelldatei nicht mehr sicher verfügbar.')
                    with source.open('rb') as stream:candidate=stream.read(160*1024*1024+1)
                    if len(candidate)>160*1024*1024:raise ValueError('Lokale Datei zu groß.')
                    if any(hashlib.new(k,candidate).hexdigest().lower()!=str(v).lower() for k,v in hashes.items()):raise ValueError('Falsche Prüfsumme: '+filename)
                    blob=candidate
                except (OSError,ValueError):
                    if f['provider'] not in ('Modrinth','GitHub') or not f.get('url','').startswith('https://'):raise
                    progress('Lokale Kopie nicht mehr passend; lade exakt geplante Datei: '+filename)
            if blob is None:
                if not f.get('url','').startswith('https://'):raise ValueError('Download ohne sichere URL.')
                blob=request(f['url'],limit=160*1024*1024,timeout=120)
            total+=len(blob)
            if total>1024*1024*1024:raise ValueError('Gesamtplan überschreitet 1 GiB.')
            if any(hashlib.new(k,blob).hexdigest().lower()!=str(v).lower() for k,v in hashes.items()):raise ValueError('Falsche Prüfsumme: '+filename)
            digest=hashlib.sha256(blob).hexdigest()
            with tempfile.TemporaryDirectory(prefix='.packsmith-candidate-',dir=mods.parent) as tmp:
                p=Path(tmp)/filename
                with p.open('xb') as out:out.write(blob)
                if not zipfile.is_zipfile(p):raise ValueError('Ungültiges JAR: '+filename)
                info=target_mod_info(jar_info(p),plan.loader,plan.minecraft);current={x for x in info['ids'] if x}
                if info['issue']:raise ValueError('Mod-Metadaten nicht lesbar: '+filename)
                if not loader_matches(info,plan.loader,plan.minecraft):raise ValueError('JAR-Loader stimmt nicht mit dem Plan überein: '+filename+' · erwartet '+plan.loader+' · erkannt '+(', '.join(info['loaders']) or info['loader']))
                if f['provider']=='GitHub' and not current:raise ValueError('Entwicklerdatei ohne Mod-ID: '+filename)
                if f.get('expected_ids') and not set(f['expected_ids']).issubset(current):raise ValueError('Mod-Identität hat sich geändert: '+filename)
                meta=dependencies.metadata(p,plan.loader,plan.minecraft)
                overlap=current & owners.keys()
                previous={owners[mid] for mid in overlap}
                same_name=next((name for name in metas if name.casefold()==filename.casefold()),None)
                if same_name:previous.add(same_name)
                identical=next((name for name in previous if digests.get(name)==digest and metas[name].versions==meta.versions),None)
                if identical and previous=={identical}:
                    progress('Identische Moddatei zusammengeführt: '+filename+' → '+identical)
                    continue
                if previous:
                    details=[]
                    for name in sorted(previous):
                        relevant=sorted(mid for mid in overlap if owners[mid]==name)
                        old=', '.join(mid+'='+('/'.join(sorted(metas[name].versions.get(mid,()))) or '?') for mid in relevant)
                        new=', '.join(mid+'='+('/'.join(sorted(meta.versions.get(mid,()))) or '?') for mid in relevant)
                        details.append(name+' ('+origins[name]+', '+old+') / '+filename+' ('+f['provider']+', '+new+')')
                    raise ValueError(('Doppelte Mod-ID: '+', '.join(sorted(overlap)) if overlap else 'Doppelter Dateiname: '+filename)+'\n'+'\n'.join(details)+'\nUnterschiedliche Dateien; keine sichere automatische Versionswahl. Entwurf bleibt erhalten.')
                dest=mods/filename
                if dest.exists() or linked(dest):raise ValueError('Dateiziel existiert bereits: '+filename)
                os.rename(p,dest)
                for mid in current:owners[mid]=filename
                digests[filename]=digest;origins[filename]=f['provider'];names.add(rel.casefold())
                metas[filename]=meta
                completed.append({**f,'hashes':{**hashes,'sha256':digest}})
        provided={mid for m in metas.values() for mid in m.versions}
        if expected-provided:raise ValueError('Beschaffte Datei enthält nicht die benötigte Mod-ID: '+', '.join(sorted(expected-provided)))
        missing,conflicts,warnings=dependencies.assess(metas.values(),plan.minecraft,plan.loader,plan.loader_version)
        if conflicts:raise ValueError('Versionskonflikt: '+'; '.join(conflicts))
        if not missing or resolve is None:return tuple(completed),missing,warnings
        queue=[];queued={};expected=set()
        for mid in sorted(missing):
            if mid in attempted:continue
            attempted.add(mid)
            if len(attempted)>128:raise ValueError('Zu viele automatisch nachzuladende Pflichtabhängigkeiten.')
            rules=[(rule,kind) for m in metas.values() for dep,rule,kind,owner in m.requires if dep==mid]
            found=tuple(resolve(mid,replace(plan,files=tuple(plan.files)+tuple(completed)+tuple(queued.values())),rules))
            if found:expected.add(mid)
            for f in found:
                key=f['path'].casefold()
                # A repeated name is not proof of identical content. Validate candidates rather than silently skipping.
                signature=(key,f['provider'],str(f['project']),str(f['version']),tuple(sorted(f['hashes'].items())))
                if signature not in queued:queued[signature]=f
        queue=list(queued.values())
        if not queue:return tuple(completed),missing,warnings
        if len(queue)+len(metas)>MAX_PLAN_FILES*2:raise ValueError('Installationsplan zu groß.')

def create(connection,plan,progress=lambda s:None,*,bridge_missing=(),resolve=None,allow_dependency_bridge=False):
    """Only writes a brand-new instance; instance.cfg is published last."""
    root=checked_root(connection);data=safe_dir(connection.data)
    if not valid_name(plan.name) or not valid_token(plan.minecraft) or plan.loader not in {*UIDS,'vanilla'} or (plan.loader!='vanilla' and not valid_token(plan.loader_version)):raise ValueError('Ungültiger Instanzplan.')
    if len(plan.files)>MAX_PLAN_FILES or (plan.loader=='vanilla' and plan.files):raise ValueError('Ungültiger Installationsplan.')
    slug=re.sub(r'[^A-Za-z0-9_-]+','-',plan.name).strip('-_')[:48] or 'modpack'
    target=root/('packsmith-'+slug+'-'+uuid.uuid4().hex[:12])
    with tempfile.TemporaryDirectory(prefix='.packsmith-',dir=root) as tmp:
        stage=Path(tmp);game=stage/'minecraft';mods=game/'mods';mods.mkdir(parents=True)
        installed,missing,warnings=materialize(mods,plan,progress,resolve)
        plan=replace(plan,files=installed)
        if missing:
            if not bridge_missing and not allow_dependency_bridge:raise ValueError('Pflichtabhängigkeiten fehlen: '+', '.join(sorted(missing))+'. Keine Instanz erstellt.')
            existing_tokens={x['token'] for x in bridge_missing}
            bridge_missing=tuple(bridge_missing)+tuple(dict(token=mid,name=mid,ok=False,kind='dependency') for mid in sorted(missing) if mid not in existing_tokens)
        if warnings:progress('Hinweise zu nicht vollständig prüfbaren Versionsregeln: '+str(len(warnings)))
        components=[{'uid':'net.minecraft','version':plan.minecraft,'important':True}]
        if plan.loader!='vanilla':components.append({'uid':UIDS[plan.loader],'version':plan.loader_version})
        (stage/'mmc-pack.json').write_text(json.dumps({'formatVersion':1,'components':components},indent=2),encoding='utf-8')
        (stage/'instance.cfg').write_text('InstanceType=OneSix\nname='+plan.name+'\niconKey=default\n',encoding='utf-8')
        if bridge_missing:
            from .bridge import make_record
            (stage/BRIDGE_MARKER).write_text(json.dumps(make_record(plan,bridge_missing),ensure_ascii=False),encoding='utf-8')
        progress('Neue Instanz bereitstellen')
        if checked_root(connection)!=root or safe_dir(data)!=data:raise ValueError('Prism-Ordner hat sich geändert.')
        target.mkdir(exist_ok=False)
        try:
            for name in ('minecraft','mmc-pack.json',*((BRIDGE_MARKER,) if bridge_missing else ()), 'instance.cfg'):
                if linked(target) or (target/name).exists() or linked(target/name):raise ValueError('Zielkonflikt; keine Datei überschrieben.')
                os.rename(stage/name,target/name)
        except Exception as e:
            try:target.rmdir()
            except OSError:pass
            raise RuntimeError('Bereitstellung unterbrochen. Nur neuen Packsmith-Ordner in Prism prüfen; bestehende Instanzen wurden nicht ersetzt.') from e
    return inspect_instance(target)
