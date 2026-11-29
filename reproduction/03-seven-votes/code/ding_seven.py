"""Audit k=7 voting in Kaihua Ding's de-identified release (CC BY 4.0).

Source: https://github.com/dingkaihua/self_consistency_as_predictor_of_accuracy
Commit daa16cf0da38d6a4acb4cc30400959ba9bb41d01; file data/answer_distributions_deid.parquet.
Download that file, then run python ding_seven.py path/to/answer_distributions_deid.parquet.
Requires pyarrow. This analysis computes additional derived scores; no new model calls.
A pool uses the released keys, retaining _UNPARSEABLE_ as a single wrong answer.
"""
import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from math import comb
from pathlib import Path

import pyarrow.parquet as pq

SOURCE_SHA = "a4303eddab350fbc8d0f46b53906c72c405c48d713042016282c57af30e3f85b"

@lru_cache(maxsize=None)
def score(c, wrong, replacement):
    """Binary and uniformly tie-broken plurality probabilities per pool."""
    n = c + sum(wrong)
    if replacement:
        denominator = n**7
        binary = sum(comb(7,j)*c**j*(n-c)**(7-j) for j in range(4,8))
    else:
        denominator = comb(n,7)
        binary = sum(comb(c,j)*comb(n-c,7-j) for j in range(4,8))
    rescue = F()
    for j in (1,2,3):
        before = {(0,0): 1}
        for v in wrong:
            after = Counter()
            for (size, ties), ways in before.items():
                for count in range(min(j, 7-j-size)+1):
                    add = comb(size+count, count)*v**count if replacement else comb(v,count)
                    after[size+count, ties+int(count==j)] += ways*add
            before = after
        correct_choices = comb(7,j)*c**j if replacement else comb(c,j)
        rescue += correct_choices*sum(F(ways,ties+1) for (size,ties),ways in before.items() if size==7-j)
    return F(binary,denominator), (binary+rescue)/denominator

def main():
    source = Path(sys.argv[1]); assert hashlib.sha256(source.read_bytes()).hexdigest() == SOURCE_SHA
    rows = pq.read_table(source).to_pylist()
    assert len(rows)==5300
    groups = {}
    sample_total = correct_total = 0
    for row in rows:
        counts=json.loads(row["answer_counts"]); c=counts.pop(row["ground_truth"],0)
        wrong=tuple(sorted(counts.values())); assert c+sum(wrong)==row["total"]==50
        correct_total+=c; sample_total+=50
        values=[F(c,50),*score(c,wrong,True),*score(c,wrong,False)]
        for key in ("all",row["benchmark"]):
            sums=groups.setdefault(key,[0]*6)
            for i,v in enumerate(values): sums[i]+=v
            sums[5]+=1
    assert (correct_total,sample_total)==(95226,265000)
    print("benchmark,pools,one,with_replacement_binary,with_replacement_plurality,subset_binary,subset_plurality")
    for key,sums in groups.items():
        print(key,sums[5],*(f"{float(100*v/sums[5]):.8f}" for v in sums[:5]),sep=",")

if __name__=="__main__": main()
