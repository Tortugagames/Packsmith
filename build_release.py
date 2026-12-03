from pathlib import Path
import hashlib, json, zipfile
from packsmith import __version__ as version
from packsmith.updater import REQUIRED, allowed, unpack
root=Path(__file__).resolve().parent
files={p.relative_to(root).as_posix():p.read_bytes() for p in [*root.glob('*'),*root.glob('packsmith/*.py'),*root.glob('tests/*.py')] if p.is_file() and allowed(p.relative_to(root).as_posix()) and p.name!='release-manifest.json'}
assert REQUIRED <= files.keys()
files['release-manifest.json']=json.dumps({'version':version,'files':{k:hashlib.sha256(v).hexdigest() for k,v in files.items()}},indent=2).encode()
out=root/'dist';out.mkdir(exist_ok=True)
p=out/f'Packsmith-{version}.zip'
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
    for k,v in sorted(files.items()):z.writestr('Packsmith/'+k,v)
unpack(p.read_bytes(),'0.0.0',version)
p.with_suffix('.zip.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n')
print(p)

# Standalone Recovery is distributed separately and also bundled for internal handoff.
recovery=out/'Packsmith-Recovery.pyw'
recovery.write_bytes((root/'packsmith'/'recovery.py').read_bytes())
recovery.with_suffix('.pyw.sha256').write_text(hashlib.sha256(recovery.read_bytes()).hexdigest()+'  '+recovery.name+'\n')
