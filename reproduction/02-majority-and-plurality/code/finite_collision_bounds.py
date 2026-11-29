"""Integer-sharp five-vote rescue bounds from c, W and wrong collision pairs.

K is sum choose(v_i,2), not a probability estimate. Correct and wrong counts
refer to one fixed pool. Bounds are exact over compatible wrong-label counts.
"""
from functools import lru_cache
from fractions import Fraction
from math import comb


def constant_part(c,W,S2):
    return (Fraction(comb(c,2),12)*(2*W**3-3*W**2+3*(1-W)*S2)
            +Fraction(c,120)*(W**4-6*W*W*S2+3*S2*S2))


def rescue5_expanded(counts):
    c,*v=counts;W=sum(v);N=c+W
    S2=sum(x*x for x in v);S3=sum(x**3 for x in v);S4=sum(x**4 for x in v)
    num=constant_part(c,W,S2)+Fraction(c,120)*((5*(c-1)+8*W)*S3-6*S4)
    return num/comb(N,5)


def rescue5_collision_bounds(c,W,K,max_labels=None):
    if any(type(v) is not int or v<0 for v in (c,W,K)) or c+W<5:
        raise ValueError('c,W,K must be nonnegative integers and c+W>=5.')
    if K>comb(W,2):raise ValueError('Infeasible collision pair count.')
    if max_labels is not None and (type(max_labels) is not int or max_labels<1):
        raise ValueError('max_labels must be a positive integer.')
    A=5*(c-1)+8*W
    def cost(v):return A*v**3-6*v**4
    @lru_cache(None)
    def solve(w,j):
        if w==0:return (0,0) if j==0 else None
        if j<0 or j>comb(w,2):return None
        low=None;high=None
        for v in range(1,w+1):
            sub=solve(w-v,j-comb(v,2))
            if sub is not None:
                cv=cost(v);lo=sub[0]+cv;hi=sub[1]+cv
                low=lo if low is None else min(low,lo)
                high=hi if high is None else max(high,hi)
        return None if low is None else (low,high)
    @lru_cache(None)
    def solve_cap(w,j,h):
        if w==0:return (0,0) if j==0 else None
        if h==0 or j<0 or j>comb(w,2):return None
        low=None;high=None
        for v in range(1,w+1):
            sub=solve_cap(w-v,j-comb(v,2),min(h-1,w-v))
            if sub is not None:
                cv=cost(v);lo=sub[0]+cv;hi=sub[1]+cv
                low=lo if low is None else min(low,lo)
                high=hi if high is None else max(high,hi)
        return None if low is None else (low,high)
    ext=solve(W,K) if max_labels is None else solve_cap(W,K,min(max_labels,W))
    if ext is None:raise ValueError('No integer label-count vector has these summaries.')
    fixed=constant_part(c,W,W+2*K)
    return tuple((fixed+Fraction(c*x,120))/comb(c+W,5) for x in ext)
