"""Independent certificate checker using Python's rational arithmetic only.
No SymPy, NumPy, or SciPy dependency. Fails loudly on any mismatch.
"""
from fractions import Fraction as F
from math import comb, factorial
from pathlib import Path
import json,glob
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results'

def add(a,b):
    out=[F(0)]*max(len(a),len(b))
    for i,x in enumerate(a):out[i]+=x
    for i,x in enumerate(b):out[i]+=x
    return out

def scale(a,k):return [k*x for x in a]
def mul(a,b):
    out=[F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):out[i+j]+=x*y
    return out

def deriv(a):return [i*a[i] for i in range(1,len(a))]
def integrate(a):return sum((x/F(i+1) for i,x in enumerate(a)),F(0))
def bernstein(poly,left,right):
    deg=len(poly)-1
    d=[sum((poly[j]*comb(j,i)*left**(j-i)*(right-left)**i for j in range(i,deg+1)),F(0)) for i in range(deg+1)]
    return [sum((d[i]*F(comb(k,i),comb(deg,i)) for i in range(k+1)),F(0)) for k in range(deg+1)]

f=list(map(F,[0,0,F(87,2),-138,F(315,2),-63]))
assert integrate(f)==1
assert integrate(mul(f,[0,1]))==F(21,40)
# Compute curvature certificate polynomial independently from the density.
N=add(add(mul(deriv(f),deriv(f)),scale(mul(f,deriv(deriv(f))),-1)),scale(mul(f,f),F(-1,8)))
assert N[:2]==[0,0]
poly=scale(N[2:],F(4,9))
cert=json.load(open(OUT/'curvature_certificate.json'))
assert poly==list(map(F,cert['power_coefficients_ascending']))
parts=cert['parts'];all_coeff=[]
for i,saved in enumerate(cert['coefficients']):
    actual=bernstein(poly,F(i,parts),F(i+1,parts))
    assert actual==list(map(F,saved)) and min(actual)>0
    all_coeff.extend(actual)
assert min(all_coeff)==F(cert['minimum'])
# Verify the compact adaptive certificate and its complete interval coverage.
adaptive=json.load(open(OUT/'curvature_adaptive_certificate.json'));previous=F(0);adaptive_count=0
for row in adaptive['intervals']:
    left,right=F(row['left']),F(row['right']);assert left==previous and right>left
    actual=bernstein(poly,left,right)
    assert actual==list(map(F,row['coefficients'])) and min(actual)==F(row['minimum']) and min(actual)>0
    previous=right;adaptive_count+=len(actual)
assert previous==1
# Verify exact accuracy at all 53 archived integration budgets.
meta=json.load(open(OUT/'exact_summary.json'))
for n in meta['exact_integration_budgets']:
    A=F(0)
    for power,coeff in enumerate(f):
        for k in range(n//2+1,n+1):
            A+=coeff*comb(n,k)*F(factorial(k+power)*factorial(n-k),factorial(n+power+1))
    target=F(67*n**3+819*n*n+2981*n+3189,128*(n+2)*(n+4)*(n+6))
    assert A==target
# Verify archived alternating construction densities and every requested moment.
patterns=0;moment_checks=0
for path in sorted(OUT.glob('patterns_K*.json')):
    for obj in json.load(open(path))['alternating']:
        ff=list(map(F,obj['density_coefficients_ascending'])); eps=F(obj['epsilon_exact'])
        assert integrate(ff)==1
        weight=[F(-1),F(2)]
        for j in range(obj['K']+1):
            desired=1 if j==0 else (1 if obj['signs'][j-1]=='+' else -1)
            assert integrate(mul(ff,weight))==eps*desired
            weight=mul(weight,[0,4,-4]);moment_checks+=1
        patterns+=1
result={'status':'PASS','arithmetic':'stdlib fractions.Fraction; no numerical tolerance',
        'curvature_bernstein_coefficients_verified':len(all_coeff),
        'accuracy_budgets_verified':len(meta['exact_integration_budgets']),
        'adaptive_bernstein_coefficients_verified':adaptive_count,
        'alternating_densities_verified':patterns,'alternating_moments_verified':moment_checks}
with open(OUT/'independent_verification.json','w') as fh:json.dump(result,fh,indent=2)
print(json.dumps(result,indent=2))
