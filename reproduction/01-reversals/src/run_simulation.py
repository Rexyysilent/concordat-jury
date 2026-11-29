"""Monte Carlo validation using synthetic tasks, NOT calls to a language model.
A common sequence of nested vote budgets allows paired comparisons with n=5.
"""
from __future__ import annotations
import csv,json,time,argparse
from pathlib import Path
import numpy as np
from scipy.stats import beta, betabinom
from exact_core import closed_accuracy
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results'
BUDGETS=np.array([1,3,5,7,11,21,51,65,101,501],dtype=int)
parser=argparse.ArgumentParser();parser.add_argument('--seed-start',type=int,default=20260919);parser.add_argument('--prefix',default='simulation');args=parser.parse_args()
SEEDS=range(args.seed_start,args.seed_start+20);TASKS=50000;start=time.perf_counter()

def draw_latent(rng:np.random.Generator,size:int)->np.ndarray:
    out=[];count=0
    while count<size:
        proposals=rng.beta(2,2,size=2*(size-count)+100)
        h=(2*proposals-1)*(1-5.25*proposals*(1-proposals))
        assert np.all(np.abs(h)<=1+1e-14)
        keep=proposals[rng.random(len(proposals))<(1+h)/2]
        out.append(keep);count+=len(keep)
    return np.concatenate(out)[:size]

rows=[];stats={int(n):{'successes':0,'paired_sum':0,'paired_square_sum':0} for n in BUDGETS}
for seed in SEEDS:
    rng=np.random.default_rng(seed);Q=draw_latent(rng,TASKS)
    counts=np.zeros(TASKS,dtype=int);previous=0;votes={}
    for n in BUDGETS:
        counts+=rng.binomial(int(n-previous),Q);previous=n
        votes[int(n)]=(counts>n//2).astype(np.int8)
    ref=votes[5]
    for n in BUDGETS:
        n=int(n);v=votes[n];d=v-ref;s=int(v.sum());d1=int(d.sum());d2=int((d.astype(np.int16)**2).sum())
        stats[n]['successes']+=s;stats[n]['paired_sum']+=d1;stats[n]['paired_square_sum']+=d2
        rows.append({'seed':seed,'tasks':TASKS,'n':n,'successes':s,'accuracy':s/TASKS,
                     'paired_sum_vs_5':d1,'paired_square_sum_vs_5':d2})
N=TASKS*len(SEEDS);summary=[]
for n in BUDGETS:
    n=int(n);s=stats[n];p=s['successes']/N;se=np.sqrt(p*(1-p)/N)
    delta=s['paired_sum']/N
    dse=np.sqrt(max(0,(s['paired_square_sum']/N-delta**2)/(N-1)))
    truth=float(closed_accuracy(n))
    summary.append({'n':n,'tasks':N,**s,'accuracy':p,'mc_standard_error':se,
                    'mc_ci95_low':p-1.96*se,'mc_ci95_high':p+1.96*se,'analytic_accuracy':truth,
                    'z_error':(p-truth)/se,'paired_difference_vs_5':delta,'paired_se':dse,
                    'paired_ci95_low':delta-1.96*dse,'paired_ci95_high':delta+1.96*dse})
for name,data in [(f'{args.prefix}_by_seed.csv',rows),(f'{args.prefix}_summary.csv',summary)]:
    with open(OUT/name,'w',newline='') as fh:
        w=csv.DictWriter(fh,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
alpha=168/79;bet=152/79;control=[]
for n in range(1,1002,2):
    control.append({'n':n,'counterexample':float(closed_accuracy(n)),
                    'beta_control':float(betabinom.sf(n//2,n,alpha,bet))})
with open(OUT/'matched_beta_curve.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(control[0]));w.writeheader();w.writerows(control)
meta={'tasks':N,'seeds':list(SEEDS),'tasks_per_seed':TASKS,'budgets':BUDGETS.tolist(),
      'intervals':'Pointwise normal Monte Carlo intervals; no multiple-comparison adjustment.',
      'synthetic_only':True,'beta_control_limit':float(beta.sf(.5,alpha,bet)),
      'elapsed_seconds':time.perf_counter()-start,'numpy':np.__version__}
with open(OUT/f'{args.prefix}_metadata.json','w') as fh:json.dump(meta,fh,indent=2)
print(json.dumps(meta,indent=2))
for r in summary: print(r)
