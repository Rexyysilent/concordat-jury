#!/usr/bin/env python3
"""Predict heldout 7-vote improvement over one response in Ding's released pools.

python heldout.py answer_distributions_deid.parquet [output_dir]
Requires numpy and pyarrow, and ding_seven.py beside this file.
Sampling the recorded tokens means uniform splitting of the recorded answer
multiset, not recovery of original chronological order. See audit README.
"""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from itertools import product
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from ding_seven import score, SOURCE_SHA

SEEDS=(314159,271828,161803,141421)
QKNOTS=(0,.1,.25,.5,.75,.9,1.)
TKNOTS=(0,.25,.5,.75,1.)
PENALTIES=(.1,1.,10.)
NBOOT=5000


def hats(z,knots):
    return np.array([np.interp(z,knots,y) for y in np.eye(len(knots))]).T


def designs(q,t):
    qmain=hats(q,QKNOTS)
    # Center the t contrasts around 1/2, retaining exactly the original q basis.
    tmain=hats(t,TKNOTS)-hats(np.array([.5]),TKNOTS)
    # Symmetric redundant columns are harmless with independent ridge penalty.
    interact=np.einsum('ij,ik->ijk',qmain,tmain).reshape(len(q),-1)
    return qmain, np.column_stack((qmain,interact))


def rr(X,y,ii,jj,lam):
    # Same unpenalized training mean and centered penalized basis for both fits.
    xbar=X[ii].mean(axis=0);ybar=y[ii].mean()
    A=X[ii]-xbar
    v=np.linalg.solve(A.T@A+lam*np.eye(A.shape[1]), A.T@(y[ii]-ybar))
    return (X[jj]-xbar)@v+ybar


def crossfit(X,y,fold,bench):
    pred=np.full(len(y),np.nan)
    for b in set(bench):
        for f in range(5):
            train=(bench==b)&(fold!=f);test=(bench==b)&(fold==f)
            # Inner CV holds out each remaining group of cases.
            losses=[]
            for lam in PENALTIES:
                sqerr=0.
                for g in range(5):
                    if g==f: continue
                    ti=train&(fold!=g); vi=train&(fold==g)
                    p=rr(X,y,ti,vi,lam)
                    sqerr+=np.sum((p-y[vi])**2)
                losses.append(sqerr)
            pred[test]=rr(X,y,train,test,PENALTIES[np.argmin(losses)])
    assert np.isfinite(pred).all()
    return pred


def summarize(D, fout):
    bench,case,cal_c,tes_c,g,y0,y1=D
    groups=np.array([f'{b}:{s}' for b,s in zip(bench,case)])
    keys,case_index=np.unique(groups,return_inverse=True)
    # Stratified by benchmark, case bootstrap conditional on fitted predictions.
    rng=np.random.default_rng(884421)
    boot=np.zeros((NBOOT,len(keys)))
    for b in np.unique(bench):
        ii=np.flatnonzero(np.char.startswith(keys,str(b)+':'))
        boot[:,ii]=rng.multinomial(len(ii),np.ones(len(ii))/len(ii),size=NBOOT)
    for name,subset in [
        ('all',np.ones(len(g),dtype=bool)),('aime',bench=='aime'),
        ('gpqa',bench=='gpqa_diamond'),
        ('calibration_mixed',(cal_c>0)&(cal_c<25)),
        ('both_halves_mixed',(cal_c>0)&(cal_c<25)&(tes_c>0)&(tes_c<25)),
        ]:
        # Exact target signs are determined before floating-point conversion.
        # score() and the one-call fraction are reduced together downstream.
        def mean(value, weights):
            n=np.bincount(case_index,weights.astype(float),minlength=len(keys))
            z=np.bincount(case_index,value*weights,minlength=len(keys))
            return z.sum()/n.sum(), (boot@z)/(boot@n)
        def write(metric, point, draws):
            lo,hi=np.quantile(draws,[.025,.975])
            fout.writerow((name,metric,round(point,8),round(lo,8),round(hi,8)))
        avg=lambda x:mean(x,subset)
        err0,bs0=avg((y0-g)**2); err1,bs1=avg((y1-g)**2)
        write('rmse_q_pp',100*np.sqrt(err0),100*np.sqrt(bs0))
        write('rmse_qt_pp',100*np.sqrt(err1),100*np.sqrt(bs1))
        write('rmse_q_minus_qt_pp',100*(np.sqrt(err0)-np.sqrt(err1)),100*(np.sqrt(bs0)-np.sqrt(bs1)))
        write('mse_reduction_pct',100*(1-err1/err0),100*(1-bs1/bs0))
        mask=subset&(g!=0)
        stable=(y0>0)==(g>0);better=(y1>0)==(g>0)
        for nm,vec in [('sign_accuracy_q_pct',stable),('sign_accuracy_qt_pct',better),
                       ('sign_accuracy_diff_pp',better.astype(int)-stable.astype(int))]:
            p,d=mean(vec.astype(float),mask);write(nm,100*p,100*d)
        for nm,vec in [('seven_minus_one_pp',g),
                       ('policy_q_minus_one_pp',(y0>0)*g),
                       ('policy_qt_minus_one_pp',(y1>0)*g),
                       ('policy_qt_minus_policy_q_pp',((y1>0).astype(int)-(y0>0).astype(int))*g)]:
            p,d=avg(vec);write(nm,100*p,100*d)
        print(name, 'pool-repetitions',sum(subset),'nonzero target',sum(mask),
              'q vs q+t RMSE',100*np.sqrt(err0),100*np.sqrt(err1))


