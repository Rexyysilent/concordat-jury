"""Generate all manuscript figures from reproducible results."""
from pathlib import Path
import csv,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.special import betainc
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.stats import binom
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'figures';OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.titlesize':10,'axes.labelsize':9,'legend.fontsize':8,'xtick.labelsize':8,'ytick.labelsize':8,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.2,'grid.linewidth':.5,'pdf.fonttype':42,'savefig.dpi':200})
blue='#2166ac';orange='#d6604d';green='#16806a';gray='#5b6470'
def save(fig,name):
    for ext in ['pdf','png']:fig.savefig(OUT/f'{name}.{ext}',bbox_inches='tight')
    plt.close(fig)
def thresholds():
    d=np.genfromtxt(ROOT/'results/threshold_numerics.csv',delimiter=',',names=True,dtype=None,encoding='utf8')[:-1]
    n=np.array([float(r['n']) for r in d]);mu=np.array([r['mu'] for r in d]);lim=.5787879623064826
    fig,ax=plt.subplots(1,2,figsize=(7.2,2.65),layout='constrained')
    ax[0].plot(n,100*mu,'o-',ms=3.5,color=blue,label='Finite-budget numerical optima')
    ax[0].axhline(100*lim,color=orange,ls='--',label='Certified limiting threshold')
    ax[0].set(xscale='log',xlabel='Odd vote budget n',ylabel='Threshold accuracy (%)',title='(a) Strictly increasing thresholds');ax[0].legend(loc='lower right')
    ax[1].plot(n,(n+2)*(lim-mu),'o-',ms=3.5,color=green)
    ax[1].axhline(.3525793491722791,color=orange,ls='--',label='Stationary-candidate coefficient')
    ax[1].set(xscale='log',xlabel='Odd vote budget n',ylabel=r'$(n+2)(\mu_\infty^*-\mu_n^*)$',title='(b) First-order convergence');ax[1].legend(loc='lower right');save(fig,'thresholds')
def reversal():
    a=.359;mean=lambda s:a+1/s-(1-a)/np.expm1(s*(1-a));s=brentq(lambda s:mean(s)-.525,1,10)
    f=lambda q:s*np.exp(-s*(q-a))/(-np.expm1(-s*(1-a)))
    ns=np.unique(np.r_[1,3,5,7,9,11,np.arange(13,101,4),np.arange(101,502,20)])
    acc=np.array([quad(lambda q:betainc((n+1)/2,(n+1)/2,q)*f(q),a,1,points=[.5],epsabs=1e-12)[0] for n in ns]);tail=np.expm1(s/2)/np.expm1(s*(1-a))
    fig,ax=plt.subplots(1,2,figsize=(7.2,2.65),layout='constrained');q=np.linspace(a,1,700)
    ax[0].plot(q,f(q),color=blue);ax[0].fill_between(q,f(q),where=q<.5,color=orange,alpha=.25);ax[0].axvline(.5,color=gray,ls=':')
    ax[0].set(xlim=(0,1),ylim=(0,6),xlabel='Question success probability q',ylabel='Density',title='(a) One log-concave population')
    ax[1].plot(ns,100*acc,color=blue);ax[1].scatter([1,5],100*acc[[0,2]],color=blue,s=20);ax[1].axhline(100*tail,color=orange,ls='--')
    ax[1].text(9,53.1,'5 votes: 52.667%',fontsize=8);ax[1].text(140,100*tail+.45,'Limit: 45.409%',color=orange,fontsize=8)
    ax[1].set(xscale='log',xlabel='Odd vote budget n',ylabel='Majority accuracy (%)',title='(b) Improvement followed by loss',ylim=(44.5,54));save(fig,'reversal')
def rl_interaction():
    d=np.genfromtxt(ROOT/'results/extended_counts.csv',delimiter=',',names=True);k=d['k'];sel=k>=3
    fig,ax=plt.subplots(1,2,figsize=(7.2,2.8),layout='constrained')
    for field,color,label in [('base_binary',blue,'Base checkpoint'),('rl_binary',orange,'SimpleRL checkpoint')]:ax[0].plot(k,100*d[field],color=color,label=label)
    ax[0].set(xscale='log',xlabel='Odd vote budget k',ylabel='Binary-majority accuracy (%)',title='(a) Checkpoint accuracy');ax[0].legend(loc='center right')
    for prefix,alpha,label in [('simultaneous',.12,'95% simultaneous band'),('point',.22,'95% pointwise intervals')]:ax[1].fill_between(k[sel],100*d[prefix+'_low'][sel],100*d[prefix+'_high'][sel],color=blue,alpha=alpha,label=label)
    ax[1].plot(k[sel],100*d['binary_interaction'][sel],color=blue);ax[1].axhline(0,color=gray,ls='--')
    ax[1].set(xscale='log',xlabel='Odd vote budget k',ylabel='RL voting interaction (pp)',title='(b) Additional gain from voting');ax[1].legend(loc='lower left');save(fig,'rl_interaction')
