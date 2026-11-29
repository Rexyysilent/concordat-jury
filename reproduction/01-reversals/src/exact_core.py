"""Exact rational calculations for log-concave majority-vote counterexamples.
Python >=3.10; no network access. SymPy is used for certificates.
"""
from __future__ import annotations
from math import comb, factorial
from typing import Sequence
import sympy as sp
q = sp.Symbol('q')
b = 6*q*(1-q)
a = 2*q-1
u = 4*q*(1-q)
explicit_f = sp.expand(b*(1+a*(1-sp.Rational(21,4)*q*(1-q))))

def H(s: int) -> sp.Rational:
    if s < 0: raise ValueError('s must be nonnegative')
    return sp.Rational(6*factorial(s+1)**2, factorial(2*s+3)*(2*s+5))

def moment_matrix(k: int) -> sp.Matrix:
    return sp.Matrix(k+1,k+1,lambda i,j: 4**(i+j)*H(i+j))

def integrate_poly(poly: sp.Expr) -> sp.Rational:
    p=sp.Poly(sp.expand(poly),q)
    return sum((v/sp.Integer(i[0]+1) for i,v in p.terms()),sp.Rational(0))

def exact_accuracy(f: sp.Expr,n: int) -> sp.Rational:
    """Independent exact beta integration, not the closed form."""
    if n<1 or n%2!=1: raise ValueError('n must be a positive odd integer')
    out=sp.Rational(0)
    for (power,), coeff in sp.Poly(f,q).terms():
        for k in range(n//2+1,n+1):
            out += coeff*comb(n,k)*sp.Rational(factorial(k+power)*factorial(n-k),factorial(n+power+1))
    return sp.factor(out)

def closed_accuracy(n: int) -> sp.Rational:
    if n<1 or n%2!=1: raise ValueError('n must be a positive odd integer')
    return sp.Rational(67*n**3+819*n**2+2981*n+3189,128*(n+2)*(n+4)*(n+6))

def bernstein_coeffs(poly: sp.Expr,left=sp.Rational(0),right=sp.Rational(1)) -> list[sp.Rational]:
    """Exact power-to-Bernstein conversion on a rational interval."""
    p=sp.Poly(poly,q); degree=p.degree()
    if degree is sp.S.NegativeInfinity: return [sp.Rational(0)]
    old=list(reversed(p.all_coeffs()))
    d=[sum((old[j]*comb(j,i)*left**(j-i)*(right-left)**i for j in range(i,degree+1)),sp.Rational(0)) for i in range(degree+1)]
    return [sum((d[i]*sp.Rational(comb(k,i),comb(degree,i)) for i in range(k+1)),sp.Rational(0)) for k in range(degree+1)]

def bernstein_bound(poly: sp.Expr,parts: int=8) -> sp.Rational:
    return max(abs(c) for i in range(parts) for c in bernstein_coeffs(poly,sp.Rational(i,parts),sp.Rational(i+1,parts)))

def positive_certificate(poly: sp.Expr,max_parts: int=1024) -> dict:
    parts=1
    while parts<=max_parts:
        coeffs=[bernstein_coeffs(poly,sp.Rational(i,parts),sp.Rational(i+1,parts)) for i in range(parts)]
        minimum=min(v for row in coeffs for v in row)
        if minimum>0:
            return {'parts':parts,'degree':int(sp.degree(poly,q)),'minimum':str(minimum),'coefficients':[[str(v) for v in row] for row in coeffs]}
        parts*=2
    raise ValueError('No positive Bernstein certificate found within subdivision limit')

def construct_pattern(signs: Sequence[int],inverse: sp.Matrix|None=None,parts: int=8) -> dict:
    """The epsilon bound proves positivity and (log f)'' <= -4 globally."""
    if not signs or any(s not in (-1,1) for s in signs): raise ValueError('signs must be a nonempty sequence of -1/+1')
    k=len(signs); M=moment_matrix(k)
    c=(inverse if inverse is not None else M.inv())*sp.Matrix([1,*signs])
    h=sp.expand(a*sum(c[i]*u**i for i in range(k+1)))
    H0=bernstein_bound(h,parts); H2=bernstein_bound(sp.diff(h,q,2),parts)
    eps=sp.Rational(1,max(1,int(sp.ceiling(2*H0+H2/2))))
    assert eps*H0<=sp.Rational(1,2) and eps*H2<=2
    assert M*c==sp.Matrix([1,*signs])
    f=sp.expand(b*(1+eps*h))
    assert integrate_poly(f)==1 and integrate_poly(q*f)==sp.Rational(1,2)+eps/2
    return {'K':k,'signs':list(signs),'c':c,'h':h,'f':f,'epsilon':eps,'H0_bound':H0,'H2_bound':H2,'TV_bound':eps*H0/2,
            'increments':[eps*sp.Rational(comb(2*j-1,j),4**j)*signs[j-1] for j in range(1,k+1)]}

def adaptive_positive_certificate(poly: sp.Expr) -> dict:
    """A compact dyadic Bernstein certificate, with exact interval coverage."""
    rows=[]
    def visit(left,right,depth=0):
        if depth>20: raise ValueError('Subdivision limit reached')
        cs=bernstein_coeffs(poly,left,right)
        if min(cs)>0:
            rows.append({'left':str(left),'right':str(right),'minimum':str(min(cs)),
                         'coefficients':[str(v) for v in cs]})
        else:
            mid=(left+right)/2;visit(left,mid,depth+1);visit(mid,right,depth+1)
    visit(sp.Rational(0),sp.Rational(1))
    return {'polynomial':str(poly),'degree':int(sp.degree(poly,q)),'intervals':rows}