def main():
    f=Path(sys.argv[1]);out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('.')
    out.mkdir(parents=True,exist_ok=True)
    assert hashlib.sha256(f.read_bytes()).hexdigest()==SOURCE_SHA
    rows=pq.read_table(f).to_pylist()
    bench=np.array([r['benchmark'] for r in rows]); cases=np.array([r['case_id'] for r in rows])
    keys=np.unique(np.column_stack((bench,cases)),axis=0)
    folds={}
    for b in np.unique(bench):
        ids=sorted(s for name,s in keys if name==b)
        ids.sort(key=lambda s:hashlib.sha256(('ding-cv-2026:'+b+':'+s).encode()).digest())
        folds.update({(b,s):j%5 for j,s in enumerate(ids)})
    folds=np.array([folds[(b,s)] for b,s in zip(bench,cases)])
    runs=[]
    with (out/'predictions.csv').open('w') as handle:
        wr=csv.writer(handle)
        wr.writerow(('row','seed','benchmark','case_id','fold','cal_correct',
                     'test_correct','collision_shrunk','heldout_gain','pred_q','pred_qt'))
        for seed in SEEDS:
            rng=np.random.default_rng(seed)
            cal_c=[];tes_c=[];t=[];g=[]
            for row in rows:
                hist=json.loads(row['answer_counts'])
                c=hist.pop(row['ground_truth'],0)
                ns=np.array([c]+[hist[k] for k in sorted(hist) if hist[k]>0],dtype=int)
                assert ns.sum()==row['total']==50
                a=rng.multivariate_hypergeometric(ns,25)
                d=ns-a;wrong=a[1:]; w=25-int(a[0])
                C=int(np.dot(wrong,wrong-1))//2; pairs=w*(w-1)//2
                cal_c.append(a[0]);tes_c.append(d[0])
                t.append((C+1)/(pairs+2))
                h=tuple(sorted(int(z) for z in d[1:] if z))
                from fractions import Fraction
                gain=score(int(d[0]),h,False)[1]-Fraction(int(d[0]),25)
                g.append(float(gain))
            cal_c,tes_c,t,g=map(np.asarray,(cal_c,tes_c,t,g))
            x0,x1=designs(cal_c/25,t)
            p0,p1=[crossfit(x,g,folds,bench) for x in (x0,x1)]
            runs.append((bench,cases,cal_c,tes_c,g,p0,p1))
            wr.writerows(zip(range(len(rows)),[seed]*len(rows),bench,cases,folds,cal_c,tes_c,t,g,p0,p1))
    stacked=[np.concatenate(col) for col in zip(*runs)]
    with (out/'metrics.csv').open('w') as handle:
        w=csv.writer(handle);w.writerow(('subset','metric','estimate','ci_025','ci_975'))
        summarize(stacked,w)
    print('cases:',len(keys), 'rows:',len(rows), 'splits:',len(SEEDS))


if __name__=='__main__':
    main()
