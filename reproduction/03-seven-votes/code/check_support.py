#!/usr/bin/env python3
"""Certificate that the seven-vote minimum first occurs at support 1147.

At q=403/1000 and t=1/2 the two-level reduction leaves one family with
one heavy atom and n light atoms; n=1 also covers the two-equal endpoint.
Resultant root isolation is provided by unbounded7.candidate_light_counts.
The cap-1146 check also uses verify7.bounds as a separate enumeration.
"""
from fractions import Fraction
import sympy as sp
from unbounded7 import (bounds, branch_function, candidate_light_counts,
                        exact_sign, heavy_mass)
from verify7 import bounds as capped_bounds


def as_sympy(v):
    return sp.Rational(v.a) + sp.Rational(v.b)*sp.sqrt(sp.Rational(v.d))


def main():
    q = sp.Rational(403, 1000)
    t = sp.Rational(1, 2)
    h = sp.Symbol("h")
    branch = branch_function(q, t, 1, h)
    root_neighbors = candidate_light_counts(branch, h, t, 1)

    def value(n):
        return sp.expand(sp.radsimp(branch.subs(h, heavy_mass(t,1,n))))

    optimum = value(1146)
    low, _ = bounds(q, t)
    assert low.profile == "1 heavy and 1146 light"
    assert exact_sign(low.score-optimum) == 0
    assert 1146 in root_neighbors
    for n in root_neighbors-{1146}:
        assert exact_sign(value(n)-optimum) > 0
    dust = sp.expand(sp.radsimp(branch.subs(h, sp.sqrt(t))))
    assert exact_sign(dust-optimum) > 0

    # The restricted integer interval n=1,...,1145 has a new endpoint at 1145.
    # The other candidates remain the feasible isolated-root neighbors.
    cap_candidates = {n for n in root_neighbors if n<=1145} | {1,1145}
    cap_min = value(1145)
    for n in cap_candidates-{1145}:
        assert exact_sign(value(n)-cap_min) > 0
    (independent_min, _), _ = capped_bounds(Fraction(403,1000), Fraction(1,2),1146)
    assert exact_sign(as_sympy(independent_min)-cap_min) == 0

    print("Root-isolation candidate light counts:", sorted(root_neighbors))
    print("Support-cap 1146 candidate light counts:", sorted(cap_candidates))
    print("Unique two-level optimum: 1 heavy + 1146 light (support 1147)")
    for label, competitor in [("support 1146 optimum (1145 light)",cap_min),
                              ("neighbor 1147 light",value(1147)),
                              ("diffuse limit",dust)]:
        gap = competitor-optimum
        assert exact_sign(gap)>0
        print(f"{label} minus unrestricted minimum: {gap.evalf(15)} (strictly positive)")


if __name__ == "__main__":
    main()
