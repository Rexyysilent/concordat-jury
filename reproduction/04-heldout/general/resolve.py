"""Recover per-extract source grader flags using released per-pool correct counts."""
import gzip, json, sys
from collections import Counter
from pathlib import Path
from source_grading import norm
P=Path(__file__).parent
ARMS=('base','zoo','a25','a50','a75')

def resolve(g,items):
    known={}
    records=[]
    for arm,stage,r in items:
        counts=Counter(r['ans'])
        for x in counts:
            if x in ('',None): known[x]=0
            elif norm(x)==norm(g): known[x]=1
        records.append((counts,r['c']))
    while True:
        n=len(known)
        for counts,success in records:
            residual=success-sum(v*known.get(x,0) for x,v in counts.items())
            unks={x:v for x,v in counts.items() if x not in known}
            total=sum(unks.values())
            assert 0<=residual<=total, (g,success,residual,total)
            for x,v in unks.items():
                if v>residual: known[x]=0
                elif residual>total-v: known[x]=1
        if len(known)==n: return known

def source(arms=ARMS):
    return {a:json.load(gzip.open(P/f'{a}.json.gz'))['_stream'] for a in arms}

def lookup(data,b,i):
    return [(a,s,rec) for a in data for s,stage in data[a][b].items() if (rec:=stage.get(str(i))) is not None]

def read_labels(data,b,resolve_flags=True):
    gold=json.loads((P/f'gold_{b}.json').read_text())
    rows=[]
    for i,g in enumerate(gold):
        items=lookup(data,b,i)
        known=resolve(g,items) if resolve_flags else {}
        e=[(arm,r) for arm,s,r in items if arm in ('base','zoo') and s=='s1']
        rows.append((i,g,known,e))
    return rows

if __name__=='__main__':
    data=source()
    for b in ('math500','gsm8k'):
        unresolved=[]
        for i,g,known,e in read_labels(data,b):
            uk=[[(x,v) for x,v in Counter(r['ans']).items() if x not in known] for arm,r in e]
            if any(uk): unresolved.append((i,g,uk))
        print(b,len(unresolved), 'unresolved, first',str(unresolved[:2])[:600])
