"""Exact rational robustness grid; no floating point decides validity."""
from __future__ import annotations
import csv,json,time
from pathlib import Path
import sympy as sp
from exact_core import *
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results';start=time.perf_counter();rows=[]
for ii in range(101):
    lam=sp.Rational(500+ii,100)
    for eps in map(sp.Rational,['1/4','1/2','3/4','1']):
        f=sp.expand(b*(1+eps*a*(1-lam*q*(1-q))))
        assert integrate_poly(f)==1
        # For this grid lambda <=6 and epsilon<=1 imply 1+epsilon*h>0 in (0,1).
        N=sp.Poly(sp.diff(f,q)**2-f*sp.diff(f,q,2),q)
        # Remove boundary roots before counting roots on the closed unit interval.
        while N.eval(0)==0: N=sp.div(N,sp.Poly(q,q))[0]
        while N.eval(1)==0: N=sp.div(N,sp.Poly(q-1,q))[0]
        roots=int(N.count_roots(0,1)); certified=roots==0 and N.eval(sp.Rational(1,2))>0
        witness=''
        if not certified:
            for denominator in [64,256,1024]:
                for numerator in range(1,denominator):
                    point=sp.Rational(numerator,denominator)
                    if N.eval(point)<0:
                        witness=str(point);break
                if witness: break
            assert witness, 'Unclassified grid point; do not count as a violation.'
        mean=sp.Rational(1,2)+eps*(7-lam)/70
        limit=sp.Rational(1,2)+eps*(6-lam)/32
        # Finite peak is within the first 10 odd budgets for lambda in [5,6].
        vals=[exact_accuracy(f,n) for n in range(1,22,2)]
        peak=max(vals);peak_n=2*vals.index(peak)+1
        late=lam<6 and limit<mean
        rows.append({'lambda_exact':str(lam),'epsilon_exact':str(eps),'lambda':float(lam),'epsilon':float(eps),
                     'strict_log_concavity_certified':int(bool(certified)),'interior_curvature_roots':roots,'negative_curvature_numerator_witness':witness,
                     'initial_accuracy':float(mean),'limit_accuracy':float(limit),'peak_n_first':peak_n,
                     'peak_accuracy':float(peak),'peak_to_limit_drop':float(peak-limit),
                     'early_improvement_late_below_single':int(bool(late))})
with open(OUT/'robustness_grid.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
valid=[r for r in rows if r['strict_log_concavity_certified']]
late=[r for r in valid if r['early_improvement_late_below_single']]
summary={'grid_size':len(rows),'strict_log_concavity_certified':len(valid),
         'certified_early_improvement_late_below_single':len(late),
         'certified_violations_with_rational_witness':sum(bool(r['negative_curvature_numerator_witness']) for r in rows),
         'largest_drop_among_early_rise_late_below_single':max(late,key=lambda r:r['peak_to_limit_drop']),
         'largest_peak_to_limit_drop_among_certified_grid_points':max(valid,key=lambda r:r['peak_to_limit_drop']),
         'elapsed_seconds':time.perf_counter()-start}
with open(OUT/'grid_summary.json','w') as fh:json.dump(summary,fh,indent=2)
print(json.dumps(summary,indent=2))
