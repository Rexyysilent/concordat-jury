"""Exact plurality U-statistics; first count is the pooled correct label."""
from fractions import Fraction
from math import comb

def elementary(v,k):
    e=[1]+[0]*k
    for x in v:
        for j in range(k,0,-1):e[j]+=x*e[j-1]
    return e[k]

def rescue3_pool(counts):
    c,*v=counts;W=sum(v);N=c+W
    return Fraction(c*(W*(W-1)-sum(x*(x-1) for x in v)),N*(N-1)*(N-2))

def rescue5_pool(counts):
    c,*v=counts;W=sum(v);N=c+W
    trip=elementary(v,3)+Fraction(sum(comb(x,2)*(W-x) for x in v),2)
    return (comb(c,2)*trip+Fraction(c*elementary(v,4),5))/comb(N,5)

def binary_pool(counts,k):
    c,*v=counts;W=sum(v);N=c+W
    return Fraction(sum(comb(c,j)*comb(W,k-j) for j in range(max(k//2+1,k-W),min(c,k)+1)),comb(N,k))

def plurality_pool(counts,k):
    c,*v=counts;W=sum(v);N=c+W
    numerator=Fraction(0)
    for j in range(max(1,k-W),min(c,k)+1):
        m=k-j
        if j>m:
            numerator+=comb(c,j)*comb(W,m)
            continue
        dp={(0,0):1}
        for x in v:
            new={}
            for (n,t),wt in dp.items():
                for a in range(min(x,j,m-n)+1):
                    key=(n+a,t+(a==j));new[key]=new.get(key,0)+wt*comb(x,a)
            dp=new
        credit=sum((Fraction(wt,t+1) for (n,t),wt in dp.items() if n==m),Fraction(0))
        numerator+=comb(c,j)*credit
    return numerator/comb(N,k)
