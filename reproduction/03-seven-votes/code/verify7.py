#!/usr/bin/env python3
"""Exact sharp seven-vote plurality bounds for a finite wrong-label cap.

Examples:
    python verify7.py 2/5 1/2 4
    python verify7.py 9/10 1/2 5
    python verify7.py --self-test

All calculations and candidate comparisons use rational arithmetic, including
comparisons between distinct real quadratic fields. Input q, t and L denote
correct probability, conditional wrong-label collision, and label cap.
Pooling, i.i.d. draws, and uniform modal-tie credit are assumed.
"""

import argparse
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, factorial, isqrt, prod


def sign(x):
    return (x > 0) - (x < 0)


def surd_sign(a, b, d):
    """Sign of a+b*sqrt(d), d>=0, with every input rational."""
    if not b or not d:
        return sign(a)
    if not a or sign(a) == sign(b):
        return sign(b)
    return sign(a) * sign(a*a-b*b*d)


@dataclass(frozen=True)
class Quad:
    """a+b*sqrt(d); arithmetic within one field, comparison across fields."""
    a: F
    b: F
    d: F

    def __add__(self, other):
        if isinstance(other, Quad):
            if self.d != other.d:
                raise ValueError("addition requires shared radicand")
            return Quad(self.a + other.a, self.b + other.b, self.d)
        return Quad(self.a + other, self.b, self.d)

    __radd__ = __add__

    def __mul__(self, other):
        if isinstance(other, Quad):
            if self.d != other.d:
                raise ValueError("multiplication requires shared radicand")
            return Quad(self.a*other.a+self.b*other.b*self.d,
                        self.a*other.b+self.b*other.a, self.d)
        return Quad(self.a*other, self.b*other, self.d)

    __rmul__ = __mul__

    def cmp(self, other):
        # Move the second radical to the right: compare h with b2*sqrt(d2).
        a, b, d = self.a-other.a, self.b, self.d
        left = surd_sign(a, b, d)
        right = sign(other.b) if other.d else 0
        if left != right:
            return sign(left-right)
        if not left:
            return 0
        return left * surd_sign(a*a+b*b*d-other.b**2*other.d, 2*a*b, d)

    def __str__(self):
        if not self.b or not self.d:
            return str(self.a)
        u, v = isqrt(self.d.numerator), isqrt(self.d.denominator)
        if u*u == self.d.numerator and v*v == self.d.denominator:
            return str(self.a+self.b*F(u,v))
        return f"({self.a}) + ({self.b}) sqrt({self.d})"


def elementary_for_blocks(blocks, degree=6):
    """Coefficients of prod((1+x*z)**m mod z**(degree+1))."""
    coefficients = [1]+[0]*degree
    for multiplicity, x in blocks:
        terms = [1]
        power = 1
        for j in range(1, min(multiplicity, degree)+1):
            power = power*x
            terms.append(comb(multiplicity,j)*power)
        coefficients = [
            sum(coefficients[i-j]*terms[j] for j in range(min(i,len(terms)-1)+1))
            for i in range(degree+1)
        ]
    return coefficients


def seven_score(q, blocks):
    w = 1-q
    _, _, e2, e3, e4, e5, e6 = elementary_for_blocks(blocks)
    majority = sum(comb(7,c)*q**c*w**(7-c) for c in range(4,8))
    return (majority + 720*q*w**6*e6
            + q**2*w**5*(210*e2*e3+420*e5)
            + 70*q**3*w**4*(e2+e2*e2+(-1)*e3+(-2)*e4))


def two_level_patterns(t, cap):
    for k in range(1, cap+1):
        if k*t == 1:
            yield [(k, Quad(F(1,k), F(0), F(0)))]
        elif k*t > 1:
            # k is the exact positive support, m is the count of larger labels.
            for m in range(1,k):
                if m*t >= 1:
                    break
                ell = k-m
                d = m*ell*(k*t-1)
                yield [(m, Quad(F(1,k),F(1,k*m),d)),
                       (ell, Quad(F(1,k),-F(1,k*ell),d))]


def bounds(q, t, cap):
    if not isinstance(cap,int) or cap<1 or not 0<=q<=1 or not F(1,cap)<=t<=1:
        raise ValueError("require L>=1, 0<=q<=1 and 1/L<=t<=1")
    low = high = None
    for blocks in two_level_patterns(t, cap):
        score = seven_score(q, blocks)
        if low is None or score.cmp(low[0]) < 0:
            low = score, blocks
        if high is None or score.cmp(high[0]) > 0:
            high = score, blocks
    return low, high


def direct_score(q, r):
    """Independent sum over vote-count vectors with exact tie credit."""
    p = [q]+[(1-q)*x for x in r]
    def terms(index, left, counts):
        if index == len(p)-1:
            c = counts+[left]
            if c[0] == max(c):
                yield (F(factorial(7),prod(factorial(n) for n in c)*c.count(c[0]))
                       *prod(x**n for x,n in zip(p,c)))
        else:
            for n in range(left+1):
                yield from terms(index+1,left-n,counts+[n])
    return sum(terms(0,7,[]))


def partitions(total, maximum):
    if total == 0:
        yield []
    for n in range(1,min(total,maximum)+1):
        for rest in partitions(total-n,n):
            yield [n]+rest


def self_test():
    # All integer partitions give reproducible rational test histograms.
    n_identity = n_bound = 0
    for denominator in range(1,10):
        for counts in partitions(denominator, denominator):
            if len(counts)>7:
                continue
            r = [F(c,denominator) for c in counts]
            t = sum(x*x for x in r)
            for q in (F(1,5),F(3,7),F(4,5)):
                score = seven_score(q, [(1,x) for x in r])
                assert score == direct_score(q,r)
                n_identity += 1
                lo, hi = bounds(q,t,len(r))
                target = Quad(score,F(0),F(0))
                assert lo[0].cmp(target)<=0 and hi[0].cmp(target)>=0
                n_bound += 1
    for q in (F(0),F(1),F(1,3),F(3,7),F(9,10)):
        a = direct_score(q,[F(1,2),F(1,2)])
        b = direct_score(q,[F(2,3),F(1,6),F(1,6)])
        assert b-a == F(35,108)*q*q*(1-q)**4*(3-7*q)
    assert Quad(F(0),F(2),F(2)).cmp(Quad(F(0),F(1),F(8)))==0
    assert Quad(F(0),F(-2),F(2)).cmp(Quad(F(0),F(-1),F(8)))==0
    assert Quad(F(1),F(7),F(3)).cmp(Quad(F(2),F(5),F(6)))<0
    print(f"{n_identity} exact multinomial identities; {n_bound} bounds checks;"
          " five crossover checks and three cross-field arithmetic checks passed.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('q',type=F,nargs='?')
    parser.add_argument('t',type=F,nargs='?')
    parser.add_argument('L',type=int,nargs='?')
    parser.add_argument('--self-test',action='store_true')
    args=parser.parse_args()
    if args.self_test:
        self_test()
    else:
        if None in (args.q,args.t,args.L):
            parser.error("supply q, t, L or use --self-test")
        for name,(value,blocks) in zip(('minimum','maximum'),bounds(args.q,args.t,args.L)):
            print(name, str(value))
            print("  witness:", ", ".join(f"{m} x [{x}]" for m,x in blocks))


if __name__ == '__main__':
    main()
