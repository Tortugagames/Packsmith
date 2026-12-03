"""Per-instance local chat sessions; no credentials or tool payloads stored."""
import hashlib, json, uuid
from datetime import datetime
from pathlib import Path
from .core import APP_DIR, atomic_write

class Chats:
    def __init__(self, root, data_dir=None):
        self.path=Path(data_dir or APP_DIR)/'chats'/(hashlib.sha256(str(Path(root).resolve()).encode()).hexdigest()[:24]+'.json')
        if self.path.exists():
            self.data=json.loads(self.path.read_text(encoding='utf-8'))
            if not isinstance(self.data,dict) or not isinstance(self.data.get('sessions'),list): raise ValueError('Chatverlauf ungültig. Original wurde nicht überschrieben.')
        else: self.data={'active':None,'sessions':[]}
        if not self.data['sessions']: self.new()
        if not any(x['id']==self.data.get('active') for x in self.data['sessions']): self.data['active']=self.data['sessions'][-1]['id']
    def save(self): atomic_write(self.path,json.dumps(self.data,ensure_ascii=False,indent=2).encode('utf-8'))
    def new(self):
        s={'id':uuid.uuid4().hex,'created':datetime.now().isoformat(timespec='seconds'),'messages':[]}
        self.data['sessions'].append(s); self.data['active']=s['id']; self.save(); return s
    def active(self): return next(x for x in self.data['sessions'] if x['id']==self.data['active'])
    def select(self,id):
        if not any(x['id']==id for x in self.data['sessions']): raise ValueError('Chat nicht gefunden.')
        self.data['active']=id; self.save()
    def delete(self,id):
        if not any(x['id']==id for x in self.data['sessions']):raise ValueError('Chat nicht gefunden.')
        previous=self.data
        sessions=[x for x in previous['sessions'] if x['id']!=id]
        active=previous['active']
        if not sessions:
            sessions=[{'id':uuid.uuid4().hex,'created':datetime.now().isoformat(timespec='seconds'),'messages':[]}]
        if active==id:active=sessions[-1]['id']
        self.data={**previous,'sessions':sessions,'active':active}
        try:self.save()
        except Exception:self.data=previous;raise
    def append(self,role,content,media=None):
        m={'role':role,'content':str(content)}
        if role=='assistant' and media:m['media']=[{k:v for k,v in x.items() if k in ('name','description','icon_url','url','gallery','provider','version')} for x in media[:8]]
        self.active()['messages'].append(m); self.save()
    def seed_concept(self,messages,plan_summary=''):
        """Transfer a completed concept without overwriting any existing chat."""
        import copy
        previous=copy.deepcopy(self.data)
        rows=[{'role':m['role'],'content':str(m['content'])} for m in messages if m.get('role') in ('user','assistant')]
        if not rows:return
        if plan_summary:
            if rows[-1]['role']=='assistant':rows[-1]['content']+='\n\n## Bestätigter Installationsplan\n'+str(plan_summary)
            else:rows.append({'role':'assistant','content':'## Bestätigter Installationsplan\n'+str(plan_summary)})
        try:
            if any(s['messages'] for s in self.data['sessions']):
                session={'id':uuid.uuid4().hex,'created':datetime.now().isoformat(timespec='seconds'),'messages':[]}
                self.data['sessions'].insert(0,session);self.data['active']=session['id']
            else:session=self.active()
            session['title']='Modpack-Konzept';session['messages']=rows;self.save()
        except Exception:self.data=previous;raise
    def messages(self): return list(self.active()['messages'])
    def context(self):
        # Only completed user/assistant pairs; an interrupted prompt is visible but not re-sent.
        pairs=[]; pending=None
        for m in self.messages():
            if m['role']=='user': pending=m
            elif m['role']=='assistant' and pending:
                if m.get('content')!='(Keine Textantwort.)':pairs.extend((pending,m))
                pending=None
        return pairs[-12:]
    def rename(self,id,title):
        title=str(title).strip()[:100]
        if not title:raise ValueError('Name darf nicht leer sein.')
        session=next((x for x in self.data['sessions'] if x['id']==id),None)
        if session is None:raise ValueError('Chat nicht gefunden.')
        old=session.get('title');session['title']=title
        try:self.save()
        except Exception:
            if old is None:session.pop('title',None)
            else:session['title']=old
            raise
    def choices(self):
        return [(s['id'],s['created'].replace('T',' ')+' · '+(s.get('title') or next((m['content'].replace('\n',' ')[:65] for m in s['messages'] if m['role']=='user'),'Neuer Chat'))) for s in reversed(self.data['sessions'])]
