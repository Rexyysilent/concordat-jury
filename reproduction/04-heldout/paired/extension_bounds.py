"""Post hoc conservative bounds for an algebraic extension of undefined split-half credits.

Every undefined wrong-label subset credit can range over [0,u_k]. A correct
singleton can only gain a seven-way tie (u_1=1/7); at correct counts 2 or 3
the maximal possible score is 1. The same missing credit is used for both
correctness sources within an arm and half. Defined credits are fixed.
These are bounds for the finite-sample extension, not sampling intervals.
Joint realizability by extrapolated label distributions is not asserted.
"""
import argparse, csv, json
from fractions import Fraction as F
from pathlib import Path
from math import comb
from decompose import split_ids, read, histogram, credit, STAGES, gain

def right_probs(h):
    c,wrong=h; w=sum(wrong.values())
    if c+w<7: raise ValueError("Both halves need at least seven responses.")
    return [F(comb(c,k)*comb(w,7-k),comb(c+w,7)) for k in range(8)]

def complete(v,k):
    if v is not None: return v,v
    assert k in (1,2,3)
    return F(0),F(1,7) if k==1 else F(1)

def direct_shape(his,creds):
    terms=[]
    for j in (0,1):
        b,r=his["base"][j],his["rl"][j]
        bc,rc=creds["base"][1-j],creds["rl"][1-j]
        terms.extend([gain(b,rc)-gain(b,bc),gain(r,rc)-gain(r,bc)])
    return sum(terms)/4

def one_problem(stage,year,problem):
    halves=split_ids(year,problem,set(stage["base"])&set(stage["rl"]))
    his={a:[histogram(stage[a],ids) for ids in halves] for a in STAGES}
    probs={a:[right_probs(h) for h in his[a]] for a in STAGES}
    credits={a:[credit(h) for h in his[a]] for a in STAGES}
    low=high=F(0)
    has_active_missing=False
    for j in (0,1):
        for k in range(8):
            coefficient=(probs["base"][j][k]+probs["rl"][j][k])/4
            b=credits["base"][1-j][k];r=credits["rl"][1-j][k]
            if coefficient and (b is None or r is None):has_active_missing=True
            blo,bhi=complete(b,k);rlo,rhi=complete(r,k)
            low+=coefficient*(rlo-bhi)
            high+=coefficient*(rhi-blo)
    # Independently assemble the four full gain terms for the min and max
    # completions and verify exact equality with the linear-coefficient result.
    for bound,base_idx,rl_idx in ((low,1,0),(high,0,1)):
        filled={a:[[complete(v,k)[base_idx if a=="base" else rl_idx] for k,v in enumerate(vals)] for vals in cs] for a,cs in credits.items()}
        assert direct_shape(his,filled)==bound
    assert low<=high
    assert has_active_missing==(low<high)
    return low,high

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data",type=Path)
    ap.add_argument("--labels",nargs="+",default=["label","label_literal"])
    ap.add_argument("--out",type=Path,default=Path("decomposition"))
    args=ap.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    for lab in args.labels:
        rows=[]
        for (year,q),stage in sorted(read(args.data,lab).items()):
            lo,hi=one_problem(stage,year,q)
            rows.append((year,q,lo,hi))
        out={}
        for group in ["all"]+sorted({r[0] for r in rows}):
            sub=[r for r in rows if group=="all" or r[0]==group]
            out[group]=dict(n=len(sub),incomplete=sum(x[2]<x[3] for x in sub),
                            lower=float(sum(x[2] for x in sub)/len(sub)),upper=float(sum(x[3] for x in sub)/len(sub)))
        with (args.out/(lab+"_extension.csv")).open("w",newline="") as fp:
            writer=csv.writer(fp);writer.writerow(["year","problem","lower","upper"])
            writer.writerows((year,q,float(v),float(w)) for year,q,v,w in rows)
        (args.out/(lab+"_extension.json")).write_text(json.dumps(out,indent=2)+"\n")
        print(lab,out)
if __name__=="__main__":main()