def r5(q,t,s3,s4):
    w=1-q;return 10*q*q*w**3*(1-1.5*t+.5*s3)+q*w**4*(1-6*t+3*t*t+8*s3-6*s4)
def collision_bounds():
    q=.4;ts=np.linspace(.025,.99999,800);lo=[];hi=[];b5=binom.sf(2,5,q)
    for t in ts:
        ell=int(np.ceil(1/t));a=(1+np.sqrt((ell*t-1)/(ell-1)))/ell;b=(1-np.sqrt((ell-1)*(ell*t-1)))/ell
        lo.append(b5+r5(q,t,(ell-1)*a**3+b**3,(ell-1)*a**4+b**4));hi.append(b5+r5(q,t,t**1.5,t*t))
    fig,ax=plt.subplots(1,2,figsize=(7.2,2.8),layout='constrained')
    ax[0].fill_between(ts,100*np.array(lo),100*np.array(hi),color=blue,alpha=.18);ax[0].plot(ts,100*np.array(lo),color=blue,label='Sharp lower bound');ax[0].plot(ts,100*np.array(hi),color=orange,label='Sharp upper supremum');ax[0].axhline(100*q,color=gray,ls=':',label='One-call accuracy')
    ax[0].set(xlabel=r'Wrong-label collision $s_2$',ylabel='Five-vote plurality accuracy (%)',title='(a) q = 0.40; unlimited alphabet');ax[0].legend(loc='upper right')
    x=np.array([0,1]);ax[1].plot(x,[42.4,42.4],'o-',color=blue,label='3 votes');ax[1].plot(x,[44.704,45.664],'o-',color=green,label='5 votes')
    ax[1].set_xticks(x,['Wrong masses\n(1/2, 1/2, 0)','Wrong masses\n(2/3, 1/6, 1/6)']);ax[1].set(xlim=(-.3,1.3),ylabel='Plurality accuracy (%)',ylim=(41.5,47),title='(b) Same q and same collision');ax[1].legend(loc='upper left');ax[1].text(.5,41.65,r'$q=0.4,\quad s_2=0.5$',ha='center',fontsize=8);save(fig,'collision_bounds')
def plurality_validation():
    with (ROOT/'results/ding_plurality_aggregates.csv').open() as f:rows=[r for r in csv.DictReader(f) if r['sample']=='all_pools' and r['weighting']=='recorded_pool_equal_weight']
    s=json.loads((ROOT/'results/ding_plurality_summary.json').read_text())['whole_dataset_pool_equal_weight']
    fig,ax=plt.subplots(1,2,figsize=(7.2,3.25),layout='constrained',gridspec_kw={'width_ratios':[1,1.55]});x=np.array([0,1]);w=.31
    ax[0].bar(x-w/2,[100*(s['B3']-s['q']),100*(s['B5']-s['q'])],w,color=orange,label='Binary majority');ax[0].bar(x+w/2,[100*(s['P3']-s['q']),100*(s['P5']-s['q'])],w,color=green,label='Answer plurality');ax[0].axhline(0,color=gray)
    ax[0].set_xticks(x,['3 votes','5 votes']);ax[0].set(ylabel='Gain over one call (pp)',title='(a) All 5,300 recorded pools',ylim=(-1,3.2));ax[0].legend(loc='upper left')
    labels=[]
    for r in rows:
        model={'gpt-4.1':'4.1','gpt-4.1-mini':'mini','gpt-4.1-nano':'nano'}[r['model']];prompt='CoT' if r['prompt']=='chain_of_thought' else 'zero';bench='AIME' if r['benchmark']=='aime' else 'GPQA';labels.append(f'{bench} / {model} / {prompt}')
    y=np.arange(len(rows));ax[1].scatter([100*float(r['P3_minus_q']) for r in rows],y-.1,color=blue,s=20,label='3 votes');ax[1].scatter([100*float(r['P5_minus_q']) for r in rows],y+.1,color=green,s=20,label='5 votes');ax[1].set_yticks(y,labels);ax[1].invert_yaxis();ax[1].axvline(0,color=gray);ax[1].set(xlabel='Plurality gain over one call (pp)',title='(b) Descriptive cell results');ax[1].legend(loc='lower right');save(fig,'plurality_validation')
if __name__=='__main__':
    thresholds();reversal();rl_interaction();collision_bounds();plurality_validation();print('Saved five PDF/PNG figure pairs to',OUT)
