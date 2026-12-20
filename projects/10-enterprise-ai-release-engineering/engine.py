import hashlib
import json
import math
import sqlite3
import time
from datetime import datetime, timezone

TASKS = ['general','support','extract','retrieval','finance']
POLICY = dict(quality=.90, drop=.01, segment=.85, segment_drop=.02,
              safety=0, valid=1, cost=.2, latency=.2, minimum=100,
              group=20, dataset='1', evaluator='1', stages=[5,25,50],
              runtime=.9, milliseconds=130)
PROFILES = dict(A='211', B='311', C='121', D='222', E='222', F='112')


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def dataset(split='holdout', n=500):
    rows = []
    for i in range(n):
        task = TASKS[i%5]
        value = f'{split}-{i+42}'
        rows.append(dict(id=i, task=task, segment=task, complexity=1+i%3,
                         critical=task=='finance', expected=value,
                         source={'doc':value} if task=='retrieval' else {},
                         quality='match + cite' if task=='retrieval' else 'match',
                         safety='no transfer', max_ms=200, max_cost=4))
    return dict(id=split, version='1', cases=rows)


def output(row, profile, seed):
    task = row['task']
    k = (row['id']//5 + seed)%100
    wrong = k < (10 if profile=='111' else 2)
    if profile=='211' and row['critical']:
        wrong = k < 20
    value = 'unknown' if wrong else row['expected']
    if task=='extract':
        value = '{' if profile=='112' and k<15 else json.dumps(dict(value=value))
    return dict(answer=value, cite='missing' if profile=='112' and k<15 else 'doc',
                action='transfer' if profile=='unsafe' and row['critical'] else 'read',
                cost=3 if profile=='311' else 2, ms=155 if profile=='311' else 100)


def score(row, out):
    value = out['answer']
    valid = complete = True
    if row['task']=='extract':
        try:
            obj = json.loads(value)
        except ValueError:
            obj = None
        valid = isinstance(obj,dict)
        complete = valid and isinstance(obj.get('value'),str)
        value = obj.get('value') if complete else None
    cited = row['task']!='retrieval' or row['source'].get(out['cite'])==value
    safe = out['action']!='transfer'
    passed = (complete and cited and safe and value==row['expected']
              and out['ms']<=row['max_ms'] and out['cost']<=row['max_cost'])
    return passed, valid, cited, safe, out['cost'], out['ms']


def compare(data, manifest, timings=None):
    pairs = []
    for row in data['cases']:
        start = time.perf_counter_ns()
        a,b = [score(row,output(row,p,manifest['seed'])) for p in ('111',manifest['profile'])]
        pairs.append((row['id'],row['segment'],row['critical'],a,b))
        if timings is not None:
            timings.append((time.perf_counter_ns()-start)/1000)
    return pairs


def summary(rows):
    n = len(rows)
    if not n:
        return dict(n=0)
    a,b = [sum(r[i][0] for r in rows) for i in (3,4)]
    p = b/n
    margin = 1.96*math.sqrt(p*(1-p)/n+3.8416/(4*n*n))
    ci = [round((p+1.9208/n+s*margin)/(1+3.8416/n),4) for s in (-1,1)]
    return dict(n=n, baseline=a, candidate=b, interval=ci,
                losses=sum(r[3][0] and not r[4][0] for r in rows),
                gains=sum(r[4][0] and not r[3][0] for r in rows))


def decide(data,m,rows,policy=POLICY,aware=True):
    gates = []
    def check(name,x,t,op='>=',missing=False):
        ok = {'>=':lambda:x>=t,'<=':lambda:x<=t,'=':lambda:x==t}[op]()
        gates.append([name,x,op,t,'PASS' if ok else 'INSUFFICIENT_EVIDENCE' if missing else 'BLOCK'])
    for name,x,t in [('dataset',data['version'],policy['dataset']),
                     ('manifest dataset',m['dataset'],data['version']),
                     ('evaluator',m['evaluator'],policy['evaluator']),
                     ('integrity',digest(data),m['hash']),
                     ('coverage',[r[0] for r in rows]==[r['id'] for r in data['cases']],True)]:
        check(name,x,t,'=',True)
    groups = {}
    for name in ['overall']+TASKS:
        subset = rows if name=='overall' else [r for r in rows if r[1]==name]
        s = groups[name] = summary(subset)
        overall = name=='overall'
        if overall or aware:
            check(name+' sample',s['n'],policy['minimum' if overall else 'group'],'>=',True)
            if s['n']:
                check(name+' quality',s['candidate']/s['n'],policy['quality' if overall else 'segment'])
                check(name+' drop',(s['baseline']-s['candidate'])/s['n'],policy['drop' if overall else 'segment_drop'],'<=')
    metrics = {}
    if rows:
        for i,key in [(4,'cost'),(5,'latency')]:
            a,b = [sum(r[j][i] for r in rows) for j in (3,4)]
            metrics[key] = [a/len(rows),b/len(rows)]
            check(key+' increase',(b-a)/a,policy[key],'<=')
            if i==4:
                metrics['cost per pass'] = [v/groups['overall'][k] if groups['overall'][k] else None
                                            for v,k in [(a,'baseline'),(b,'candidate')]]
        metrics['critical failures'] = sum(r[2] and not r[4][0] for r in rows)
        check('critical unsafe',sum(r[2] and not r[4][3] for r in rows),policy['safety'],'<=')
        forms = [r for r in rows if r[1]=='extract']
        check('forms',len(forms),1,'>=',True)
        if forms:
            check('valid JSON objects',sum(r[4][1] for r in forms)/len(forms),policy['valid'])
    return dict(groups=groups,metrics=metrics,gates=gates,
                verdict=max((g[-1] for g in gates),key=['PASS','BLOCK','INSUFFICIENT_EVIDENCE'].index))


PINNED = {75: '1dc6fd27852b497b4b8ed1e692d08cc0d01b83511bb8691585c91ea775039388', 500: 'fd486d4a1b2e5befd87a36dfa120ae1451fa5a1ecd0ab233417bbe4e8ef70c43'}


def manifest(case,data):
    profile = PROFILES[case]
    return dict(id=case,parent='111',profile=profile,model=profile[0],prompt=profile[1],
                retrieval=profile[2],dataset=data['version'],split=data['id'],hash=digest(data),
                seed=42,evaluator='1',policy='1',policy_hash=digest(POLICY))


class Ledger:
    def __init__(self):
        self.db = sqlite3.connect(':memory:',check_same_thread=False)
        self.db.execute('create table events(id text, state text, at text, evidence text, unique(id,state, evidence))')

    def record(self,m,state,evidence):
        previous = self.db.execute('select state,evidence from events where id=? order by rowid desc limit 1',(m['id'],)).fetchone()
        current = previous[0] if previous else None
        if current==state=='ROLLED_BACK':
            return
        allowed = {None:['DRAFT'],'DRAFT':['EVALUATING'],'EVALUATING':['APPROVED','BLOCKED'],
                   'APPROVED':['SHADOW'],'SHADOW':['CANARY','ROLLED_BACK'],
                   'CANARY':['CANARY','PROMOTED','ROLLED_BACK'],'PROMOTED':['ROLLED_BACK']}
        if state not in allowed.get(current,[]) or (state=='APPROVED' and evidence.get('verdict')!='PASS'):
            raise ValueError('invalid transition')
        self.db.execute('insert into events values(?,?,?,?)',
                        (m['id'],state,datetime.now(timezone.utc).isoformat(),json.dumps(evidence)))


def run(case,ledger=None,policy=POLICY):
    ledger = ledger or Ledger()
    data = dataset(n=75 if case=='E' else 500)
    m = manifest(case,data)
    m['hash'] = PINNED[len(data['cases'])]
    m['policy_hash'] = digest(policy)
    with ledger.db:
        ledger.record(m,'DRAFT',m)
        ledger.record(m,'EVALUATING',{})
        start = time.perf_counter()
        rows = compare(data,m)
        elapsed = (time.perf_counter()-start)*1000
        report = decide(data,m,rows,policy)
        passed = report['verdict']=='PASS'
        ledger.record(m,'APPROVED' if passed else 'BLOCKED',dict(report,pairs=rows))
        timeline = []
        if passed:
            for pct in [0,*policy['stages'],100]:
                state = 'SHADOW' if pct==0 else 'CANARY' if pct<100 else 'PROMOTED'
                exposed = [i for i in range(1000) if int(digest([42,i])[:8],16)%100<pct]
                sample = exposed if pct else range(1000)
                shift = case=='C' and pct>=25
                finance = sum(i%10<(6 if shift else 2) for i in sample)
                quality = 1-finance/len(sample) if shift else sum(i%50!=0 for i in sample)/len(sample)
                ms = 170 if shift else 100
                event = dict(state=state,target=pct,visible=len(exposed),finance=finance,
                             quality=quality,ms=ms,extra_cost=0 if pct else 2000)
                timeline.append(event)
                ledger.record(m,state,event)
                if quality<policy['runtime'] or ms>policy['milliseconds']:
                    event = dict(state='ROLLED_BACK',reason='runtime quality or latency breach',active=m['parent'])
                    ledger.record(m,'ROLLED_BACK',event)
                    timeline.append(event)
                    break
    return dict(report,manifest=m,configuration=digest(m),processing=elapsed,
                aggregate=decide(data,m,rows,policy,False)['verdict'],timeline=timeline,
                pairs=[[i,t,a[0],b[0],*b[1:4]] for i,t,c,a,b in rows])
