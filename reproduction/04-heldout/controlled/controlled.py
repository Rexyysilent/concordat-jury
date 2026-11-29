"""Reproduce the paired modular-arithmetic policy experiment (NumPy plus SciPy)."""
import os
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
import csv
from math import comb
from pathlib import Path
import numpy as np
from scipy.stats import t as student

OUT = Path(__file__).resolve().parent
SEEDS = (11, 22, 33, 44, 55, 66)
K = 7

def data():
    pairs = [(a,b) for a in range(41) for b in range(a+1,41)]
    order = np.random.default_rng(501).permutation(len(pairs))
    X, Y = [], []
    for i in order:
        a,b = pairs[i]
        for op,label in enumerate(((a+b)%7,(b-a)%7,(a*b)%7)):
            X.append(np.r_[np.eye(7)[a%7], np.eye(7)[b%7], a/20-1, b/20-1, np.eye(3)[op]])
            Y.append(label)
    return np.array(X), np.array(Y), np.repeat(order[600:],3)

def forward(w,x):
    h = np.tanh(x@w[0] + w[1])
    logits = h@w[2]+w[3]
    p = np.exp(logits - logits.max(axis=1,keepdims=True))
    return h,p/p.sum(axis=1,keepdims=True)

def train(w,x,y,rng,ref=None):
    is_rl = ref is not None
    rate, steps = (0.002,400) if is_rl else (0.006,350)
    M,V = [np.zeros_like(a) for a in w],[np.zeros_like(a) for a in w]
    for step in range(1,steps+1):
        row=rng.integers(len(y),size=128)
        X,Y=x[row],y[row]
        h,p=forward(w,X)
        if not is_rl:
            d=p.copy()
            d[np.arange(len(Y)),Y]-=1
        else:
            actions = (rng.random((128,8,1))>p.cumsum(1)[:,None,:-1]).sum(axis=2)
            reward = (actions==Y[:,None]).astype(float)
            advantage = (reward-reward.mean(1,keepdims=True))*8/7
            d = np.zeros_like(p)
            np.add.at(d,(np.arange(len(Y))[:,None],actions),-advantage/8)
            log_ratio = np.log(p/ref[row])
            d += .025*p*(log_ratio-(p*log_ratio).sum(1,keepdims=True))
        d /= len(row)
        dh=(d@w[2].T)*(1-h*h)
        grads = (X.T@dh, dh.sum(0), h.T@d, d.sum(0))
        for k,g in enumerate(grads):
            M[k]=.9*M[k]+.1*g
            V[k]=.999*V[k]+.001*g*g
            w[k]-=rate*(M[k]/(1-.9**step))/(np.sqrt(V[k]/(1-.999**step))+1e-8)

def exact(p,y):
    q=p[np.arange(len(y)),y]
    wrong=p.copy()
    wrong[np.arange(len(y)),y]=0
    error=1-q
    r=wrong/error[:,None]
    e=np.zeros((len(y),7))
    e[:,0]=1
    for row in r.T:
        e[:,1:]+=row[:,None]*e[:,:-1]
    majority=sum(comb(7,k)*q**k*error**(7-k) for k in range(4,8))
    P=majority+720*q*error**6*e[:,6]+210*q**2*error**5*(e[:,2]*e[:,3]+2*e[:,5])+70*q**3*error**4*(e[:,2]+e[:,2]**2-e[:,3]-2*e[:,4])
    return q,P

def evaluate(p,y,rng):
    n=len(y)
    cdf=p.cumsum(1)[:,:-1]
    cal=(rng.random((n,32,1))>cdf[:,None,:]).sum(2)
    freq=np.stack([(cal==j).sum(1) for j in range(K)],1)
    c=freq[np.arange(n),y]
    freq[np.arange(n),y]=0
    W=32-c
    q=(c+.5)/33
    # Both numerator and denominator use unordered pairs.
    t=(.5*(freq*(freq-1)).sum(1)+1)/(.5*W*(W-1)+6)
    test=(rng.random((n,96,7,1))>cdf[:,None,None,:]).sum(3)
    votes=np.stack([(test==j).sum(2) for j in range(K)],2)
    height=votes.max(2)
    right=votes[np.arange(n),:,y]
    P=((right==height)/(votes==height[:,:,None]).sum(2)).mean(1)
    baseline=right.mean(1)/7
    return q,t,baseline,P

