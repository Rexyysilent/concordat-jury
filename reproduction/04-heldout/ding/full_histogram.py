"""Post hoc direct calibration-half seven-vote estimate, matched to heldout.py.

Run after heldout.py with OPENBLAS_NUM_THREADS=1:
    python full_histogram.py /path/to/answer_distributions_deid.parquet /path/to/output
"""
import csv
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from ding_seven import score, SOURCE_SHA
from heldout import SEEDS,NBOOT


def reconstruct(source, output):
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    raw=pq.read_table(source).to_pylist()
    with (output/'predictions.csv').open() as f:
        preds=iter(list(csv.DictReader(f)))
    records=[]
    for seed in SEEDS:
        rng=np.random.default_rng(seed)
        for i,row in enumerate(raw):
            hist=json.loads(row['answer_counts'])
            n_correct=hist.pop(row['ground_truth'],0)
            counts=np.array([n_correct]+[hist[k] for k in sorted(hist) if hist[k]>0])
            a=rng.multivariate_hypergeometric(counts,25)
            d=counts-a
            p=next(preds)
            assert (int(p['seed']),int(p['row']),int(p['cal_correct']),int(p['test_correct']))==(seed,i,a[0],d[0])
            def gain(half):
                right=int(half[0]); wrong=tuple(sorted(int(v) for v in half[1:] if v))
                return float(score(right,wrong,False)[1]-Fraction(right,25))
            g=gain(d); assert g==float(p['heldout_gain'])
            w=int(25-a[0]); t=(np.dot(a[1:],a[1:]-1)/2+1)/(w*(w-1)/2+2)
            assert t==float(p['collision_shrunk'])
            records.append((row['benchmark'],row['case_id'],int(a[0]),g,float(p['pred_q']),float(p['pred_qt']),gain(a)))
    assert next(preds,None) is None
    return list(map(np.asarray,zip(*records)))


def main():
    source=Path(sys.argv[1]); out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('.')
    bench,cases,c,g,q,qt,full=reconstruct(source,out)
    keys,idx=np.unique(np.char.add(np.char.add(bench,':'),cases),return_inverse=True)
    weights=np.zeros((NBOOT,len(keys)))
    rng=np.random.default_rng(884421)
    for b in np.unique(bench):
        m=np.flatnonzero(np.char.startswith(keys,str(b)+':'))
        weights[:,m]=rng.multinomial(len(m),np.ones(len(m))/len(m),size=NBOOT)
    with (out/'full_histogram_metrics.csv').open('w') as f:
        writer=csv.writer(f);writer.writerow(['subset','metric','point','ci025','ci975'])
        for name,ii in [('all',np.ones(len(c),bool)),('aime',bench=='aime'),
                         ('gpqa',bench=='gpqa_diamond'),('calibration_mixed',(c>0)&(c<25))]:
            def group_mean(x,mask=ii):
                n=np.bincount(idx,mask.astype(float),minlength=len(keys))
                s=np.bincount(idx,x*mask,minlength=len(keys))
                return np.r_[s.sum()/n.sum(),(weights@s)/(weights@n)]
            def write(n,x):
                lo,hi=np.quantile(x[1:],[.025,.975]);writer.writerow([name,n,*(round(y,8) for y in [x[0],lo,hi])])
            scores={}
            for label,pred in [('q',q),('qt',qt),('direct',full)]:
                scores[label]={'rmse_pp':100*np.sqrt(group_mean((pred-g)**2)),
                               'utility_pp':100*group_mean(g*(pred>0)),
                               'sign_acc_pct':100*group_mean(((pred>0)==(g>0)).astype(float),ii&(g!=0))}
                for metric,val in scores[label].items():write(metric+'_'+label,val)
            for label in ('qt','q'):
                for metric in scores[label]:
                    write(metric+'_'+label+'_minus_direct',scores[label][metric]-scores['direct'][metric])
            print(name, {method:[float(v[0]) for v in measures.values()] for method,measures in scores.items()})


if __name__=='__main__':
    main()
