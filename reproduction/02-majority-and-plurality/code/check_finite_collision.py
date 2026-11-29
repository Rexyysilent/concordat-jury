from collections import defaultdict
from math import comb
from plurality_exact import rescue5_pool
from finite_collision_bounds import *
import json
from pathlib import Path

def partitions(n,m=None):
    if n==0:
        yield ()
        return
    m=n if m is None else min(n,m)
    for v in range(m,0,-1):
        for tail in partitions(n-v,v):yield (v,)+tail

identity=0;checks=0
for W in range(13):
    ps=list(partitions(W))
    for c in (0,1,2,5):
        if W+c<5:continue
        groups=defaultdict(list);capped=defaultdict(list)
        for v in ps:
            r=rescue5_pool([c,*v])
            assert r==rescue5_expanded([c,*v]),(c,v)
            identity+=1
            K=sum(comb(x,2) for x in v)
            groups[K].append(r)
            if len(v)<=3:capped[K].append(r)
        for K,rs in groups.items():
            assert rescue5_collision_bounds(c,W,K)==(min(rs),max(rs)),(c,W,K)
            checks+=1
        for K,rs in capped.items():
            assert rescue5_collision_bounds(c,W,K,max_labels=3)==(min(rs),max(rs)),(c,W,K)
            checks+=1
out={'expanded_identity_exact_checks':identity,'integer_sharp_bound_exact_checks':checks,'max_W':12,'c_values':[0,1,2,5]}
print(json.dumps(out,indent=2))
with open((Path(__file__).resolve().parents[1]/'results'/'check_finite_collision_results.json'),'w') as f:json.dump(out,f,indent=2)
