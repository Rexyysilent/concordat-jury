"""Summarize matched recorded accuracies, with both AIME years separately."""
import sys
from collections import Counter
import pandas as pd
import numpy as np
from predict import plurality7

def main(source, out):
    d=pd.read_csv(source,keep_default_na=False,dtype={'label':str,'label_literal':str})
    good=d.correct.astype(str).str.lower().map({'1':True,'0':False,'true':True,'false':False})
    assert good.notna().all()
    summary=[]
    for label in ('label','label_literal'):
        if label not in d: continue
        score=[]
        for (year,problem,model),g in d.groupby(['year','problem','model']):
            right=int(good.loc[g.index].sum())
            wrong=Counter(g.loc[~good.loc[g.index],label])
            one=right/len(g)
            seven=float(plurality7(right,wrong.values()))
            score.append([year,problem,model,one,seven,seven-one])
        s=pd.DataFrame(score,columns=['year','problem','model','one','seven','gain'])
        a=s.pivot(index=['year','problem'],columns='model',values=['one','seven','gain']).reset_index()
        for subset in ['all',*sorted(s.year.unique())]:
            sub=a if subset=='all' else a[a.year==subset]
            rng=np.random.default_rng(47291)
            boots=[rng.choice(np.flatnonzero(sub.year==y),size=(4000,(sub.year==y).sum())) for y in sub.year.unique()]
            idx=np.column_stack(boots)
            x=(sub['gain']['rl']-sub['gain']['base']).to_numpy()*100
            row=dict(label=label,subset=subset,n=len(sub))
            for m in ('base','rl'):
                for metric in ('one','seven','gain'):
                    row[m+'_'+metric]=100*sub[metric][m].mean()
            row.update(change=x.mean(),ci_low=np.quantile(x[idx].mean(1),.025),ci_high=np.quantile(x[idx].mean(1),.975))
            summary.append(row)
    pd.DataFrame(summary).to_csv(out,index=False,float_format='%.5f')
if __name__=='__main__': main(sys.argv[1],sys.argv[2])
