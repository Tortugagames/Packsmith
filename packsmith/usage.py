"""Local estimated USD accounting; never claims to enforce provider billing."""
import json, math
from datetime import datetime
from .core import APP_DIR, atomic_write

def number(value):
    n=float(value or 0)
    if not math.isfinite(n) or n<0:raise ValueError('Nur endliche, nicht negative Beträge eingeben.')
    return n

class Usage:
    def __init__(self, base, model, limit=0, input_rate=None, output_rate=None, path=None, rate_table=None):
        self.base=base; self.model=model; self.limit=number(limit); self.path=path or APP_DIR/'usage.json'
        self.rates=None if input_rate in (None,'') or output_rate in (None,'') else (number(input_rate),number(output_rate))
        self.rate_table=dict(rate_table or {}); self.name=base+'|'+model
        if self.rates is not None:self.rate_table[self.name]={'input':self.rates[0],'output':self.rates[1]}
        self.data=json.loads(self.path.read_text(encoding='utf-8')) if self.path.exists() else {}
        if not isinstance(self.data,dict):raise ValueError('Verbrauchsdatei ungültig. Originaldaten bleiben erhalten.')
        self.refresh()
    def refresh(self):
        self.month=datetime.now().strftime('%Y-%m')
        self.month_data=self.data.setdefault(self.month,{'models':{}})
        models=self.month_data['models']; self.row={'input':0,'output':0,'usd':0.0,'unknown':0,'requests':0}
        for name,r in models.items():
            for k in ('input','output','requests'):self.row[k]+=r[k]
            self.row['unknown']+=r['missing']
            self.row['usd']+=r['priced_usd']
            pending=r['unpriced_calls']; price=self.rate_table.get(name)
            if pending and price is not None:self.row['usd']+=(r['unpriced_input']*number(price['input'])+r['unpriced_output']*number(price['output']))/1_000_000
            else:self.row['unknown']+=pending
    def before(self, messages=None):
        self.refresh()
        if self.limit and (self.rates is None or self.row['unknown']):raise ValueError('Kostenlimit aktiv: Preise fehlen oder bisherige Kosten sind unbekannt. Abrechnung beim Anbieter prüfen.')
        if self.limit and self.row['usd']>=self.limit:raise ValueError('Lokales Monatsbudget erreicht. Weitere KI-Anfragen gestoppt.')
        if self.limit and messages is not None:
            # Conservative heuristic for input bytes plus output allowance; not exact tokenization.
            predicted=(len(json.dumps(messages,ensure_ascii=False).encode())*self.rates[0]+4096*self.rates[1])/1_000_000
            if self.row['usd']+predicted>self.limit:raise ValueError('Voraussichtliche Kosten dieses API-Aufrufs überschreiten das lokale Restbudget. Kontext kürzen oder Budget anpassen.')
    def record(self,response):
        self.refresh(); r=self.month_data['models'].setdefault(self.name,{'input':0,'output':0,'requests':0,'missing':0,'priced_usd':0.0,'unpriced_input':0,'unpriced_output':0,'unpriced_calls':0}); r['requests']+=1
        u=response.get('usage') or {}; i=u.get('prompt_tokens');o=u.get('completion_tokens')
        if type(i) is int and type(o) is int and i>=0 and o>=0:
            r['input']+=i;r['output']+=o
            if self.rates is not None:r['priced_usd']+=(i*self.rates[0]+o*self.rates[1])/1_000_000
            else:r['unpriced_input']+=i;r['unpriced_output']+=o;r['unpriced_calls']+=1
        else:r['missing']+=1
        atomic_write(self.path,json.dumps(self.data,indent=2).encode()); self.refresh()
    def summary(self):
        self.refresh(); r=self.row; return f"{self.month}: {r['requests']} API-Aufrufe · {r['input']+r['output']:,} Tokens · geschätzt ${r['usd']:.4f}"+(f" · {r['unknown']} ohne Kostenschätzung" if r['unknown'] else '')
