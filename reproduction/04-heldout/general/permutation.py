"""Post-hoc conditional permutation test for question-specific collision information."""
import csv, os, sys
from pathlib import Path
import numpy as np
P=Path(__file__).parent
sys.path.insert(0,str(P.parent/'paired'))
from predict import design

def predict_loo(x, y, offset):
    """Exact stage-wise LOOCV, equivalent to predict.py train-fold RMS scaling."""
    count=len(y)-1
    outer=np.einsum('ij,ik->ijk',x,x)
    cross=(x*(y-offset)[:,None])
    gram=outer.sum(axis=0)-outer
    diag=np.arange(x.shape[1])
    scale2=gram[:,diag,diag]/count
    scale2[scale2<1e-15]=1.
    gram[:,diag,diag]+=scale2
    coeff=np.linalg.solve(gram,(cross.sum(0)-cross)[...,None])[...,0]
    return offset+(x*coeff).sum(axis=1)

def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--draws',type=int,default=999)
    args=parser.parse_args()
    with (P/'predict_resolved/predictions.csv').open() as f: rows=list(csv.DictReader(f))
    pp={}
    for arm in ('base','rl'):
        stage=[r for r in rows if r['model']==arm]
        q=np.array([float(r['cal_q']) for r in stage]); t=np.array([float(r['cal_t']) for r in stage])
        target=np.array([float(r['target']) for r in stage])
        years=np.array([r['year'] for r in stage]); problem=[(r['year'],r['problem']) for r in stage]
        groups=[np.flatnonzero((q==k)&(years==b)) for b in np.unique(years) for k in np.unique(q)]
        groups=[ix for ix in groups if len(ix)>1 and np.ptp(t[ix])>0]
        full,offset=design(q,t,True); base=full[:,:3]
        qpred=predict_loo(base,target,offset)
        actual=predict_loo(full,target,offset)
        assert np.allclose(actual,[float(r['loqo_qt']) for r in stage],atol=1e-9)
        assert np.allclose(qpred,[float(r['loqo_q']) for r in stage],atol=1e-9)
        pp[arm]=problem,target,t,groups,base,offset,actual,qpred
        print(arm,len(groups),'movable strata,',sum(map(len,groups)),'movable questions',flush=True)
    assert pp['rl'][0]==pp['base'][0]
    def rmse_errors(e): return np.array([np.sqrt(np.mean(e**2)),np.sqrt(np.mean((e[1]-e[0])**2))])
    true=rmse_errors(np.stack([pp[arm][6]-pp[arm][1] for arm in pp]))
    reference=rmse_errors(np.stack([pp[arm][7]-pp[arm][1] for arm in pp]))
    print('actual reduction vs q',100*(reference-true),flush=True)
    rng=np.random.default_rng(438381); result=[]
    for _ in range(args.draws):
        err=[]
        for arm in pp:
            _,y,t,groups,x,offset,*_=pp[arm]
            shuffled=t.copy()
            for ix in groups: shuffled[ix]=rng.permutation(t[ix])
            expanded=np.column_stack((x,x*shuffled[:,None]))
            err.append(predict_loo(expanded,y,offset)-y)
        result.append(rmse_errors(np.stack(err)))
    null=np.stack(result); p=(1+np.count_nonzero(null<=true,axis=0))/(args.draws+1)
    print('shuffled t reduction vs q, .025 median .975',100*np.quantile(reference-null,[.025,.5,.975],axis=0))
    print('actual vs shuffled greater reduction; plus-one p',p)
if __name__=='__main__': main()
