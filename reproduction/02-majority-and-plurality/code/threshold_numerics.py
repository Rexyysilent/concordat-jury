"""Numerical scalar optima after proved endpoint reduction.
Finite-budget values here are numerical estimates, not interval certificates.
"""
from pathlib import Path
import csv, json
import numpy as np
from scipy.special import betainc
from scipy.optimize import brentq, minimize_scalar
from numpy.polynomial.legendre import leggauss
ROOT=Path(__file__).resolve().parents[1]
nodes,weights=leggauss(180)
def mean(a,s):
    return a+1/s-(1-a)/np.expm1(s*(1-a))
def loss(a,s,n):
    if np.isinf(n):return mean(a,s)-np.expm1(s/2)/np.expm1(s*(1-a))
    ans=0.
    for l,r in [(a,.5),(.5,1.)]:
        x=(l+r)/2+(r-l)*nodes/2
        g=x-betainc((n+1)/2,(n+1)/2,x)
        ans+=(r-l)/2*np.dot(weights,g*np.exp(-s*(x-a)))
    return ans*s/(-np.expm1(-s*(1-a)))
def root_a(s,n):
    return brentq(lambda a:loss(a,s,n),0,.5,xtol=2e-14)
def optimum(n):
    def f(s):return mean(root_a(s,n),s)
    grid=np.geomspace(.001,25,160);vals=np.array([f(s) for s in grid]);candidates=[]
    for j in range(1,len(grid)-1):
        if vals[j]>=max(vals[j-1],vals[j+1]):
            res=minimize_scalar(lambda s:-f(s),bounds=(grid[j-1],grid[j+1]),method='bounded',options={'xatol':1e-12})
            candidates.append((float(-res.fun),float(res.x)))
    mu,s=max(candidates);a=root_a(s,n)
    return {'n':'inf' if np.isinf(n) else n,'mu':mu,'a':a,'s':s,'residual':loss(a,s,n),'local_maxima_found':len(candidates)}
def main():
    rows=[optimum(n) for n in [3,5,7,11,21,31,51,101,301,501,1001,3001,10001,np.inf]]
    with (ROOT/'results/threshold_numerics.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