def models(q,t,gain,fold):
    F=np.column_stack([q,q**2,q**3])
    preds=[]
    for X in (F,np.column_stack([F,t,t[:,None]*F])):
        pred=np.zeros(len(q))
        for k in range(5):
            test=fold==k
            train=~test
            mu,sd=X[train].mean(0),X[train].std(0)
            sd=np.where(sd>1e-12,sd,1)
            Z=(X[train]-mu)/sd
            target=gain[train]
            beta=np.linalg.solve(Z.T@Z+.001*np.eye(Z.shape[1]),Z.T@(target-target.mean()))
            pred[test]=target.mean()+((X[test]-mu)/sd)@beta
        preds.append(pred)
    return preds

def write_csv(name,rows):
    with (OUT/name).open("w",newline="") as fp:
        writer=csv.DictWriter(fp,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def main():
    x,y,pairs=data()
    n=1800
    rows,metrics,contrasts=[],[],[]
    snapshots={}
    fold=np.repeat(np.arange(220)%5,3)
    for seed in SEEDS:
        rng=np.random.default_rng(seed)
        weights=[rng.normal(0,1/np.sqrt(x.shape[1]),size=(x.shape[1],64)),np.zeros(64),rng.normal(0,1/8,size=(64,7)),np.zeros(7)]
        train(weights,x[:n],y[:n],rng)
        base=[a.copy() for a in weights]
        ref=forward(base,x[:n])[1]
        train(weights,x[:n],y[:n],rng,ref)
        ckpts=dict(base=base,rl=weights)
        stage={}
        for j,(name,w) in enumerate(ckpts.items()):
            snapshots.update({f"seed{seed}_{name}_{key}":a.copy() for key,a in zip(("w1","b1","w2","b2"),w)})
            p=forward(w,x[n:])[1]
            q,P=exact(p,y[n:])
            qhat,that,batch1,batch7=evaluate(p,y[n:],np.random.default_rng(100000+seed*7+j))
            g=batch7-batch1
            pred1,pred2=models(qhat,that,g,fold)
            ri=lambda pred: np.sqrt(np.mean((g-pred)**2))
            metrics.append(dict(seed=seed,checkpoint=name,one=q.mean(),seven=P.mean(),gain=(P-q).mean(),sample_one=batch1.mean(),sample_seven=batch7.mean(),sample_gain=g.mean(),rmse_q=ri(pred1),rmse_qt=ri(pred2),delta_rmse=ri(pred2)-ri(pred1),decision_q=np.mean(g*(pred1>0)),decision_qt=np.mean(g*(pred2>0)),decision_difference=np.mean(g*((pred2>0).astype(float)-(pred1>0)))))
            stage[name]=metrics[-1]
            for i in range(len(q)):
                rows.append(dict(seed=seed,checkpoint=name,pair_id=pairs[i],op=i%3,fold=fold[i],gold=y[n+i],true_q=q[i],true_seven=P[i],cal_q=qhat[i],cal_collision=that[i],test_one=batch1[i],test_seven=batch7[i],pred_gain_q=pred1[i],pred_gain_qt=pred2[i]))
        res={key:stage["rl"][key]-stage["base"][key] for key in ("one","seven","gain","sample_gain")}
        contrasts.append(dict(seed=seed,**res))
    np.savez_compressed(OUT/"checkpoints.npz",**snapshots)
    write_csv("seed_checkpoint_metrics.csv",metrics)
    write_csv("paired_contrasts.csv",contrasts)
    write_csv("question_results.csv",rows)
    print("Absolute probabilities; multiply by 100 for percentage points.")
    def show(label,ar):
        a=np.array(ar); m=a.mean(); d=student.ppf(.975,5)*a.std(ddof=1)/np.sqrt(6)
        print(f"{label}: {m:.8f} [{m-d:.8f}, {m+d:.8f}]")
    for name in ("base","rl"):
        subset=[m for m in metrics if m["checkpoint"]==name]
        for key in metrics[0]:
            if key not in ("seed","checkpoint"):
                show(name+" "+key,[m[key] for m in subset])
    for key in list(contrasts[0])[1:]:
        show("paired RL minus base "+key,[m[key] for m in contrasts])
if __name__=="__main__": main()
