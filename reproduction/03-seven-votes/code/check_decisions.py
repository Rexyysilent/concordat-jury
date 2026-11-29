"""Check the opposite seven-vote decisions by independent count enumeration."""
from fractions import Fraction as F
from verify7 import direct_score

q = F(33, 100)
examples = [
    ((F(1, 2), F(1, 2)), -F(539761876269, 160000000000000)),
    ((F(2, 3), F(1, 6), F(1, 6)), F(245366100133, 160000000000000)),
]
for wrong, expected_gain in examples:
    assert sum(x*x for x in wrong) == F(1, 2)
    probability = direct_score(q, wrong)
    assert probability-q == expected_gain
    print(f"Wrong distribution {wrong}: {float(probability):.9%} correct; exact gain {expected_gain}.")
