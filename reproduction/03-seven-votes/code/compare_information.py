"""Same observed wrong-label cap, without the collision constraint.

Usage: python compare_information.py path/to/answer_distributions_deid.parquet
At fixed q and L, merging all wrong labels minimizes plurality accuracy.
Equalizing the L wrong probabilities maximizes it. Conditional on the total
assigned to a pair, modal tie credit is symmetric and decreases with the
imbalance of the two counts. The probability of a central binomial interval
increases as the parameter moves toward 1/2, so balancing never hurts.
"""
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys
import pyarrow.parquet as pq
from verify7 import seven_score
from ding_seven import SOURCE_SHA

@lru_cache(None)
def score_range(correct, cap):
    q = F(correct, 50)
    if q in (0, 1):
        return q, q
    return seven_score(q, [(1, F(1))]), seven_score(q, [(cap, F(1, cap))])

def main(source):
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SOURCE_SHA
    rows = pq.read_table(source).to_pylist()
    lower = upper = F(0)
    signs = Counter()
    for row in rows:
        hist = json.loads(row["answer_counts"])
        correct = hist.pop(row["ground_truth"], 0)
        q = F(correct, 50)
        lo, hi = score_range(correct, sum(v > 0 for v in hist.values()))
        lower += lo
        upper += hi
        if 0 < q < 1:
            signs[(lo > q)-(lo < q), (hi > q)-(hi < q)] += 1
    print("Mixed-pool sign pairs at fixed q and cap:", sorted(signs.items()))
    for label,value in [("lower",lower),("upper",upper),("width",upper-lower)]:
        with localcontext() as context:
            context.prec = 45
            v = 100 * Decimal(value.numerator) / (Decimal(value.denominator)*len(rows))
            print(f"Mean {label} (% or pp): {v:.8f}")
if __name__ == "__main__":
    main(Path(sys.argv[1]))
