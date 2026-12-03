"""Official Sign in with ChatGPT (local OSS flow). No API-key inference path."""
from __future__ import annotations
import base64, ctypes, hashlib, hmac, json, os, re, secrets, time, uuid, webbrowser, threading, socket
import urllib.request, urllib.parse, urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from .core import APP_DIR, atomic_write
from .credentials import scrub

AUTH = 'https://auth.openai.com'
RESOURCE = 'https://api.openai.com/v1'
AUTHORIZE = AUTH + '/api/accounts/authorize'
TOKEN = AUTH + '/api/accounts/oauth/token'
JWKS = AUTH + '/.well-known/jwks.json'
DISCOVERY = AUTH + '/.well-known/openid-configuration'
USAGE = 'https://chatgpt.com/settings/usage'
SCOPE = 'openid profile email offline_access resource.invoke chatgpt.tokens.use.direct'
DIRECT = 'chatgpt.tokens.use.direct'
CALLBACK = '/auth/callback'
MAX = 16 * 1024 * 1024

class PlanError(RuntimeError):
    def __init__(self, status, code='unknown_error', request_id=''):
        self.status = status
        self.code = code if isinstance(code,str) and re.fullmatch(r'[A-Za-z0-9_.-]{1,100}',code) else 'unknown_error'
        request_id = request_id if isinstance(request_id,str) and re.fullmatch(r'[A-Za-z0-9_.-]{1,120}',request_id) else ''
        if status == 429 or self.code == 'subscription_sharing_usage_limit_exceeded':
            msg = 'ChatGPT-Nutzungslimit erreicht. Keine weitere automatische Anfrage. Prüfe Einstellungen > Nutzung: ' + USAGE
        elif status == 401:
            msg = 'ChatGPT-Anmeldung nicht akzeptiert. Bitte erneut anmelden.'
        elif self.code == 'subscription_sharing_user_not_eligible':
            msg = 'Dieses Konto oder dieser Workspace ist nicht für ChatGPT-Plannutzung berechtigt.'
        elif self.code == 'subscription_sharing_unsupported_capability':
            msg = 'Das gewählte Modell oder eine Funktion wird für ChatGPT-Plannutzung noch nicht unterstützt. Anderes Modell wählen.'
        else:
            msg = 'ChatGPT-Verbindung fehlgeschlagen.'
        super().__init__(f'{msg} (HTTP {status}, {self.code})' + (f' · Request {request_id}' if request_id else ''))

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise RuntimeError('Unerwartete Weiterleitung der ChatGPT-Anmeldung blockiert.')

def _open(url, *, form=None, body=None, token=None, timeout=40):
    # All credential-bearing requests are fixed to the documented HTTPS origins.
    u = urllib.parse.urlsplit(url)
    if u.scheme != 'https' or u.netloc not in ('auth.openai.com','api.openai.com') or u.query or u.fragment:
        raise ValueError('Unzulässiger ChatGPT-Endpunkt.')
    if token is not None and (u.netloc != 'api.openai.com' or not isinstance(token,str) or not token or token.startswith('sk-') or any(c.isspace() for c in token)):
        raise ValueError('Nur eine OAuth-Anmeldung ist für die KI zugelassen.')
    headers = {'User-Agent':'Packsmith/1.7.0','Accept':'application/json'}
    data = None
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers['Content-Type'] = 'application/x-www-form-urlencoded'
    if body is not None:
        data = json.dumps(body,ensure_ascii=False).encode()
        headers.update({'Content-Type':'application/json','Accept':'text/event-stream'})
    if token is not None:
        headers['Authorization'] = 'Bearer ' + token
    try:
        return urllib.request.build_opener(NoRedirect()).open(urllib.request.Request(url,data=data,headers=headers),timeout=timeout)
    except urllib.error.HTTPError as e:
        try:
            obj=json.loads(e.read(65536))
            err=obj.get('error',{})
            code=err.get('code','unknown_error') if isinstance(err,dict) else err
        except Exception:
            code='unknown_error'
        raise PlanError(e.code,code,e.headers.get('x-request-id','')) from None
    except urllib.error.URLError:
        raise RuntimeError('ChatGPT nicht erreichbar. Internetverbindung prüfen.') from None

