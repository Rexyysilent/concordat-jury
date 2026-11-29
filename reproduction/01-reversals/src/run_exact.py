from __future__ import annotations
import csv,json,itertools,time,sys,platform,argparse
from pathlib import Path
import sympy as sp
from exact_core import *
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
p=argparse.ArgumentParser();p.add_argument('--max-k',type=int,default=8);p.add_argument('--only-k',type=int,default=None);args=p.parse_args()
start=time.perf_counter();f=explicit_f
assert integrate_poly(f)==1
assert sp.expand(f-sp.Rational(3,2)*q**2*(1-q)*(42*q**2-63*q+29))==0
mean=integrate_poly(q*f);var=integrate_poly(q*q*f)-mean**2;rho=sp.factor(var/(mean*(1-mean)))
if args.only_k is None:
    curvature=sp.cancel((sp.diff(f,q)**2-f*sp.diff(f,q,2)-sp.Rational(1,8)*f*f)/(sp.Rational(9,4)*q*q))
    cert=positive_certificate(curvature)
    with open(OUT/'curvature_adaptive_certificate.json','w') as fh:json.dump(adaptive_positive_certificate(curvature),fh,indent=2)
    assert sp.Poly(curvature,q).count_roots(0,1)==0
    with open(OUT/'curvature_certificate.json','w') as fh:
        json.dump({'interpretation':"Certifies -(log f)'' >= 1/8 on (0,1)",'polynomial':str(curvature),
                   'power_coefficients_ascending':[str(sp.Poly(curvature,q).nth(j)) for j in range(sp.degree(curvature,q)+1)],**cert},fh,indent=2)
    checks=[]
    for n in list(range(1,102,2))+[201,501]:
        assert exact_accuracy(f,n)==closed_accuracy(n); checks.append(n)
    end=sp.integrate(f,(q,sp.Rational(1,2),1));N=sp.Symbol('n')
    Ac=(67*N**3+819*N**2+2981*N+3189)/(128*(N+2)*(N+4)*(N+6));cross=sp.factor(Ac-mean)
    first_below=next(n for n in range(1,1001,2) if closed_accuracy(n)<mean)
    with open(OUT/'exact_curve.csv','w',newline='') as fh:
        w=csv.DictWriter(fh,fieldnames=['n','accuracy_exact','accuracy','difference_from_single']);w.writeheader()
        for n in range(1,1002,2):
            A=closed_accuracy(n);w.writerow(dict(n=n,accuracy_exact=str(A),accuracy=float(A),difference_from_single=float(A-mean)))
    summary={'density':str(f),'mean':str(mean),'variance':str(var),'rho':str(rho),'limit':str(end),'peak_n':5,
             'peak_accuracy':str(closed_accuracy(5)),'peak_to_limit_drop':str(closed_accuracy(5)-end),
             'limit_below_single':str(mean-end),'difference_from_single_formula':str(cross),'first_odd_budget_below_single':first_below,
             'exact_integration_budgets':checks,'curvature_certificate_parts':cert['parts'],'curvature_certificate_degree':cert['degree'],
             'curvature_certificate_minimum':cert['minimum'],'beta_control_alpha':str(mean*(mean*(1-mean)/var-1)),
             'beta_control_beta':str((1-mean)*(mean*(1-mean)/var-1)),'python':sys.version,'sympy':sp.__version__,'platform':platform.platform()}
    with open(OUT/'exact_summary.json','w') as fh:json.dump(summary,fh,indent=2)
    print(json.dumps(summary,indent=2),flush=True)
for K in ([args.only_k] if args.only_k else range(1,args.max_k+1)):
    records=[]; long=[];inv=moment_matrix(K).inv()
    patterns=list(itertools.product([-1,1],repeat=K)) if K<=6 else [tuple((-1)**j for j in range(K))]
    for signs in patterns:
        res=construct_pattern(signs,inv,parts=8)
        # Independent direct polynomial integration, not just M*c.
        for j in range(K+1):
            observed=integrate_poly((2*q-1)*(4*q*(1-q))**j*res['f'])
            assert observed==res['epsilon']*([1,*signs][j])
        record={'K':K,'signs':''.join('+' if s>0 else '-' for s in signs),'epsilon_exact':str(res['epsilon']),
                'epsilon':float(res['epsilon']),'H0_bound':str(res['H0_bound']),'H2_bound':str(res['H2_bound']),
                'TV_bound':float(res['TV_bound']),'degree':int(sp.degree(res['f'],q)),
                'sign_changes':sum(signs[j]!=signs[j-1] for j in range(1,K)),
                'min_abs_increment':min(float(abs(d)) for d in res['increments']),'verification':'exact_pass'}
        records.append(record)
        if tuple(signs)==tuple((-1)**j for j in range(K)):
            long.append({**record,'coefficients_P':[str(c) for c in res['c']],
                         'density_coefficients_ascending':[str(sp.Poly(res['f'],q).nth(j)) for j in range(sp.degree(res['f'],q)+1)],
                         'increments_exact':[str(d) for d in res['increments']]})
    with open(OUT/f'patterns_K{K}.json','w') as fh:json.dump({'records':records,'alternating':long},fh,indent=2)
    print(f'K={K}: verified {len(patterns)} patterns in {time.perf_counter()-start:.2f}s total',flush=True)
print('EXACT_DONE',time.perf_counter()-start,flush=True)

# Build a compact aggregate index of the available pattern certificates.
all_records=[]
for path in sorted(OUT.glob('patterns_K*.json')):
    all_records.extend(json.load(open(path))['records'])
if all_records:
    with open(OUT/'pattern_certificates.csv','w',newline='') as fh:
        writer=csv.DictWriter(fh,fieldnames=list(all_records[0]));writer.writeheader();writer.writerows(all_records)
    if (OUT/'exact_summary.json').exists():
        metadata=json.load(open(OUT/'exact_summary.json'));metadata['patterns_verified']=len(all_records)
        with open(OUT/'exact_summary.json','w') as fh:json.dump(metadata,fh,indent=2)
