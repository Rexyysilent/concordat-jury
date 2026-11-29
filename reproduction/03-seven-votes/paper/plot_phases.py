"""Generate the four-wrong-label seven-vote sharp-bound phase diagram."""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

mpl.rcParams.update({
    "font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,
    "axes.spines.right":False,"svg.fonttype":"none","svg.hashsalt":"voting-seven",
})
q = np.linspace(.30,.51,1201)
# Relative scores from the symmetric polynomial, transformed back into pp.
rel = {"U":(1-2*q)/(54*q),"V":(12-25*q)/(576*q),"W":(10-21*q)/(432*q)}
y = {s:100*140*q**3*(1-q)**4*(r-rel["U"]) for s,r in rel.items()}
colors = {"U":"#30343b","V":"#b14e13","W":"#176d8b"}
points = [4/11,2/5,4/9]
fig,(ax,ax2)=plt.subplots(2,1,figsize=(6.25,3.25),sharex=True,
                          gridspec_kw={"height_ratios":[3,1.28]})
fig.subplots_adjust(left=.14,right=.98,top=.85,bottom=.18,hspace=.035)
for name,ls in [("U","-"),("V","--"),("W","-.")]:
    ax.plot(q,y[name],ls=ls,c=colors[name],label=name,lw=2)
ax.axhline(0,c="#7d8387",lw=.65,zorder=0)
ax.set_ylabel("Accuracy minus U\n(percentage points)")
ax.tick_params(axis="x",labelbottom=False,length=0)
ax.set_xlim(q[0],q[-1])
ax.grid(axis="y",alpha=.12)
legend=ax.legend(loc="upper right",frameon=False,ncol=3,fontsize=8,
                 handlelength=2,columnspacing=.9,borderpad=.2)
for pt,frac in zip(points,["4/11","2/5","4/9"]):
    ax.axvline(pt,c="#6a6b70",ls=":",lw=.9,zorder=0)
    ax.text(pt,1.04,frac,ha="center",va="bottom",transform=ax.get_xaxis_transform(),
            color="#43434c",fontsize=8.5,clip_on=False)
ax2.set_yticks([.5,1.5],["Minimum","Maximum"])
ax2.set_ylim(0,2)
for spine in ["top","left","right"]:ax2.spines[spine].set_visible(False)
ax2.tick_params(axis="y",length=0)
for row,segs in [(0,[(.30,4/11,"U"),(4/11,4/9,"V"),(4/9,.51,"W")]),
                  (1,[(.30,2/5,"W"),(2/5,.51,"U")])]:
    for lo,hi,lab in segs:
        ax2.barh(row+.5,hi-lo,left=lo,height=.72,align="center",
                 color=colors[lab],edgecolor="white",linewidth=1)
        ax2.text((hi+lo)/2,row+.5,lab,color="white",ha="center",va="center",
                 fontweight="bold",fontsize=8)
ax2.set_xlabel("Single-call correctness probability, $q$")
ax2.set_xticks([.30,.35,.40,.45,.50])
fig.savefig(Path(__file__).with_name("phase_diagram.svg"),format="svg",
            metadata={"Date":None,"Title":"Seven-vote sharp bounds, L=4 and t=1/3"})
