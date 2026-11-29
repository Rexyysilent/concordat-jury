"""Exact certificate of the seven-vote support transition at t=1/2.

Run with Python 3 and SymPy. All sign decisions use rationals or an exact
quadratic-surd comparison; no numerical root-finding is used.

The high wrong-label mass is x, and l=(1-x)^2/(1/2-x^2) equal small
masses complete it. The symbolic F removes an x-independent constant
from P7 and divides the remainder by q*(1-q)^4. Put b=1/sqrt(2).

For q in [0.40314,0.40315], the Bernstein certificate controls the signs
of H=(x-1)^5*F_x/(2x-1) and its derivatives. Thus F_x has opposite sign
to H in (1/2,b). At the critical q, F has one interior maximum and its
unique minimum on the continuous branch is b. Below it, an interior
minimum approaches b. Because l is strictly increasing and tends to
infinity as x approaches b, the minimizing integer l diverges. Its
asymptotic coefficient in l ~ coefficient/(q_critical-q) is given by
(1-b)^2*(-H_x)/(2*b*H_q) at (b,q_critical).

One can verify the finite example at q=201/500 independently by running
this same file; it uses Sturm isolation and rational interval evaluation.
"""
from fractions import Fraction as R
from math import comb, isqrt

import sympy as sp


x, q = sp.symbols("x q")
t = sp.Rational(1, 2)
b = sp.sqrt(t)
qlo, qhi = R("0.40314"), R("0.40315")


def objective():
    power = [None, sp.S.One] + [
        x**j + (t-x*x)**(j-1)/(1-x)**(j-2) for j in range(2, 7)
    ]
    e = [sp.S.One]
    for j in range(1, 7):
        e.append(sp.factor(sum((-1)**(i-1)*e[j-i]*power[i]
                               for i in range(1, j+1))/j))
    w = 1-q
    return sp.factor(35*q*((3*(1-t)*w-2*q)*e[3] - 4*q*e[4]
                           + 12*w*e[5]) + 720*w*w*e[6])


def bernstein_range(poly, xlo, xhi, qlo, qhi):
    """Range enclosure using the positive partition of unity on a rectangle.

    For u=(x-lo)/(hi-lo), write x^i in the univariate Bernstein basis of
    degree deg. The coefficient of B_{k,deg}(u) is the sum in basis().
    Products of the x and q bases give the tensor-product coefficients.
    A polynomial lies between the smallest and largest such coefficients.
    """
    terms = dict(sp.Poly(poly, x, q).terms())
    m, n = max(i for i,j in terms), max(j for i,j in terms)

    def basis(deg, i, k, lo, hi):
        return sum(comb(i,j)*lo**(i-j)*(hi-lo)**j*R(comb(k,j),comb(deg,j))
                   for j in range(min(k,i)+1))

    coeffs = [
        sum(R(v)*basis(m,i,k,xlo,xhi)*basis(n,j,p,qlo,qhi)
            for (i,j), v in terms.items())
        for k in range(m+1) for p in range(n+1)
    ]
    return min(coeffs), max(coeffs)


def surd_sign(expr):
    """Return sign of a+c sqrt(2), by comparing rational squares."""
    expr = sp.expand(expr)
    c = expr.coeff(sp.sqrt(2))
    a = sp.expand(expr - c*sp.sqrt(2))
    assert a.is_Rational and c.is_Rational
    if a*c < 0:
        return sp.sign(a)*sp.sign(a*a-2*c*c)
    return sp.sign(a+c)


def certify_transition(F):
    H = sp.cancel((x-1)**5*sp.diff(F,x)/(2*x-1))
    assert sp.Poly(H,x,q).total_degree() == 10
    num, den = sp.fraction(F)
    assert sp.expand(den-8*(x-1)**4) == 0
    assert F.subs(x,sp.Rational(1,2)) == 0
    critical = sp.expand(H.subs(x,b))
    expected = ((-565 + 12795*sp.sqrt(2)/32)*q*q
                + (-795 + 17985*sp.sqrt(2)/32)*q
                + sp.Rational(3585,4) - 2535*sp.sqrt(2)/4)
    assert sp.expand(critical-expected) == 0
    assert surd_sign(critical.subs(q,qlo)) == -1
    assert surd_sign(critical.subs(q,qhi)) == 1
    assert R("0.707")**2 < R(1,2) < R("0.708")**2

    # Each tuple establishes direction * polynomial > positive lower bound.
    checks = [
        ("H", H, ".50", ".63", -1, ".0046"),
        ("Hx", sp.diff(H,x), ".63", ".66", 1, ".2219"),
        ("H", H, ".66", ".69", 1, ".0052"),
        ("Hx", sp.diff(H,x), ".69", ".708", -1, ".191"),
        ("Hq", sp.diff(H,q), ".707", ".708", 1, ".206"),
        ("num(F)", num, ".707", ".708", -1, ".000217"),
    ]
    for name, poly, a, z, direction, threshold in checks:
        lower, _ = bernstein_range(direction*poly,R(a),R(z),qlo,qhi)
        assert lower > R(threshold)
        print(f"{direction:+d} * {name} > {threshold} on [{a},{z}]")
    print("Critical q in (0.40314, 0.40315); six rectangle signs certified.")
    return H


def sqrt_box(r):
    """Width 1e-60 rational enclosure for sqrt(r), r rational and >=0."""
    r = R(r)
    scale = 10**60
    k = isqrt(r.numerator*scale**2//r.denominator)
    return R(k,scale), R(k+1,scale)


def mul(left, right):
    v = [a*b for a in left for b in right]
    return min(v),max(v)


def polynomial_box(poly, box):
    value = (R(0), R(0))
    for coeff in sp.Poly(poly,x).all_coeffs():
        value = tuple(v+R(coeff) for v in mul(value,box))
    return value


def certify_148(F, H):
    # Work in original score units (less the x-independent constant).
    q0 = sp.Rational(201,500)
    raw = sp.factor(F.subs(q,q0)*q0*(1-q0)**4)
    num,den = sp.fraction(raw)
    H0 = sp.Poly(H.subs(q,q0),x)
    intervals = H0.intervals(inf=sp.Rational(1,2),sup=sp.Rational(708,1000),
                             eps=sp.Rational(1,10**12))
    assert len(intervals) == 2
    neighbors = set()
    for (lo,hi),mult in intervals:
        assert mult == 1 and hi**2 < t
        ell = lambda z: (1-z)**2/(t-z*z)
        assert sp.floor(ell(lo)) == sp.floor(ell(hi))
        floor = int(sp.floor(ell(lo)))
        neighbors.update([floor,floor+1])
    assert neighbors == {1,2,146,147}
    bounds = {}
    for ell in [1,2,146,147,None]:
        if ell is None:
            box = sqrt_box(R(1,2))
        else:
            box = tuple((1+a)/(ell+1) for a in sqrt_box(R(ell*(ell-1),2)))
        lo,hi = polynomial_box(den,box)
        assert lo*hi > 0
        bounds[ell] = mul(polynomial_box(num,box),(1/hi,1/lo))
    assert all(bounds[147][1] < iv[0] for l,iv in bounds.items() if l!=147)
    print("At q=201/500, t=1/2, the minimal extremal support is 1+147=148.")


if __name__ == "__main__":
    F = objective()
    H = certify_transition(F)
    certify_148(F,H)
