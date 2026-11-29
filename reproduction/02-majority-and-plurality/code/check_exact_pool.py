from fractions import Fraction
from math import comb
from itertools import combinations
from plurality_exact import *

def brute(counts,k):
    labels=[i for i,c in enumerate(counts) for _ in range(c)]
    total=Fraction(0)
    for ix in combinations(range(len(labels)),k):
        ns=[0]*len(counts)
        for t in ix:ns[labels[t]]+=1
        if ns[0]==max(ns):total+=Fraction(1,ns.count(max(ns)))
    return total/comb(len(labels),k)

checks=0
for counts in [(3,2,1,1),(1,1,1,1,1),(4,0,2,3),(0,3,2),(5,0),(2,2,2,2),(3,1,1,1,1)]:
    for k in range(1,sum(counts)+1):
        assert plurality_pool(counts,k)==brute(counts,k),(counts,k)
        checks+=1
    for k,func in [(3,rescue3_pool),(5,rescue5_pool)]:
        assert plurality_pool(counts,k)-binary_pool(counts,k)==func(counts)
        checks+=1
print({'exact_subset_and_identity_checks':checks})
