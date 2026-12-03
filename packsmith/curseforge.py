"""Local, keyless launcher discovery; no internal client endpoints."""
from pathlib import Path
from dataclasses import dataclass
import json, os, re, subprocess, urllib.parse, io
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

def read_profile(folder):
    p=folder/'minecraftinstance.json'
    if any(prism.linked(a) for a in (p,*p.parents)) or not p.is_file():return {}
    try:
        with p.open('rb') as f:raw=f.read(16*1024*1024+1)
        if len(raw)>16*1024*1024:return {}
        obj=json.loads(raw)
        return obj if isinstance(obj,dict) else {}
    except (OSError,ValueError):return {}

def inspect_instance(folder):
    folder=prism.safe_dir(folder)
    if folder.name.startswith('.'):raise ValueError('Keine Instanz.')
    marker=folder/'minecraftinstance.json'
    raw=read_profile(folder)
    if not raw and not (marker.is_file() and not prism.linked(marker)) and not any((folder/n).is_dir() and not prism.linked(folder/n) for n in ('mods','config','logs','saves')):
        raise ValueError('Keine erkennbare CurseForge-Instanz.')
    manifest={}
    try:
        obj=json.loads(prism.small_text(folder/'manifest.json'))
        if isinstance(obj,dict) and isinstance(obj.get('minecraft'),dict):manifest=obj['minecraft']
    except (OSError,ValueError,TypeError):pass
    mc=raw.get('gameVersion') or manifest.get('version')
    if not prism.valid_token(mc):mc='unbekannt'
    name=raw.get('name')
    if not isinstance(name,str) or not name.strip():name=folder.name
    base=raw.get('baseModLoader')
    identifier=base.get('name','') if isinstance(base,dict) else ''
    if not identifier:
        options=manifest.get('modLoaders',[])
        if isinstance(options,list):
            identifier=next((x.get('id','') for x in options if isinstance(x,dict) and x.get('primary') is True),'')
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
    candidates=[folder/(stem+ext) for stem in ('icon','pack','instance','profile','profileImage','logo','thumbnail','avatar') for ext in ('.png','.jpg','.jpeg','.webp','.gif')]
    if isinstance(connection,prism.Connection):
        key=prism.ini_value(folder/'instance.cfg','iconKey')
        if re.fullmatch(r'[A-Za-z0-9_-][A-Za-z0-9_.-]{0,100}',key):
            icon_dir=Path(prism.ini_value(Path(connection.data)/'prismlauncher.cfg','IconsDir') or 'icons')
            if not icon_dir.is_absolute():icon_dir=Path(connection.data)/icon_dir
            candidates.extend((icon_dir/(key+'.png'),folder/(key+'.png')))
    else:
        try:
            raw=read_profile(folder)
            for field in ('profileImagePath','iconPath','thumbnailPath','imagePath','logoPath','avatarPath'):
                value=raw.get(field)
                if isinstance(value,str):
                    p=Path(value)
                    if not p.is_absolute():p=folder/p
                    if p.is_relative_to(folder) and '..' not in p.parts:candidates.append(p)
        except (OSError,ValueError,AttributeError):pass
    # CurseForge custom profile artwork is commonly in profileImage/.
    image_folder=folder/'profileImage'
    try:
        if image_folder.is_dir() and not prism.linked(image_folder):
            candidates.extend(sorted((p for p in image_folder.iterdir() if p.suffix.lower() in ('.png','.jpg','.jpeg','.gif','.webp')),key=lambda p:p.name.casefold())[:16])
    except OSError:pass
    if instance.game!=folder:candidates.extend(instance.game/n for n in ('icon.png','pack.png','instance.png'))
    for p in candidates:
        try:
            if p.suffix.lower() not in ('.png','.jpg','.jpeg','.webp','.gif') or any(prism.linked(a) for a in (p,*p.parents)) or not p.is_file():continue
            with p.open('rb') as f:data=f.read(4*1024*1024+1)
            if artwork.valid_png(data):return data
            if len(data)>4*1024*1024:continue
            try:
                from PIL import Image
                with Image.open(io.BytesIO(data)) as im:
                    if im.width>4096 or im.height>4096 or im.format not in ('PNG','JPEG','WEBP','GIF'):continue
                    im.thumbnail((128,128));out=io.BytesIO();im.convert('RGBA').save(out,format='PNG')
                    if artwork.valid_png(out.getvalue()):return out.getvalue()
            except (ImportError,OSError,ValueError):pass
        except (OSError,ValueError):continue
    return None

def search_url(query):
    if not isinstance(query,str) or not query.strip() or len(query)>200:raise ValueError('Modname eingeben (max. 200 Zeichen).')
    return 'https://www.curseforge.com/minecraft/search?'+urllib.parse.urlencode({'class':'mc-mods','search':query.strip()})

def open_client(connection):
    return subprocess.Popen(connection.command(),shell=False)
