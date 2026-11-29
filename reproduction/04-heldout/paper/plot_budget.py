"""Plot cross-validated errors against calibration sample size."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
root=Path(__file__).resolve().parent
d=pd.read_csv(root.parent/'paired'/'exploratory_budget.csv')
fig,ax=plt.subplots(figsize=(7.0,3.1))
fig.subplots_adjust(left=.095,right=.98,top=.9,bottom=.22)
for metric,label,color,marker in [('pooled_q','Correctness','#49647d','o'),('pooled_qt','Correctness + collision','#007a74','s'),('pooled_direct','Direct from answer counts','#b25c22','D')]:
    g=d[d.metric==metric]
    ax.plot(g.calibration_calls,100*g.rmse,color=color,label=label,lw=2,marker=marker,markersize=4.8)
ax.set_xscale('log',base=2)
ax.set_xticks([8,16,32,64,128,256,512]);ax.xaxis.set_major_formatter(ScalarFormatter())
ax.set_xlabel('Calibration answers per question and checkpoint')
ax.set_ylabel('Prediction error (pp)')
ax.grid(axis='y',color='#d4dfdf',linewidth=.6);ax.spines[['top','right']].set_visible(False)
ax.legend(frameon=False,ncol=1,loc='upper right',fontsize=8)
fig.savefig(root/'budget.svg')
