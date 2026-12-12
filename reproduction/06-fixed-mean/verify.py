"""Verify all intervals in targets.txt using Python 3.10+ standard library only.
All comparisons use integers. See the accompanying note for the analytic bounds.
"""
from fractions import Fraction
from math import comb
from pathlib import Path

D = 10**12                 # unit used for means, thresholds, and losses
G = 10**16                 # k grid
R = 10**26                 # returned probabilities
def ceildiv(x,y):
    return -((-x)//y)

def units(s,scale):
    f = Fraction(s)*scale
    if f.denominator != 1:
        raise ValueError(s)
    return f.numerator

def moments(k,n,S):
    # J_j = integral x^j exp((k/G)(x-1)) dx on [0,1].
    # The arrays enclose S J_j. For k/G >= -11, J_N <= e^11 < 3^11.
    if not -11*G <= k <= 51*G:
        raise ValueError("k outside range")
    N = n + 70 + 4*ceildiv(abs(k),G)
    l,u = 0,3**11*S
    L,H = [0]*(n+1),[0]*(n+1)
    for j in range(N-1,-1,-1):
        p,q = (u,l) if k>=0 else (l,u)
        den = (j+1)*G
        l = (S*G-k*p)//den
        u = ceildiv(S*G-k*q,den)
        if j<=n:
            L[j],H[j] = l,u
    if L[0]<=0:
        raise ArithmeticError("moment precision")
    return L,H

def bracket(t):
    # Locate M(k)=t/D, where M=J1/J0. Return grid indices below, above.
    def sign(k):
        L,H = moments(k,1,10**55)
        if D*H[1] < t*L[0]: return -1
        if D*L[1] > t*H[0]: return 1
        raise ArithmeticError("boundary precision")
    a,b = -11*G,51*G
    if sign(a)!=-1 or sign(b)!=1: raise ValueError("no bracket")
    while b-a>1:
        c=(a+b)//2
        if sign(c)<0: a=c
        else: b=c
    return a,b

def large_budget(n,k,dl,du,S):
    # Z ~ Beta(a,a). Average the exponential survival function above Z/d.
    # First extend the formula past Z=d, then bound the clipping correction.
    if not 0 <= k <= 2*G or not S//2 <= dl <= du <= S:
        raise ArithmeticError("large-budget domain")
    a=(n+1)//2
    def series(beta):
        # S times sum_{j>=1} k^(j-1) E[Y^j] / j!, Y=Z/d or 1.
        l,u=(S*S//(2*du),ceildiv(S*S,2*dl)) if beta else (S,S)
        lo,hi=l,u
        for j in range(1,64):
            num,den=k,G*(j+1)
            if beta:
                num*=S*(a+j)
                den*=2*a+j
                l=l*num//(den*du)
                u=ceildiv(u*num,den*dl)
            else:
                l=l*num//den
                u=ceildiv(u*num,den)
            lo+=l
            hi+=u
        # From term 64 onward every ratio is below 1/2.
        return lo,hi+u
    al,au=series(False)
    bl,bu=series(True)
    # P(Z>d) <= [4d(1-d)]^floor(n/2). Round every product up.
    base=ceildiv(4*dl*(S-dl),S)
    power=S
    exponent=n//2
    while exponent:
        if exponent%2:
            power=ceildiv(power*base,S)
        base=ceildiv(base*base,S)
        exponent//=2
    return R-ceildiv(R*bu,al),R-R*bl//au+ceildiv(81*R*power,S)

def enclose(n,h,k):
    # Enclose R F(k) on the feasible domain, h/D=1-mean.
    S=10**(50+(2*n)//3) if n<501 else 10**55
    L,H=moments(k,max(1,n) if n<501 else 1,S)
    dl = (S*h*L[0])//(D*H[1])
    du = ceildiv(S*h*H[0],D*L[1])
    if not S//2 <= dl <= du <= S:
        raise ArithmeticError(("width",n,h,k))
    if n>=501:
        return large_budget(n,k,dl,du,S)
    if n==0:
        # t = 1-1/(2d), integral over [1-t,1] equals t J_0(kt).
        tl,tu=S-ceildiv(S*S,2*dl),S-S*S//(2*du)
        a,b=sorted((tl*k,tu*k))
        # J_0 decreases. Round outward on the k grid.
        lj=moments(ceildiv(b,S),0,S)[0][0]
        uj=moments(a//S,0,S)[1][0]
        return R*tl*lj//(S*H[0]),ceildiv(R*tu*uj,S*L[0])
    m=n//2
    # Power coefficients of B_n, from its derivative.
    C=n*comb(n-1,m)
    l=u=0
    for j in range(n,0,-1):
        if j>m:
            i=j-m-1
            c,rem=divmod(C*comb(m,i),j)
            if rem: raise ArithmeticError("coefficient")
            if i%2: l,u=l-c*H[j],u-c*L[j]
            else:   l,u=l+c*L[j],u+c*H[j]
        # Interval Horner multiplication by d.
        l=l*(dl if l>=0 else du)//S
        u=ceildiv(u*(du if u>=0 else dl),S)
    if l<0 or u<l: raise ArithmeticError("probability precision")
    return R*l//H[0],ceildiv(R*u,L[0])

def prove(n,m,v,k):
    # For thresholds, prove feasibility below and strict improvement above.
    # For a fixed mean, bound max(F - h/D) from both sides.
    T=m=='T'
    h=D-(v-1 if T else units(m,D))
    lower=(h+(0 if T else v-100))*(R//D)
    if enclose(n,h,k)[0]<=lower: raise ArithmeticError("lower witness failed")
    if T: h=D-v-1
    upper=(h+(0 if T else v+100))*(R//D)
    a,b=bracket(h)[1],bracket(2*h)[0]
    if n>=501:
        # A finite tie or loss above half requires k>0 and a loss at infinity.
        if not T or not a<0<2*G<b: raise ArithmeticError("split")
        return cover(n,h,0,2*G,upper)+cover(0,h,2*G,b,upper)
    return cover(n,h,a,b,upper)

def cover(n,h,a,b,upper):
    if a>=b: raise ArithmeticError("domain")
    fa,fb=enclose(n,h,a)[1],enclose(n,h,b)[1]
    # Each omitted end has length <= 1/G. Lipschitz constant 2.
    if max(fa,fb)+2*(R//G)>=upper: raise ArithmeticError("boundary")
    todo=[(a,b,fa,fb)]
    leaves=0
    while todo:
        x,y,fx,fy=todo.pop()
        if 8*G*G*(upper-max(fx,fy)) > 7*R*(y-x)**2:
            leaves+=1
            continue
        z=(x+y)//2
        if z==x: raise ArithmeticError("unresolved")
        fz=enclose(n,h,z)[1]
        if fz>=upper: raise ArithmeticError(("upper test",z,fz,upper))
        todo.extend([(x,z,fx,fz),(z,y,fz,fy)])
    return leaves

if __name__=='__main__':
    seen=set()
    count=0
    for line in Path(__file__).with_name("targets.txt").read_text().splitlines():
        if not line or line.startswith('#'): continue
        n,m,value,witness=line.split()
        n=int(n)
        if (n,m) in seen: raise ValueError("duplicate")
        seen.add((n,m))
        leaves=prove(n,m,units(value,D),units(witness,G))
        count+=leaves
        print(n or "inf",m,value,"OK",leaves,flush=True)
    rows="0.51 0.525 0.54 0.56 0.58 0.6 0.7 0.8 0.9".split()
    expected={(n,m) for n in (3,5,11,21,0) for m in rows}
    expected.update((n,'T') for n in (3,5,7,11,21,31,51,101,301,501,1001,3001,10001,0))
    if seen!=expected: raise ValueError("check table coverage")
    print("Verified",len(seen),"intervals with",count,"accepted subintervals.")
    # One population with opposite outcomes, page 3.
    for n,center in [(3,'0.54033065'),(5,'0.53740466')]:
        l,u=enclose(n,units('0.46',D),units('0.9616319546',G))
        c=units(center,R)
        if not c-R//(2*10**8)<R-u<=R-l<c+R//(2*10**8):
            raise ArithmeticError("worked example")
        print("Worked example at mean 0.54, budget",n,"accuracy",center,"OK")
