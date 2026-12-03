"""Local, keyless launcher discovery; no internal client endpoints."""
from pathlib import Path
from dataclasses import dataclass
import json, os, re, subprocess, urllib.parse
from . import prism, artwork

@dataclass(frozen=True)
class Connection:
    instances: str
    executable: str = ''
    def command(self):
        p=Path(self.executable)
        if not self.executable or not p.is_absolute() or any(prism.linked(a) for a in (p,*p.parents)) or not p.is_file():
            raise ValueError('CurseForge-Programmdatei auswählen.')
        if p.suffix.lower() in ('.bat','.cmd','.ps1','.sh','.lnk') or (os.name=='nt' and p.suffix.lower()!='.exe'):
            raise ValueError('Direkte Programmdatei auswählen.')
        if os.name!='nt' and not os.access(p,os.X_OK):raise ValueError('Datei ist nicht ausführbar.')
        return [str(p)]

def discover(cfg):
    value=cfg.get('curseforge_instances','')
    if not value:
        home=Path.home()
        value=next((str(p) for p in (home/'curseforge/minecraft/Instances',home/'Documents/curseforge/minecraft/Instances',home/'Documents/Curse/Minecraft/Instances') if p.is_dir()),'')
    exe=cfg.get('curseforge_executable','')
    if not value:return Connection('',exe)
    root=prism.safe_dir(value)
    if root.name.casefold()!='instances':raise ValueError('Bitte CurseForge-Unterordner Instances auswählen.')
    return Connection(str(root),exe)

def inspect_instance(folder):
    folder=prism.safe_dir(folder)
    if folder.name.startswith('.'):raise ValueError('Keine Instanz.')
    raw=json.loads(prism.small_text(folder/'minecraftinstance.json'))
    if not isinstance(raw,dict):raise ValueError('Ungültige Instanzmetadaten.')
    mc=raw.get('gameVersion')
    if not prism.valid_token(mc):mc='unbekannt'
    name=raw.get('name')
    if not isinstance(name,str) or not name.strip():name=folder.name
    base=raw.get('baseModLoader')
    identifier=base.get('name','') if isinstance(base,dict) else ''
    match=re.fullmatch(r'(neoforge|forge|fabric|quilt)-([A-Za-z0-9_.+-]{1,101})',identifier,re.I) if isinstance(identifier,str) else None
    loader,lv=(match[1].lower(),match[2]) if match else ('unbekannt','')
    mods=folder/'mods'
    count=sum(1 for p in mods.iterdir() if p.name.lower().endswith(('.jar','.jar.disabled')) and not prism.linked(p) and p.is_file()) if mods.is_dir() and not prism.linked(mods) else 0
    return prism.Instance(folder.name,name[:200],folder,folder,mc,loader,lv,count)

def instances(connection):
    if not connection.instances:return []
    root=prism.safe_dir(connection.instances);result=[]
    for p in sorted(root.iterdir(),key=lambda x:x.name.casefold()):
        if not p.is_dir() or prism.linked(p):continue
        try:result.append(inspect_instance(p))
        except (OSError,ValueError,TypeError):continue
    return result

def verify_instance(connection,instance):
    root=prism.safe_dir(connection.instances)
    if instance.folder.parent!=root or not instance.id or Path(instance.id).name!=instance.id or instance.id in ('.','..'):
        raise ValueError('Instanz gehört nicht zum gewählten CurseForge-Ordner.')
    current=inspect_instance(root/instance.id)
    if current.game!=instance.game:raise ValueError('Instanz hat sich geändert. Liste aktualisieren.')
    return current

def local_icon(instance,connection):
    folder=instance.folder
    candidates=[folder/n for n in ('icon.png','pack.png','instance.png','profile.png','logo.png','thumbnail.png')]
    if isinstance(connection,prism.Connection):
        key=prism.ini_value(folder/'instance.cfg','iconKey')
        if re.fullmatch(r'[A-Za-z0-9_-][A-Za-z0-9_.-]{0,100}',key):
            icon_dir=Path(prism.ini_value(Path(connection.data)/'prismlauncher.cfg','IconsDir') or 'icons')
            if not icon_dir.is_absolute():icon_dir=Path(connection.data)/icon_dir
            candidates.extend((icon_dir/(key+'.png'),folder/(key+'.png')))
    else:
        try:
            raw=json.loads(prism.small_text(folder/'minecraftinstance.json'))
            for field in ('profileImagePath','iconPath','thumbnailPath'):
                value=raw.get(field)
                if isinstance(value,str):
                    p=Path(value)
                    if not p.is_absolute():p=folder/p
                    if p.is_relative_to(folder) and '..' not in p.parts:candidates.append(p)
        except (OSError,ValueError,AttributeError):pass
    if instance.game!=folder:candidates.extend(instance.game/n for n in ('icon.png','pack.png','instance.png'))
    for p in candidates:
        try:
            if p.suffix.lower()!='.png' or any(prism.linked(a) for a in (p,*p.parents)) or not p.is_file():continue
            with p.open('rb') as f:data=f.read(800001)
            if artwork.valid_png(data):return data
        except (OSError,ValueError):continue
    return None

def search_url(query):
    if not isinstance(query,str) or not query.strip() or len(query)>200:raise ValueError('Modname eingeben (max. 200 Zeichen).')
    return 'https://www.curseforge.com/minecraft/search?'+urllib.parse.urlencode({'class':'mc-mods','search':query.strip()})

def open_client(connection):
    return subprocess.Popen(connection.command(),shell=False)