def _json(url, **kwargs):
    with _open(url,**kwargs) as r:
        raw=r.read(MAX+1)
    if len(raw)>MAX: raise ValueError('ChatGPT-Antwort zu groß.')
    return json.loads(raw)

def _b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode('ascii')

def _un64(value):
    if not isinstance(value,str) or not re.fullmatch(r'[A-Za-z0-9_-]+',value):
        raise ValueError('Ungültige Tokenkodierung.')
    return base64.urlsafe_b64decode(value+'='*((-len(value))%4))

def verify_identity(id_token,client_id,nonce,keys,now=None):
    """Verify RS256 (PKCS#1 v1.5 / SHA-256), exact issuer, audience and nonce."""
    try:
        h,p,s=id_token.split('.')
        header,claims=json.loads(_un64(h)),json.loads(_un64(p))
        if header.get('alg')!='RS256' or not header.get('kid') or header.get('crit'):
            raise ValueError
        matches=[k for k in keys['keys'] if k.get('kid')==header['kid'] and k.get('kty')=='RSA' and k.get('alg','RS256')=='RS256' and k.get('use','sig')=='sig']
        if len(matches)!=1: raise ValueError
        k=matches[0]
        n,e=int.from_bytes(_un64(k['n']),'big'),int.from_bytes(_un64(k['e']),'big')
        size=(n.bit_length()+7)//8
        sig=_un64(s)
        if not 256<=size<=1024 or len(sig)!=size or e<3 or e>2**32 or e%2==0 or int.from_bytes(sig,'big')>=n: raise ValueError
        digest=bytes.fromhex('3031300d060960864801650304020105000420')+hashlib.sha256((h+'.'+p).encode('ascii')).digest()
        expected=b'\x00\x01'+b'\xff'*(size-len(digest)-3)+b'\x00'+digest
        actual=pow(int.from_bytes(sig,'big'),e,n).to_bytes(size,'big')
        if not hmac.compare_digest(actual,expected): raise ValueError
        now=time.time() if now is None else now
        aud=claims.get('aud')
        if claims.get('iss')!=AUTH or not (aud==client_id or isinstance(aud,list) and client_id in aud): raise ValueError
        if isinstance(aud,list) and len(aud)>1 and claims.get('azp')!=client_id: raise ValueError
        if claims.get('azp',client_id)!=client_id: raise ValueError
        if claims.get('nonce')!=nonce or not isinstance(claims.get('sub'),str) or not claims['sub']: raise ValueError
        if type(claims.get('exp')) is not int or claims['exp']<now-5 or type(claims.get('iat')) is not int or claims['iat']>now+5: raise ValueError
        if 'nbf' in claims and (type(claims['nbf']) is not int or claims['nbf']>now+5): raise ValueError
        return claims
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError):
        raise ValueError('ChatGPT-Identität konnte nicht sicher validiert werden.') from None

def _dpapi(raw, encrypt):
    """Windows user-bound Data Protection API, no plaintext credential fallback."""
    from ctypes import wintypes as W
    class Blob(ctypes.Structure):
        _fields_=[('cbData',W.DWORD),('pbData',ctypes.POINTER(ctypes.c_ubyte))]
    buf=(ctypes.c_ubyte*len(raw)).from_buffer_copy(raw)
    inp=Blob(len(raw),ctypes.cast(buf,ctypes.POINTER(ctypes.c_ubyte))); out=Blob()
    crypt=ctypes.WinDLL('Crypt32',use_last_error=True)
    free=ctypes.WinDLL('Kernel32').LocalFree
    free.argtypes=[ctypes.c_void_p];free.restype=ctypes.c_void_p
    func=crypt.CryptProtectData if encrypt else crypt.CryptUnprotectData
    func.argtypes=[ctypes.POINTER(Blob),ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,W.DWORD,ctypes.POINTER(Blob)]
    func.restype=W.BOOL
    try:
        if not func(ctypes.byref(inp),None,None,None,None,1,ctypes.byref(out)):
            raise OSError('Windows konnte den ChatGPT-Anmeldespeicher nicht schützen/öffnen.')
        return ctypes.string_at(out.pbData,out.cbData)
    finally:
        ctypes.memset(buf,0,len(raw))
        if out.pbData:
            ctypes.memset(out.pbData,0,out.cbData);free(out.pbData)

