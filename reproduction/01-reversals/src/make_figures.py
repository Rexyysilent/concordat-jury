"""Static figures for the research paper. Each figure has a separate canvas.
No manual colors or plotting styles; exact and stochastic quantities are labelled.
"""
from pathlib import Path
from fractions import Fraction
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import beta
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'figures';OUT.mkdir(exist_ok=True)
D=ROOT/'results'; curve=pd.read_csv(D/'exact_curve.csv')
mc=pd.read_csv(D/'simulation_summary.csv');rep=pd.read_csv(D/'replication_summary.csv')

def finish(fig,name):
    fig.tight_layout()
    fig.savefig(OUT/f'{name}.pdf',bbox_inches='tight')
    fig.savefig(OUT/f'{name}.png',dpi=180,bbox_inches='tight')
    plt.close(fig)

fig=plt.figure(figsize=(7.0,4.1));ax=fig.add_subplot(111)
cc=curve[curve.n<=501]
ax.plot(cc.n,100*cc.accuracy,label='Exact expectation',linewidth=1.8)
ax.errorbar(mc.n,100*mc.accuracy,yerr=196*mc.mc_standard_error,fmt='o',markersize=4,capsize=2,label='Primary simulation: 1,000,000 tasks')
ax.axhline(52.5,linestyle=':',linewidth=1,label='Single-call baseline')
ax.axhline(100*67/128,linestyle='--',linewidth=1,label='Infinite-budget limit')
ax.set_xscale('log');ax.set_xticks([1,5,21,101,501],[1,5,21,101,501])
ax.set_xlabel('Number of votes (odd budgets; logarithmic axis)');ax.set_ylabel('Accuracy (%)')
ax.set_title('A five-call optimum, followed by a decline',fontsize=12)
ax.legend(fontsize=8,loc='upper right');ax.set_ylim(52.2,53.25)
finish(fig,'exact_and_monte_carlo')

fig=plt.figure(figsize=(7.0,3.6));ax=fig.add_subplot(111)
x=np.linspace(0,1,1001)
f=1.5*x*x*(1-x)*(42*x*x-63*x+29)
ax.plot(x,f,label='Polynomial counterexample',linewidth=1.8)
ax.plot(x,beta.pdf(x,168/79,152/79),linestyle='--',label='Moment-matched Beta control',linewidth=1.8)
ax.axvline(.5,linestyle=':',linewidth=1)
ax.set(xlabel='Per-task success probability q',ylabel='Probability density',xlim=(0,1),ylim=(0,1.85))
ax.set_title('Both densities are strictly log-concave',fontsize=12);ax.legend(fontsize=9)
finish(fig,'matched_densities')

fig=plt.figure(figsize=(7.0,3.6));ax=fig.add_subplot(111)
ctrl=pd.read_csv(D/'matched_beta_curve.csv').query('n<=501')
ax.plot(ctrl.n,100*ctrl.counterexample,label='Polynomial counterexample',linewidth=1.8)
ax.plot(ctrl.n,100*ctrl.beta_control,label='Moment-matched Beta control',linestyle='--',linewidth=1.8)
ax.set_xscale('log');ax.set_xticks([1,5,21,101,501],[1,5,21,101,501])
ax.set_xlabel('Number of votes (odd budgets; logarithmic axis)');ax.set_ylabel('Accuracy (%)')
ax.set_title('Same single-call accuracy and correlation; different trends',fontsize=12)
ax.legend(fontsize=9);ax.set_ylim(52.2,54.6)
finish(fig,'matched_voting_curves')

obj=json.load(open(D/'patterns_K6.json'))['alternating'][0]
eps=Fraction(obj['epsilon_exact']);inc=list(map(Fraction,obj['increments_exact']))
scaled=[Fraction(1,2)]
for d in inc:scaled.append(scaled[-1]+d/eps)
fig=plt.figure(figsize=(7.0,3.5));ax=fig.add_subplot(111)
ns=list(range(1,2*len(inc)+2,2))
ax.plot(ns,list(map(float,scaled)),marker='o',linewidth=1.5)
ax.set_xticks(ns);ax.set_xlabel('Number of votes');ax.set_ylabel(r'Scaled deviation $(A_n-1/2)/\varepsilon$')
ax.set_title(r'Six prescribed increment signs: $+,-,+,-,+,-$',fontsize=12)
ax.text(.98,.03,rf'$\varepsilon={float(eps):.3g}$; unscaled effects are tiny',transform=ax.transAxes,ha='right',va='bottom',fontsize=9)
finish(fig,'six_sign_pattern')
print('Created four separate research figures (PDF and PNG).')
