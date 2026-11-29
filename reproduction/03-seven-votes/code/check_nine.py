"""Exact nine-vote obstruction to a two-level extremizer.

There are three wrong labels and uniform tie credit. Given q=40/109 and
wrong-answer collision t=7/18, the unique minimizing wrong distribution
up to permutation is (1/2, 1/3, 1/6). Requires Python 3, standard library.
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb, factorial, prod


def coefficient_by_counts(r, correct):
    """Multinomial success coefficient, before multiplying by q^c(1-q)^(9-c)."""
    total = F(0)
    for i in range(10-correct):
        for j in range(10-correct-i):
            counts = (i,j,9-correct-i-j)
            if max(counts)>correct:
                continue
            denominator = factorial(correct)*prod(factorial(a) for a in counts)
            tie_count = 1+counts.count(correct)
            total += (F(factorial(9), denominator*tie_count)
                      * prod(x**a for x,a in zip(r,counts)))
    return total


def coefficients(r):
    e=sum(x*y for x,y in combinations(r,2))
    g=prod(r)
    return [0,0,0,840*e*g+560*e**3+1680*g*g,315*(e-g+e**2-3*e*g)]


def main():
    checks = 0
    for denominator in range(1,11):
        for a in range(denominator+1):
            for b in range(denominator-a+1):
                r=[F(x,denominator) for x in (a,b,denominator-a-b)]
                for j,x in enumerate(coefficients(r)):
                    assert x==coefficient_by_counts(r,j)
                    checks+=1
    r=[F(1,2),F(1,3),F(1,6)]
    t=sum(x*x for x in r)
    assert t==F(7,18)
    e=(1-t)/2
    g=prod(r)
    assert (e,g)==(F(11,36),F(1,36))
    q=F(40,109)
    w=1-q
    linear=840*e*w-(315+945*e)*q
    quadratic=1680*w
    assert linear+2*quadratic*g==0 and quadratic>0
    res=sum(x*q**j*w**(9-j) for j,x in enumerate(coefficients(r)))
    majority=sum(comb(9,j)*q**j*w**(9-j) for j in range(5,10))
    print(f"Coefficient checks: {checks}; unique minimum: {res+majority}")


if __name__=='__main__':
    main()