def _read_store(path):
    if not path.exists():return {'host':'urn:uuid:'+str(uuid.uuid4()),'active':'','profiles':{}}
    if path.is_symlink():raise ValueError('Anmeldespeicher darf kein symbolischer Link sein.')
    if os.name!='nt' and (path.stat().st_mode & 0o077 or path.stat().st_uid!=os.getuid()):
        raise ValueError('Anmeldespeicher hat unsichere Dateirechte.')
    data=path.read_bytes()
    if os.name=='nt':data=_dpapi(data,False)
    result=json.loads(data)
    if not isinstance(result.get('profiles'),dict) or not isinstance(result.get('host'),str):raise ValueError('Ungültiger Anmeldespeicher.')
    return result

def _write_store(path,data):
    raw=json.dumps(data,ensure_ascii=False).encode()
    if os.name=='nt':raw=_dpapi(raw,True)
    atomic_write(path,raw)
    if os.name!='nt':os.chmod(path,0o600)

def _oauth_callback(params, browser=webbrowser.open, timeout=180):
    received={}
    state=params['state']
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup();self.connection.settimeout(3)
        def log_message(self,*args):pass
        def do_GET(self):
            u=urllib.parse.urlsplit(self.path)
            q=urllib.parse.parse_qs(u.query,keep_blank_values=True)
            valid=u.path==CALLBACK and len(q.get('state',[]))==1 and hmac.compare_digest(q['state'][0],state)
            if valid and not received:
                received.update({k:v[0] for k,v in q.items() if len(v)==1})
            self.send_response(200 if valid else 400)
            self.send_header('Content-Type','text/plain; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.send_header('Referrer-Policy','no-referrer')
            self.end_headers()
            self.wfile.write(('Anmeldung empfangen. Bitte zu Packsmith zurückkehren.' if valid else 'Ungültige Anmeldung.').encode())
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        server.timeout=.5
        params={**params,'redirect_uri':f'http://127.0.0.1:{server.server_port}'+CALLBACK}
        if not browser(AUTHORIZE+'?'+urllib.parse.urlencode(params)):
            raise RuntimeError('Browser konnte nicht geöffnet werden.')
        deadline=time.monotonic()+timeout
        while not received and time.monotonic()<deadline:server.handle_request()
        if not received:raise RuntimeError('Anmeldung abgelaufen. Bitte erneut versuchen.')
        if received.get('error'):raise RuntimeError('ChatGPT-Anmeldung abgebrochen oder nicht genehmigt.')
        if not received.get('code'):raise RuntimeError('ChatGPT-Anmeldung unvollständig.')
        return received,params['redirect_uri']

def _token_fields(response,old=None):
    old=old or {}
    access=response.get('access_token')
    refresh=response.get('refresh_token') or old.get('refresh_token')
    if not isinstance(access,str) or not access or access.startswith('sk-') or not isinstance(refresh,str) or not refresh or response.get('token_type','Bearer').lower()!='bearer':
        raise ValueError('Ungültige OAuth-Anmeldeantwort.')
    seconds=response.get('expires_in')
    if type(seconds) not in (int,float) or not 0<seconds<=86400*30:raise ValueError('Ungültige OAuth-Gültigkeitsdauer.')
    scopes=response.get('scope')
    scopes=scopes.split() if isinstance(scopes,str) else old.get('scopes',[])
    return {'access_token':access,'refresh_token':refresh,'expires_at':time.time()+seconds,'scopes':scopes}

class Cancelled(RuntimeError):
    pass

class CancelToken(threading.Event):
    """Stop subsequent requests and best-effort interrupt a live HTTP read."""
    def __init__(self):
        super().__init__();self.lock=threading.Lock();self.sock=None
    def watch(self,response):
        with self.lock:
            self.sock=getattr(getattr(getattr(response,'fp',None),'raw',None),'_sock',None)
            if self.is_set():self._interrupt()
    def unwatch(self):
        with self.lock:self.sock=None
    def _interrupt(self):
        if self.sock is not None:
            try:self.sock.shutdown(socket.SHUT_RDWR)
            except (OSError,AttributeError):pass
    def set(self):
        super().set()
        with self.lock:self._interrupt()

def check_cancel(cancel):
    if cancel is not None and cancel.is_set():raise Cancelled('Auftrag gestoppt.')

def parse_stream(response, cancel=None, on_text=None, on_activity=None):
    """Recover completed output items and text from SSE, never run partial calls."""
    total=0; parts=[]; done={}; texts={}; deltas={}; counts={}; last_emit=0.0
    def index(event,key):
        x=event.get(key)
        return x if type(x) is int and 0<=x<10000 else None
    def merge(result):
        # The final snapshot may omit output items on some streaming routes.
        output=result.get('output',[])
        if not isinstance(output,list) or any(not isinstance(o,dict) for o in output):
            raise ValueError('Ungültige Modellantwort.')
        merged=dict(done)
        for k,item in enumerate(output):
            ident=item.get('id')
            match=next((n for n,v in merged.items() if ident and v.get('id')==ident),None)
            if match is None:
                if not done:match=k
                elif k not in merged:match=k
                elif not ident and item.get('type')==merged[k].get('type'):match=k
                else:match=max(merged,default=-1)+1
            old=merged.get(match,{})
            candidate={**old,**item}
            if old.get('content') and not item.get('content'):candidate['content']=old['content']
            if old.get('arguments') and not item.get('arguments'):candidate['arguments']=old['arguments']
            merged[match]=candidate
        for k,c in sorted(set(texts)|set(deltas)):
            key=(k,c);value=texts.get(key,''.join(deltas.get(key,[])))
            if not value.strip():continue
            item=merged.get(k)
            if item is None:
                item={'type':'message','role':'assistant','status':'completed','content':[]}
                merged[k]=item
            if item.get('type')!='message':continue
            content=item.get('content') or []
            if not isinstance(content,list):continue
            content=list(content)
            while len(content)<=c:content.append({'type':'output_text','text':''})
            if isinstance(content[c],dict) and content[c].get('type')=='output_text' and not content[c].get('text'):
                content[c]={**content[c],'text':value}
            item['content']=content
        final=[merged[k] for k in sorted(merged)]
        return {**result,'output':final}
    def handle():
        nonlocal last_emit
        event=json.loads(b'\n'.join(parts))
        typ=event.get('type')
        check_cancel(cancel)
        if on_activity and typ in ('response.web_search_call.searching','response.web_search_call.in_progress'):on_activity('Webquellen werden recherchiert')
        elif on_activity and typ=='response.output_item.added' and isinstance(event.get('item'),dict):
            kind=event['item'].get('type')
            if kind=='reasoning':on_activity('ChatGPT analysiert die Aufgabe')
            elif kind=='message':on_activity('Antwort wird formuliert')
        # Whitelisted, content-free counters only; no prompts, paths or credentials.
        label=typ if typ in ('response.created','response.in_progress','response.output_item.added','response.output_item.done','response.output_text.delta','response.output_text.done','response.completed','response.failed','response.incomplete','error') else 'other'
        counts[label]=counts.get(label,0)+1
        if typ in ('response.failed','response.incomplete','error'):
            error=(event.get('response') or {}).get('error') or event.get('error') or event
            code=error.get('code','unknown_error') if isinstance(error,dict) else 'unknown_error'
            raise PlanError(429 if code=='subscription_sharing_usage_limit_exceeded' else 400,code)
        k=index(event,'output_index');c=index(event,'content_index')
        if typ=='response.output_item.done' and k is not None and isinstance(event.get('item'),dict):
            done[k]=event['item']
        elif typ in ('response.output_text.delta','response.output_text.done') and k is not None and c is not None and c<100:
            value=event.get('delta' if typ.endswith('.delta') else 'text')
            if isinstance(value,str):
                if typ.endswith('.delta'):deltas.setdefault((k,c),[]).append(value)
                else:texts[(k,c)]=value
                if on_text and (typ.endswith('.done') or time.monotonic()-last_emit>=.12):
                    last_emit=time.monotonic()
                    on_text('\n'.join(texts.get(key,''.join(deltas.get(key,[]))) for key in sorted(set(texts)|set(deltas))))
        if typ=='response.completed':
            result=event.get('response')
            if not isinstance(result,dict) or result.get('status')!='completed':
                raise ValueError('Unvollständige Modellantwort.')
            result=merge(result)
            if not result['output']:
                save_response_diagnostic(counts,[])
            return result
    while True:
        check_cancel(cancel)
        line=response.readline(MAX+1)
        check_cancel(cancel)
        if not line:break
        total+=len(line)
        if total>MAX:raise ValueError('Modellantwort überschreitet Größenlimit.')
        line=line.rstrip(b'\r\n')
        if line.startswith(b'data:'):
            part=line[5:].lstrip()
            if part==b'[DONE]':break
            parts.append(part)
        elif not line and parts:
            result=handle();parts.clear()
            if result is not None:return result
    if parts:
        result=handle()
        if result is not None:return result
    raise RuntimeError('ChatGPT-Antwort vor Abschluss unterbrochen; keine automatische Wiederholung.')

def save_response_diagnostic(counts,output):
    """Overwrite a small local diagnostic. Never persist raw response data."""
    allowed={'message','reasoning','function_call','web_search_call','custom_tool_call','compaction'}
    try:
        p=APP_DIR/'response-diagnostic.json'
        atomic_write(p,json.dumps({'event_counts':counts,'output_types':[o.get('type') if o.get('type') in allowed else 'other' for o in output[:100]],'output_count':len(output)},indent=2).encode())
    except OSError:pass

class Session:
    def __init__(self,path=None):
        self.path=Path(path) if path is not None else APP_DIR/'chatgpt-session.bin'
        self.error=''
        try:self.data=_read_store(self.path)
        except Exception:
            self.data={'host':'','active':'','profiles':{}}
            self.error='ChatGPT-Anmeldespeicher nicht lesbar. Bitte die Datei chatgpt-session.bin im Datenordner sichern und entfernen, dann neu starten.'
    @property
    def active(self):return self.data['profiles'].get(self.data['active'],{})
    @property
    def enabled(self):return bool(self.active.get('access_token') and DIRECT in self.active.get('scopes',[]))
    @property
    def ready(self):return self.enabled and bool(self.active.get('credits_confirmed')) and not self.active.get('limit_reached',False)
    def label(self):
        if self.error:return self.error
        if not self.active:return 'Nicht angemeldet'
        name=self.active.get('email') or 'ChatGPT-Konto'
        if not self.enabled:return name+' · Plannutzung nicht aktiv'
        if self.active.get('limit_reached'):return name+' · Nutzungslimit erreicht'
        return name+' · ChatGPT-Plan' if self.ready else name+' · Credit-Sperre bestätigen'
    def save(self):
        if self.error:raise RuntimeError(self.error)
        _write_store(self.path,self.data)
    def choices(self):
        return [(c,(p.get('email') or 'ChatGPT-Konto')+' · '+c[-8:]) for c,p in self.data['profiles'].items()]
    def select(self,client):
        if client not in self.data['profiles']:raise ValueError('Konto nicht gefunden.')
        self.data['active']=client;self.save()
    def redact(self,text,*extra):
        keys=list(extra)
        for p in self.data['profiles'].values():keys.extend(p.get(k,'') for k in ('id_token','access_token','refresh_token'))
        return re.sub(r'\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}', '[Anmeldetoken entfernt]',scrub(str(text),*keys))
    def sign_in(self,client=None):
        if self.error:raise RuntimeError(self.error)
        # Persist stable host before requesting initial registration.
        self.save()
        old=self.data['profiles'].get(client,{}) if client else {}
        if client and not old:raise ValueError('Konto nicht gefunden.')
        verifier=secrets.token_urlsafe(64);state=secrets.token_urlsafe(32);nonce=secrets.token_urlsafe(32)
        params={'client_id':client or 'dynamic_agent_client','ext_agent_host_id':self.data['host'],'response_type':'code','scope':SCOPE,'resource':RESOURCE,'state':state,'nonce':nonce,'code_challenge_method':'S256','code_challenge':_b64(hashlib.sha256(verifier.encode()).digest())}
        if client:
            if old.get('id_token'):params['id_token_hint']=old['id_token']
            if old.get('email'):params['login_hint']=old['email']
            if DIRECT not in old.get('scopes',[]):params['prompt']='consent'
        else:params['agent_name_hint']='Packsmith'
        callback,uri=_oauth_callback(params)
        issued=callback.get('client_id') or client
        if not issued or not re.fullmatch(r'oaiapp_[A-Za-z0-9_-]+',issued) or (client and issued!=client):raise ValueError('ChatGPT-Clientregistrierung unvollständig.')
        result=_json(TOKEN,form={'grant_type':'authorization_code','client_id':issued,'code':callback['code'],'code_verifier':verifier,'redirect_uri':uri,'resource':RESOURCE})
        identity=verify_identity(result.get('id_token',''),issued,nonce,_json(JWKS))
        existing=self.data['profiles'].get(issued,{})
        if existing and identity['sub']!=existing.get('subject'):raise ValueError('Angemeldetes Konto stimmt nicht mit dem registrierten Konto überein.')
        profile={'client_id':issued,'subject':identity['sub'],'email':identity.get('email',''),'id_token':result['id_token'],'credits_confirmed':False,**_token_fields(result)}
        self.data['profiles'][issued]=profile;self.data['active']=issued;self.save()
        return self.enabled
    def confirm_credits_disabled(self):
        if not self.enabled:raise ValueError('Zuerst die ChatGPT-Plannutzung genehmigen.')
        self.active['credits_confirmed']=True;self.active.pop('limit_reached',None);self.save()
    def access(self):
        if not self.enabled:raise ValueError('Zuerst mit ChatGPT anmelden und Plannutzung erlauben.')
        p=self.active
        if p.get('expires_at',0)<=time.time()+60:
            try:result=_json(TOKEN,form={'grant_type':'refresh_token','client_id':p['client_id'],'refresh_token':p['refresh_token'],'resource':RESOURCE})
            except PlanError as e:
                if e.code in ('invalid_grant','invalid_refresh_token','token_expired','refresh_token_expired','refresh_token_invalidated','refresh_token_reused'):
                    self.clear_tokens(p);self.save()
                raise
            p.update(_token_fields(result,p));self.save()
            if not self.enabled:raise ValueError('ChatGPT-Plannutzung nicht mehr genehmigt.')
        token=p['access_token']
        if token.startswith('sk-'):raise ValueError('API-Schlüssel werden nicht unterstützt.')
        return token
    @staticmethod
    def clear_tokens(p):
        for k in ('access_token','refresh_token','id_token','expires_at','scopes','credits_confirmed','limit_reached'):p.pop(k,None)
    def sign_out(self):
        p=self.active;revoked=True
        if p.get('refresh_token'):
            try:
                endpoint=_json(DISCOVERY).get('revocation_endpoint','')
                if not endpoint.startswith(AUTH+'/'):raise ValueError('Ungültiger Abmelde-Endpunkt.')
                with _open(endpoint,form={'token':p['refresh_token'],'token_type_hint':'refresh_token','client_id':p['client_id']}) as r:
                    revoked=r.status==200
            except Exception:revoked=False
        self.clear_tokens(p);self.save()
        return revoked
    def models(self):
        data=_json(RESOURCE+'/models',token=self.access())
        models=[(m['slug'],m.get('display_name') or m['slug']) for m in data.get('models',[]) if m.get('visibility')=='list' and isinstance(m.get('slug'),str)]
        if not models:raise RuntimeError('Keine verfügbaren ChatGPT-Modelle gefunden.')
        return models
    def response(self,model,items,instructions,tools,*,cancel=None,on_text=None,on_activity=None):
        check_cancel(cancel)
        if not self.ready:raise ValueError('ChatGPT anmelden und Credit-Sperre in den Einstellungen bestätigen.')
        token=self.access()
        check_cancel(cancel)
        payload={'model':model,'input':items,'instructions':instructions,'tools':tools,'store':False,'stream':True}
        # Only the official OAuth endpoint; no retries, API key or alternate billing.
        try:
            with _open(RESOURCE+'/responses',body=payload,token=token,timeout=120) as response:
                if isinstance(cancel,CancelToken):cancel.watch(response)
                try:return parse_stream(response,cancel,on_text,on_activity)
                finally:
                    if isinstance(cancel,CancelToken):cancel.unwatch()
        except PlanError as e:
            if e.status==429 or e.code=='subscription_sharing_usage_limit_exceeded':
                self.active['limit_reached']=True;self.active['credits_confirmed']=False;self.save()
            raise
