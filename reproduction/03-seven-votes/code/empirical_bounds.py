#!/usr/bin/env python3
"""Sharp seven-vote plug-in bounds from correct fraction, wrong collision and cap.

Kaihua Ding, Self-Consistency as Predictor of Accuracy, CC BY 4.0.
https://github.com/dingkaihua/self_consistency_as_predictor_of_accuracy
Pinned source daa16cf0da38d6a4acb4cc30400959ba9bb41d01,
data/answer_distributions_deid.parquet. Run
    python empirical_bounds.py path/to/answer_distributions_deid.parquet
Requires pyarrow and the accompanying verify7.py.
Statistics apply to iid resampling from a recorded pool, keeping
_UNPARSEABLE_ as one wrong label and resolving modal ties uniformly.
The observed number of distinct positive-frequency wrong labels supplies an
upper bound on the allowed alphabet. Endpoint and inclusion comparisons are
exact. Widths are summarized using decimal approximations to exact values.
"""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import pyarrow.parquet as pq
from verify7 import Quad, bounds, seven_score

SHA = "a4303eddab350fbc8d0f46b53906c72c405c48d713042016282c57af30e3f85b"
CLASSES = ("strict_gain", "strict_loss", "straddles", "nonloss_endpoint",
           "nongain_endpoint", "identified_tie", "q_zero", "q_one")


def decimal_value(v):
    def convert(x):
        return Decimal(x.numerator)/Decimal(x.denominator)
    return convert(v.a)+convert(v.b)*convert(v.d).sqrt()


@lru_cache(maxsize=None)
def interval(q, t, cap):
    (lo,_),(hi,_) = bounds(q,t,cap)
    baseline = Quad(q,F(0),F(0))
    pair = lo.cmp(baseline), hi.cmp(baseline)
    names = {(1,1):"strict_gain", (-1,-1):"strict_loss", (-1,1):"straddles",
             (0,1):"nonloss_endpoint", (-1,0):"nongain_endpoint", (0,0):"identified_tie"}
    return lo,hi,names[pair],lo.cmp(hi)<0


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source",type=Path)
    args=ap.parse_args()
    assert hashlib.sha256(args.source.read_bytes()).hexdigest()==SHA
    data=pq.read_table(args.source).to_pylist()
    assert len(data)==5300
    stats=defaultdict(Counter)
    for row in data:
        counts=json.loads(row["answer_counts"])
        c=counts.pop(row["ground_truth"],0)
        wrong=[v for v in counts.values() if v>0]
        assert c+sum(wrong)==row["total"]==50
        q=F(c,50)
        wide=False
        width=Decimal(0)
        if q in (0,1):
            name="q_zero" if not q else "q_one"
            left = right = Decimal(q.numerator)
        else:
            w=sum(wrong)
            t=F(sum(v*v for v in wrong),w*w)
            lo,hi,name,wide=interval(q,t,len(wrong))
            actual=seven_score(q,[(1,F(v,w)) for v in wrong])
            actual=Quad(actual,F(0),F(0))
            assert lo.cmp(actual)<=0<=hi.cmp(actual)
            left, right = decimal_value(lo), decimal_value(hi)
            if wide:
                width=right-left
                assert width>0
        for key in ("all",row["benchmark"]):
            group=stats[key]
            group.update([name,"pools"])
            group["nonzero_width"]+=int(wide)
            group["width_sum"]+=100*width
            group["lower_sum"] += 100*left
            group["upper_sum"] += 100*right
    print("data_sha256:",SHA)
    print("distinct nondegenerate (q,t,L):",interval.cache_info().currsize)
    print(",".join(("benchmark","pools",*CLASSES,"nonzero_width","mean_width_pp","mean_nonzero_width_pp","mean_lower_percent","mean_upper_percent")))
    for name,group in stats.items():
        assert sum(group[c] for c in CLASSES)==group["pools"]
        print(name,group["pools"],*(group[c] for c in CLASSES),group["nonzero_width"],
              f"{group['width_sum']/group['pools']:.8f}",
              f"{group['width_sum']/group['nonzero_width']:.8f}" if group["nonzero_width"] else "NA",
              f"{group['lower_sum']/group['pools']:.8f}",f"{group['upper_sum']/group['pools']:.8f}",sep=",")


if __name__=="__main__":
    with localcontext() as ctx:
        ctx.prec=70
        main()
