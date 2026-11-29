"""Sharp seven-vote plurality bounds, without a cap on the wrong alphabet.

Run: python unbounded7.py 2/5 1/2
     python unbounded7.py --self-test

q is the probability of a correct draw and t is the collision probability
conditional on a wrong draw. Use exact rational inputs, with 0 < t <= 1.
The only dependency is SymPy. The number of heavy-multiplicity branches
is ceil(1/t)-1. Very small t can require substantial time.
"""
import argparse
from math import comb, factorial
from typing import NamedTuple
import sympy as sp


class Endpoint(NamedTuple):
    profile: str
    score: sp.Expr


def score_from_e(q, elementary):
    e2, e3, e4, e5, e6 = elementary
    w = 1 - q
    majority = sum(comb(7, i)*q**i*w**(7-i) for i in range(4, 8))
    return (majority + 720*q*w**6*e6 +
            q**2*w**5*(210*e2*e3 + 420*e5) +
            70*q**3*w**4*(e2 + e2**2 - e3 - 2*e4))


def branch_function(q, t, j, h):
    """h = total mass of the j heavy atoms. Remaining atoms have mass b."""
    b = (t - h**2/j)/(1 - h)
    # Light e_k equals falling(n,k)*b^k/k!, with n*b=1-h.
    light = [sp.Integer(1)]
    for k in range(1, 7):
        light.append(sp.cancel(light[-1] * (1-h-(k-1)*b)/k))
    elementary = []
    for k in range(2, 7):
        ek = sum(comb(j, i)*(h/j)**i*light[k-i]
                 for i in range(min(j, k)+1))
        elementary.append(sp.cancel(ek))
    return sp.cancel(score_from_e(q, elementary))


def heavy_mass(t, j, n):
    total = j+n
    return (j + sp.sqrt(j*n*(total*t - 1)))/total


def candidate_light_counts(function, h, t, j):
    """Finite superset of integer neighbors of every real turning point.

    Eliminate h from dP/dh=0 and n(t-h^2/j)=(1-h)^2. Extra real
    resultant roots need no filtering beyond feasibility. Real-root
    isolating intervals, all rational, suffice to bracket neighboring n.
    """
    n_min = max(1, int(sp.ceiling(1/t))-j)
    counts = {n_min}
    numerator = sp.cancel(sp.diff(function, h)).as_numer_denom()[0]
    if numerator.is_constant():
        return counts
    n = sp.Symbol("n")
    resultant = sp.resultant(numerator, j*n*t-n*h**2-j*(1-h)**2, h)
    poly = sp.Poly(resultant, n, domain=sp.QQ)
    if poly.is_zero:
        raise ArithmeticError("Unexpected positive-dimensional resultant")
    for (left, right), _ in poly.intervals(eps=sp.Rational(1, 4)):
        for k in range(max(n_min, int(sp.floor(left))), int(sp.ceiling(right))+1):
            counts.add(k)
    return counts


def exact_sign(value):
    """Scores consist of real algebraic numbers. Avoid numerical tie-breaking."""
    value = sp.expand(value)
    if value == 0:
        return 0
    if value.is_positive is True:
        return 1
    if value.is_negative is True:
        return -1
    # Isolate as a single root of its minimal polynomial when needed.
    root = sp.polys.numberfields.to_number_field(value).to_root(radicals=False)
    if root == 0 or root.is_zero:
        return 0
    if root > 0:
        return 1
    if root < 0:
        return -1
    raise ArithmeticError("Unable to compare algebraic scores exactly")


def validate(q, t):
    if not (0 <= q <= 1 and 0 < t <= 1):
        raise ValueError("Expected 0 <= q <= 1 and 0 < t <= 1")


def bounds(q, t):
    q, t = sp.Rational(q), sp.Rational(t)
    validate(q, t)
    if q in (0, 1):
        constant = Endpoint("any feasible profile", q)
        return constant, constant
    candidates = []
    reciprocal = 1/t
    if reciprocal.is_Integer:
        k = int(reciprocal)
        e = [sp.Rational(comb(k, i), k**i) if k >= i else 0 for i in range(2, 7)]
        candidates.append(Endpoint(f"{k} equal atoms", score_from_e(q, e)))
    h = sp.Symbol("h")
    for j in range(1, int(sp.ceiling(reciprocal))):
        function = branch_function(q, t, j, h)
        for n in sorted(candidate_light_counts(function, h, t, j)):
            h_val = heavy_mass(t, j, n)
            value = sp.radsimp(function.subs(h, h_val))
            candidates.append(Endpoint(f"{j} heavy and {n} light", sp.expand(value)))
        h_limit = sp.sqrt(j*t)
        value = sp.radsimp(function.subs(h, h_limit))
        candidates.append(Endpoint(f"{j} heavy and diffuse limit", sp.expand(value)))
    low = high = candidates[0]
    for candidate in candidates[1:]:
        if exact_sign(candidate.score - low.score) < 0:
            low = candidate
        if exact_sign(candidate.score - high.score) > 0:
            high = candidate
    return low, high


def finite_score(q, t, j, n):
    k = j+n
    h = heavy_mass(t, j, n)
    a, b = h/j, (1-h)/n
    e = [sum(comb(j,i)*comb(n,l-i)*a**i*b**(l-i)
             for i in range(max(0,l-n),min(j,l)+1)) for l in range(2,7)]
    return score_from_e(q, e)


def self_test():
    from itertools import product
    cases = [
        (sp.Rational(2,5), sp.Rational(1,2)),
        (sp.Rational(1,2), sp.Rational(1,2)),
        (sp.Rational(3,7), sp.Rational(1,3)),
        (sp.Rational(8,9), sp.Rational(7,15)),
        (sp.Rational(1,3), sp.Integer(1)),
    ]
    checked = 0
    for q, t in cases:
        lo, hi = bounds(q, t)
        for j,n in product(range(1,int(sp.ceiling(1/t))),range(1,10)):
            if (j+n)*t < 1:
                continue
            val = sp.expand(finite_score(q,t,j,n))
            assert exact_sign(lo.score-val) <= 0 and exact_sign(val-hi.score) <= 0
            checked += 1
        print(f"q={q}, t={t}: {lo.profile} to {hi.profile}")
    print(f"Verified {checked} finite profiles by direct symmetric-function expansion.")
    # A sharp interior optimizer that a sweep over small alphabets would miss.
    q, t = sp.Rational(201,500), sp.Rational(1,2)
    lo, hi = bounds(q,t)
    assert (lo.profile, hi.profile) == ("1 heavy and 147 light", "1 heavy and 2 light")
    h_symbol = sp.Symbol("h")
    branch = branch_function(q,t,1,h_symbol)
    # The finite-cap candidate test also includes the upper endpoint.
    candidates = candidate_light_counts(branch,h_symbol,t,1)
    cap_147_light_counts = {n for n in candidates if n <= 146} | {146}
    for n in cap_147_light_counts:
        assert exact_sign(lo.score - sp.expand(finite_score(q,t,1,n))) < 0
    print("Certified a 148-label minimum and the strict gap at cap 147.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("q", nargs="?")
    parser.add_argument("t", nargs="?")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.q is None or args.t is None:
        parser.error("provide q and t, or --self-test")
    else:
        for title, endpoint in zip(("infimum", "supremum"), bounds(args.q, args.t)):
            print(f"{title}: {endpoint.score} = {endpoint.score.evalf(15)} [{endpoint.profile}]")
