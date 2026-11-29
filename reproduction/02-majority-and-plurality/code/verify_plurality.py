"""Independent exhaustive checks for plurality identities and sharp five-vote bounds."""
from itertools import product
from math import factorial, sqrt
import json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize


def poly_plurality(prob, k):
    ans=0.
    for seq in product(range(len(prob)), repeat=k):
        cnt=np.bincount(seq,minlength=len(prob))
        if cnt[0]==cnt.max():
            ans+=float(np.prod([prob[i] for i in seq]))/np.count_nonzero(cnt==cnt[0])
    return ans


def binary(q,k):
    return sum(factorial(k)/factorial(j)/factorial(k-j)*q**j*(1-q)**(k-j) for j in range(k//2+1,k+1))


def rescue(q,r,k):
    w=1-q
    s2=sum(x*x for x in r)
    if k==3:return q*w*w*(1-s2)
    s3=sum(x**3 for x in r);s4=sum(x**4 for x in r)
    return 10*q*q*w**3*(1-1.5*s2+.5*s3)+q*w**4*(1-6*s2+3*s2*s2+8*s3-6*s4)


def extremal(t,L):
    if abs(t-1)<1e-12:return np.array([1.]),np.r_[1.,np.zeros(L-1)]
    ell=int(np.ceil(1/t-1e-12))
    a=(1+sqrt(max(0,(ell*t-1)/(ell-1))))/ell
    b=(1-sqrt(max(0,(ell-1)*(ell*t-1))))/ell
    rmin=np.r_[np.full(ell-1,a),b]
    a=(1+sqrt(max(0,(L-1)*(L*t-1))))/L
    b=(1-sqrt(max(0,(L*t-1)/(L-1))))/L
    rmax=np.r_[a,np.full(L-1,b)]
    return rmin,rmax


def main():
    rng=np.random.default_rng(20261125)
    identity=[]
    for L in range(1,5):
        for rep in range(8):
            q=float(rng.uniform(.02,.98));r=rng.dirichlet(np.ones(L))
            prob=np.r_[q,(1-q)*r]
            for k in (3,5):
                ex=poly_plurality(prob,k)
                pred=binary(q,k)+rescue(q,r,k)
                identity.append(abs(ex-pred))
    bound_violation=[]
    for L in range(2,21):
        for rep in range(200):
            q=float(rng.uniform(.0001,.9999));r=rng.dirichlet(np.ones(L)*rng.uniform(.05,3))
            t=float(r@r);lo,hi=extremal(t,L)
            actual=rescue(q,r,5)
            bound_violation.append(max(rescue(q,lo,5)-actual,actual-rescue(q,hi,5),0))
    opt_violation=[];opt_count=0
    for L in range(3,9):
        for q in (.01,.1,.5,.9):
            for t in np.linspace(1/L+.005,.97,8):
                lo,hi=extremal(t,L)
                flo=rescue(q,lo,5);fhi=rescue(q,hi,5)
                cons=[{'type':'eq','fun':lambda x:x.sum()-1},{'type':'eq','fun':lambda x,t=t:x@x-t}]
                for sg in (-1,1):
                    for rep in range(3):
                        x0=rng.dirichlet(np.ones(L))
                        opt=minimize(lambda x:sg*rescue(q,x,5),x0,method='SLSQP',bounds=[(0,1)]*L,constraints=cons,options={'ftol':1e-12,'maxiter':600})
                        if opt.success and abs(opt.x@opt.x-t)<1e-8:
                            val=rescue(q,opt.x,5);opt_count+=1
                            opt_violation.append(max(flo-val,val-fhi,0))
    result={'max_identity_error':max(identity),'identity_checks':len(identity),'random_vectors':len(bound_violation),'max_random_bound_violation':max(bound_violation),'successful_optimizations':opt_count,'max_optimization_bound_violation':max(opt_violation)}
    print(json.dumps(result,indent=2))
    with open((Path(__file__).resolve().parents[1]/'results'/'verify_plurality_results.json'),'w') as f:json.dump(result,f,indent=2)

if __name__=='__main__':main()
