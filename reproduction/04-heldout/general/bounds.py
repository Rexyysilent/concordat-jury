"""Conservative all-question seven-vote ranges for Kim's larger corpora.

Pool all correct extracts. Wrong labels use the source's deterministic string normalizer.
For a cell whose individual correct flags are not identified by the published counts,
hold its total correct fixed. Upper-bound by separating every ambiguous wrong draw.
Lower-bound by merging into one label every possible ambiguous wrong label and its
matching identified wrong scores. These are refinements / coarsenings of every
possible wrong vote partition consistent with the data.
"""
import csv, sys
from collections import Counter
from pathlib import Path
import numpy as np
from resolve import source, read_labels, P
import argparse
from source_grading import norm
sys.path.insert(0,str(P.parent/'paired'))
from predict import plurality7
from functools import lru_cache
@lru_cache(None)
def score(c,wrong):
    return float(plurality7(c,wrong))
def bycell(r, known):
    hist=Counter(r['ans']); c=r['c']; knownwrong=Counter(); unknown=set()
    for x,k in hist.items():
        if x not in known: unknown.add(norm(x)); continue
        if not known[x]: knownwrong[norm(x)]+=k
    unknownwrong=len(r['ans'])-c-knownwrong.total()
    upper=list(knownwrong.values())+[1]*unknownwrong
    lower=[k for x,k in knownwrong.items() if x not in unknown]
    merged=sum(k for x,k in knownwrong.items() if x in unknown)+unknownwrong
    if merged: lower.append(merged)
    return c/len(r['ans']),score(c,tuple(sorted(lower))),score(c,tuple(sorted(upper))),bool(unknown)
def local_flags(gold, row):
    known={x:1 for x in row['ans'] if x and norm(x)==norm(gold)}
    known['']=0
    if sum(known.get(x,0) for x in row['ans'])==row['c']:
        known.update({x:0 for x in row['ans'] if x not in known})
    return known
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--cell-local',action='store_true')
    parser.add_argument('--counts-only',action='store_true')
    args=parser.parse_args()
    local=args.cell_local
    counts_only=args.counts_only
    data=source(('base','zoo')) if local or counts_only else source()
    tag='counts_only_' if counts_only else ('local_' if local else '')

    for b in ('math500','gsm8k'):
        rows=[]
        for i,g,known,e in read_labels(data,b,not (local or counts_only)):
            x={}
            for arm,r in e:
                if counts_only:
                    c=r['c']; n=len(r['ans']); w=n-c; q=c/n
                    lo=score(c,(w,) if w else ())
                    hi=score(c,(1,)*w)
                    unresolved=hi>lo
                else:
                    q,lo,hi,unresolved=bycell(r,local_flags(g,r) if local else known)
                x[arm]=np.array([q,lo,hi,float(unresolved)])
            rows.append((i,x['base'],x['zoo']))
        with (P/f'bounds_{tag}{b}.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow('problem base_q base_lo base_hi base_unresolved rl_q rl_lo rl_hi rl_unresolved'.split())
            for i,base,rl in rows: w.writerow((i,*base,*rl))
        base=np.stack([v for i,v,_ in rows]); rl=np.stack([v for i,_,v in rows])
        intervals=np.stack([rl[:,1] -base[:,2] -(rl[:,0]-base[:,0]), rl[:,2] -base[:,1] -(rl[:,0]-base[:,0])],axis=1)
        print(b,'base and RL [one, seven-low, seven-high, unresolved frac]',np.round(100*np.stack((base.mean(0),rl.mean(0))),4).tolist())
        print('gain change bounded in pp',np.round(100*intervals.mean(0),4))
        rng=np.random.default_rng(47291); means=[]
        for _ in range(100):
            ix=rng.integers(len(rows),size=(100,len(rows))); means.extend(intervals[ix].mean(axis=1))
        arr=np.stack(means); print('conservative bootstrap envelope',np.round(100*np.array([np.quantile(arr[:,0],.025),np.quantile(arr[:,1],.975)]),4))
if __name__=='__main__': main()
