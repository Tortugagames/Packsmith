"""Windows Credential Manager; no plaintext fallback. Keys are scoped to exact API base."""
import ctypes, hashlib, os, re
from ctypes import wintypes as W
from urllib.parse import urlsplit

def api_base(value):
    p=urlsplit(value.strip().rstrip('/'))
    if not p.hostname or p.username or p.password or p.query or p.fragment or p.scheme not in ('http','https'):
        raise ValueError('Ungültige API-Adresse. Keine Zugangsdaten in der URL.')
    if p.scheme=='http' and p.hostname not in ('localhost','127.0.0.1','::1'):
        raise ValueError('Nur HTTPS oder lokale HTTP-Endpunkte sind erlaubt.')
    if any(c.isspace() for c in value) or '\\' in value: raise ValueError('Ungültige API-Adresse.')
    return value.strip().rstrip('/')

def target(base, kind='ai'):
    if kind not in ('ai','curseforge'): raise ValueError('Unbekannter Schlüsseltyp.')
    base=api_base(base) if kind=='ai' else 'https://api.curseforge.com/v1'
    return 'Packsmith:'+kind+':'+hashlib.sha256(base.encode()).hexdigest()

def available(): return os.name=='nt'

class Credential(ctypes.Structure):
    _fields_=[('Flags',W.DWORD),('Type',W.DWORD),('TargetName',W.LPWSTR),('Comment',W.LPWSTR),('LastWritten',W.FILETIME),('CredentialBlobSize',W.DWORD),('CredentialBlob',ctypes.POINTER(ctypes.c_ubyte)),('Persist',W.DWORD),('AttributeCount',W.DWORD),('Attributes',ctypes.c_void_p),('TargetAlias',W.LPWSTR),('UserName',W.LPWSTR)]

def _api():
    if not available(): raise RuntimeError('Geschütztes Speichern ist nur unter Windows verfügbar. Schlüssel bleibt für diese Sitzung im Speicher.')
    a=ctypes.WinDLL('Advapi32',use_last_error=True)
    a.CredReadW.argtypes=[W.LPCWSTR,W.DWORD,W.DWORD,ctypes.POINTER(ctypes.POINTER(Credential))]; a.CredReadW.restype=W.BOOL
    a.CredWriteW.argtypes=[ctypes.POINTER(Credential),W.DWORD]; a.CredWriteW.restype=W.BOOL
    a.CredDeleteW.argtypes=[W.LPCWSTR,W.DWORD,W.DWORD]; a.CredDeleteW.restype=W.BOOL
    a.CredFree.argtypes=[ctypes.c_void_p]; a.CredFree.restype=None
    return a

def _error(): return OSError('Windows-Anmeldeinformationsverwaltung: Fehler '+str(ctypes.get_last_error()))

def read(base,kind='ai'):
    if not available(): return ''
    a=_api(); p=ctypes.POINTER(Credential)()
    if not a.CredReadW(target(base,kind),1,0,ctypes.byref(p)):
        if ctypes.get_last_error()==1168:return ''
        raise _error()
    try: return ctypes.string_at(p.contents.CredentialBlob,p.contents.CredentialBlobSize).decode('utf-8')
    finally:a.CredFree(p)

def write(base,key,kind='ai'):
    if not key:raise ValueError('Bitte zuerst einen Schlüssel eingeben.')
    b=key.encode('utf-8')
    if len(b)>2560:raise ValueError('Schlüssel zu lang.')
    a=_api(); buf=(ctypes.c_ubyte*len(b)).from_buffer_copy(b)
    c=Credential(); c.Type=1; c.TargetName=target(base,kind); c.CredentialBlobSize=len(b); c.CredentialBlob=ctypes.cast(buf,ctypes.POINTER(ctypes.c_ubyte)); c.Persist=2; c.UserName='Packsmith'
    try:
        if not a.CredWriteW(ctypes.byref(c),0):raise _error()
    finally:ctypes.memset(buf,0,len(b))

def delete(base,kind='ai'):
    a=_api()
    if not a.CredDeleteW(target(base,kind),1,0) and ctypes.get_last_error()!=1168:raise _error()

def scrub(value,*keys):
    for key in keys:
        if key:value=value.replace(key,'[API-Schlüssel entfernt]')
    return re.sub(r'\bsk-[A-Za-z0-9_-]{12,}\b','[API-Schlüssel entfernt]',value)
