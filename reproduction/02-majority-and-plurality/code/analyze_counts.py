"""Exact finite-pool audit; no model inference is performed."""
from pathlib import Path
import csv, json, hashlib
import numpy as np
from scipy.stats import hypergeom, binom
ROOT=Path(__file__).resolve().parents[1]
def run():
    raw=ROOT/'data/rl/counts.csv'
    arr=np.genfromtxt(raw,delimiter=',',names=True)
    counts=np.column_stack([arr['base_correct'],arr['simplerl_correct']]).astype(int)
    M=len(counts); N=128
    assert counts.shape==(500,2) and tuple(counts.sum(axis=0))==(39291,49877)
    ks=np.arange(1,N,2)
    B=hypergeom.sf(ks[None,:,None]//2,N,counts[:,None,:],ks[None,:,None])
    U=hypergeom.sf(1,N,counts[:,None,:],ks[None,:,None])+hypergeom.pmf(1,N,counts[:,None,:],ks[None,:,None])/ks[None,:,None]
    one=counts/N; gap=B[:,:,1]-B[:,:,0]
    V=gap-(one[:,1]-one[:,0])[:,None]
    ihat=V.mean(axis=0); se=V.std(axis=0,ddof=1)/np.sqrt(M)
    rng=np.random.default_rng(20261125); R=20000; boots=[]; hb=[]
    for start in range(0,R,1000):
        wt=rng.multinomial(M,np.full(M,1/M),size=min(1000,R-start))/M
        boots.append(wt@V)
        b1=wt@one[:,0]; r1=wt@one[:,1]
        b=wt@B[:,[1,15],0]; r=wt@B[:,[1,15],1]
        hb.append((r-r1[:,None])/(1-r1[:,None])-(b-b1[:,None])/(1-b1[:,None]))
    boot=np.concatenate(boots); hb=np.concatenate(hb)
    point=np.quantile(boot,[.025,.975],axis=0)
    z=(boot[:,1:]-ihat[None,1:])/se[None,1:]
    critical=float(np.quantile(np.max(np.abs(z),axis=1),.95))
    band=np.stack([ihat-critical*se,ihat+critical*se])
    pg=np.stack([B[:,:,1].mean(axis=0)-U[:,:,0].mean(axis=0),U[:,:,1].mean(axis=0)-B[:,:,0].mean(axis=0)])
    pi=pg-(one[:,1]-one[:,0]).mean()
    fields=['k','base_binary','rl_binary','base_upper','rl_upper','binary_gap','binary_interaction','point_low','point_high','simultaneous_low','simultaneous_high','plurality_gap_low','plurality_gap_high','plurality_interaction_low','plurality_interaction_high']
    with (ROOT/'results/extended_counts.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(fields)
        for j,k in enumerate(ks):w.writerow([int(k),*B[:,j,:].mean(axis=0),*U[:,j,:].mean(axis=0),gap[:,j].mean(),ihat[j],point[0,j],point[1,j],band[0,j],band[1,j],pg[0,j],pg[1,j],pi[0,j],pi[1,j]])
    summary={'count_file_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'n_questions':M,'completions_per_question_checkpoint':N,'bootstrap_replicates':R,'bootstrap_seed':20261125,'simultaneous_max_t_critical_value':critical,'simultaneous_negative_budgets':[int(k) for j,k in enumerate(ks) if band[1,j]<0],'headroom_normalized_interaction':{},'zero_correct':(counts==0).sum(axis=0).tolist(),'all_correct':(counts==N).sum(axis=0).tolist(),'binomial_plugin_bias':{}}
    for j,k in enumerate([3,31]):
        z=(k-1)//2; gain=(B[:,z,:].mean(axis=0)-one.mean(axis=0))/(1-one.mean(axis=0))
        summary['headroom_normalized_interaction'][str(k)]={'base':float(gain[0]),'rl':float(gain[1]),'difference':float(gain[1]-gain[0]),'pointwise_95_ci':np.quantile(hb[:,j],[.025,.975]).tolist()}
    for k in [3,5,31,127]:summary['binomial_plugin_bias'][str(k)]=(binom.sf(k//2,k,one)-B[:,(k-1)//2,:]).mean(axis=0).tolist()
    (ROOT/'results/analysis_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
    for k in [1,3,5,7,31,127]:
        j=(k-1)//2;print('k',k,'accuracy',100*B[:,j,:].mean(axis=0),'I',100*ihat[j],'point',100*point[:,j],'simult',100*band[:,j],'plurality gap',100*pg[:,j],'plurality I',100*pi[:,j])
if __name__=='__main__':run()
