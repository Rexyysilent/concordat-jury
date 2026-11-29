"""Post hoc algebraic decomposition of the paired policy comparison; independent checks."""
import controlled as experiment
from math import factorial, prod
from itertools import combinations_with_replacement
import numpy as np

def check_score():
    rng=np.random.default_rng(321)
    p=rng.dirichlet(np.arange(1,8),size=4)
    y=np.array([0,3,5,6])
    _,expected=experiment.exact(p,y)
    actual=np.zeros(len(y))
    for labels in combinations_with_replacement(range(7),7):
        count=np.bincount(labels,minlength=7)
        likelihood=factorial(7)/prod(factorial(int(c)) for c in count)*np.prod(p**count,axis=1)
        winner=count==count.max()
        actual+=likelihood*winner[y]/winner.sum()
    np.testing.assert_allclose(actual,expected,rtol=1e-12,atol=1e-15)

def components():
    x,y,ids=experiment.data()
    assert len(set(ids))==220 and set(np.bincount(np.unique(ids,return_inverse=True)[1]))=={3}
    cut=1800
    gold=y[cut:]
    def separate(p):
        truth=p[np.arange(len(gold)),gold]
        wrong=p.copy()
        wrong[np.arange(len(gold)),gold]=0
        return truth,wrong/(1-truth[:,None])
    def gain(q,r):
        p=r*(1-q[:,None])
        p[np.arange(len(gold)),gold]=q
        return (experiment.exact(p,gold)[1]-q).mean()
    rows=[]
    for seed in experiment.SEEDS:
        rng=np.random.default_rng(seed)
        w=[rng.normal(0,1/np.sqrt(x.shape[1]),size=(x.shape[1],64)),np.zeros(64),rng.normal(0,1/8,size=(64,7)),np.zeros(7)]
        experiment.train(w,x[:cut],y[:cut],rng)
        qb,rb=separate(experiment.forward(w,x[cut:])[1])
        ref=experiment.forward(w,x[:cut])[1]
        experiment.train(w,x[:cut],y[:cut],rng,ref)
        qr,rr=separate(experiment.forward(w,x[cut:])[1])
        bb,br,rb_score,rr_score=gain(qb,rb),gain(qb,rr),gain(qr,rb),gain(qr,rr)
        at_q=.5*(rb_score-bb+rr_score-br)
        at_r=.5*(br-bb+rr_score-rb_score)
        np.testing.assert_allclose(at_q+at_r,rr_score-bb,atol=1e-13)
        rows.append(dict(seed=seed,base_base=bb,baseq_rlr=br,rlq_baser=rb_score,rl_rl=rr_score,part_correctness=at_q,part_conditional_wrong_shape=at_r,mean_base_collision=np.mean(np.sum(rb**2,axis=1)),mean_rl_collision=np.mean(np.sum(rr**2,axis=1))))
    experiment.write_csv("posthoc_shape.csv",rows)
    for key in rows[0]:
        if key=="seed":continue
        a=np.array([m[key] for m in rows]); m=a.mean(); d=experiment.student.ppf(.975,5)*a.std(ddof=1)/np.sqrt(6)
        print(f"{key}: {m:.8f} [{m-d:.8f}, {m+d:.8f}]")
if __name__=="__main__":
    check_score()
    print("Four seven-label profiles matched independent exhaustive occupancy summation.")
    components()
