"""Compare out-of-fold allocations at equal seven-vote budgets. Post hoc."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

def allocation(scores, fraction):
    budget = len(scores) * fraction
    cutoff = np.sort(scores)[::-1][int(np.ceil(budget))-1]
    above, ties = scores > cutoff, scores == cutoff
    return above.astype(float) + ties * ((budget-above.sum()) / ties.sum())

def main(source):
    d=pd.read_csv(source)
    for fraction in [.10,.25,.50,.75]:
        used={}
        for col in ['pred_q','pred_qt']:
            a=d.groupby(['seed','benchmark','fold'])[col].transform(lambda s: allocation(s.to_numpy(),fraction))
            assert abs(a.mean()-fraction) < 1e-10
            used[col]=a*d.heldout_gain
        diff=used['pred_qt']-used['pred_q']
        s=d.assign(delta=diff).groupby(['benchmark','case_id']).delta.agg(['sum','count'])
        rng=np.random.default_rng(604197)
        numer=np.zeros(5000); denom=np.zeros(5000)
        for _,t in s.groupby(level=0):
            ids=rng.integers(len(t),size=(5000,len(t)))
            numer+=t['sum'].to_numpy()[ids].sum(1); denom+=t['count'].to_numpy()[ids].sum(1)
        ci=100*np.quantile(numer/denom,[.025,.975])
        print(f"{100*fraction:.0f},{1+6*fraction:.2f},{100*used['pred_q'].mean():.5f},{100*used['pred_qt'].mean():.5f},{100*diff.mean():.5f},{ci[0]:.5f},{ci[1]:.5f}")
if __name__=='__main__':
    print('percent_seven,mean_scored_calls,q_gain_pp,qt_gain_pp,difference_pp,conditional_low,conditional_high')
    main(Path(sys.argv[1]))
