"""Matched two-source decomposition. See decomposition_plan.md. Values are probabilities."""
import argparse, csv, gzip, json
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from math import comb
from pathlib import Path
import numpy as np
from predict import split_ids, plurality7

STAGES=("base","rl")
def histogram(data, ids):
    return sum(data[i][0] for i in ids),Counter(data[i][1] for i in ids if not data[i][0])

def conditional(k, wrong):
    """Exact conditional credit for k correct and 7-k wrong."""
    needed=7-k
    if k==0: return F(0)
    if k>=4: return F(1)
    if needed>sum(wrong.values()): return None
    state={(0,0):1}
    for v in wrong.values():
        after=defaultdict(int)
        for (n,ties),ways in state.items():
            for j in range(min(k,v,needed-n)+1):
                after[n+j,ties+(j==k)]+=ways*comb(v,j)
        state=after
    numerator=sum((F(v,t+1) for (n,t),v in state.items() if n==needed),F(0))
    return numerator/comb(sum(wrong.values()),needed)

def credit(hist):
    return [conditional(k,hist[1]) for k in range(8)]

def gain(hist,profile):
    c,wrong=hist
    w=sum(wrong.values()); n=c+w
    if n<7: return None
    score=F(0)
    for k,v in enumerate(profile):
        ways=comb(c,k)*comb(w,7-k)
        if ways:
            if v is None: return None
            score+=ways*v
    return score/comb(n,7)-F(c,n)

def check():
    a=(4,Counter({"a":3,"b":1,"c":2}))
    b=(2,Counter({"d":2,"e":2,"f":1,"g":1,"h":1,"i":1}))
    terms=[]
    for group in combinations([1]*4+[0]*6,7):
        k=sum(group)
        values=[]
        for opp in combinations(list(b[1].elements()),7-k):
            votes=Counter(opp);votes["right"]=k
            high=max(votes.values())
            values.append(F(k==high,sum(x==high for x in votes.values())))
        terms.append(sum(values)/len(values))
    expected=sum(terms)/len(terms)-F(4,10)
    assert gain(a,credit(b))==expected
    assert gain(a,credit(a))==plurality7(a[0],a[1].values())-F(4,10)
    scarce=(8,Counter({"a":1}))
    assert gain(a,credit(scarce)) is None and gain(scarce,credit(scarce))==F(1,9)
    return str(expected)

def read(path,lab):
    questions=defaultdict(lambda: defaultdict(dict))
    opener=gzip.open if str(path).endswith("gz") else open
    with opener(path,"rt",encoding="utf-8",newline="") as fp:
        for row in csv.DictReader(fp):
            stage=row["model"]; rid=row["response_id"]
            assert stage in STAGES
            entries=questions[row["year"],row["problem"]][stage]
            assert rid not in entries
            entries[rid]=({"1":True,"0":False}[row["correct"]],row[lab])
    return questions

def results(questions):
    rows=[]
    for (year,problem),data in sorted(questions.items()):
        common=set(data["base"])&set(data["rl"])
        row=dict(year=year,problem=problem,paired_calls_per_stage=len(common),unmatched=sum(len(data[a])-len(common) for a in STAGES))
        halves=split_ids(year,problem,common)
        whole={a:histogram(data[a],data[a]) for a in STAGES}
        half={a:[histogram(data[a],ids) for ids in halves] for a in STAGES}
        shares={a:[credit(h) for h in half[a]] for a in STAGES}
        for a,h in whole.items():
            n=h[0]+sum(h[1].values());q=F(h[0],n)
            p=plurality7(h[0],h[1].values())
            assert gain(h,credit(h))==p-q
            row.update({a+"_q":float(q),a+"_seven":float(p),a+"_gain":float(p-q)})
        for key in ("q","seven","gain"): row["change_"+key]=row["rl_"+key]-row["base_"+key]
        hybrids={}; failed=[]
        for a in STAGES:
            for b in STAGES:
                v=[gain(half[a][j],shares[b][1-j]) for j in (0,1)]
                if any(x is None for x in v):
                    failed.extend(f"{a}:{b}:qhalf{j}" for j,x in enumerate(v) if x is None)
                else: hybrids[a,b]=sum(v)/2
        row.update(excluded_hybrid=int(bool(failed)),infeasible=";".join(failed),min_half_wrong=min(sum(h[1].values()) for hs in half.values() for h in hs))
        if not failed:
            bb,br,rb,rr=(hybrids[a,b] for a in STAGES for b in STAGES)
            qPart=(rb-bb+rr-br)/2; rPart=(br-bb+rr-rb)/2
            assert qPart+rPart==rr-bb
            row.update({k:float(v) for k,v in dict(hybrid_base_base=bb,hybrid_base_rl=br,hybrid_rl_base=rb,hybrid_rl_rl=rr,total_hybrid=rr-bb,correctness_part=qPart,error_shape_part=rPart).items()})
        rows.append(row)
    return rows

def bootstrap(rows,keys):
    if not rows: return None
    vals=np.asarray([[r[k] for k in keys] for r in rows])
    labs=np.asarray([r["year"] for r in rows])
    rng=np.random.default_rng(47291)
    strata=[np.flatnonzero(labs==y) for y in sorted(set(labs))]
    picks=np.concatenate([rng.choice(ix,(4000,len(ix)),replace=True) for ix in strata],axis=1)
    quant=np.percentile(vals[picks].mean(axis=1),[2.5,97.5],axis=0)
    return {k:dict(mean=float(vals[:,j].mean()),ci95=quant[:,j].tolist()) for j,k in enumerate(keys)}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data",nargs="?",type=Path)
    parser.add_argument("--out",type=Path,default=Path("decomposition"))
    parser.add_argument("--labels",nargs="+",default=["label","label_literal"])
    parser.add_argument("--self-test",action="store_true")
    args=parser.parse_args()
    fixture=check()
    if args.self_test:
        print("Direct two-stage subset enumeration verified with exact gain",fixture)
        return
    if not args.data: parser.error("provide input file or --self-test")
    args.out.mkdir(parents=True,exist_ok=True)
    for lab in args.labels:
        rows=results(read(args.data,lab))
        keys=list(dict.fromkeys(k for r in rows for k in r))
        with (args.out/f"{lab}_questions.csv").open("w",newline="") as fp:
            writer=csv.DictWriter(fp,fieldnames=keys)
            writer.writeheader();writer.writerows(rows)
        report=dict(units="probabilities",resamples=4000,seed=47291,fixture_exact_gain=fixture,n_questions=len(rows),unmatched_rows=sum(r["unmatched"] for r in rows),per_group={})
        for group in ["all"]+sorted({r["year"] for r in rows}):
            sub=[r for r in rows if group=="all" or r["year"]==group]
            complete=[r for r in sub if not r["excluded_hybrid"]]
            report["per_group"][group]=dict(n_direct=len(sub),n_hybrid=len(complete),
                eligible_direct=bootstrap(complete,["change_gain","rl_q","base_q","base_gain","rl_gain"]),
                excluded_direct=bootstrap([r for r in sub if r["excluded_hybrid"]],["change_gain","rl_q","base_q","base_gain","rl_gain"]),
                direct=bootstrap(sub,[a+"_"+b for a in STAGES for b in ("q","seven","gain")] + ["change_q","change_seven","change_gain"]),
                hybrid=bootstrap(complete,["hybrid_base_base","hybrid_base_rl","hybrid_rl_base","hybrid_rl_rl","total_hybrid","correctness_part","error_shape_part"]))
        (args.out/f"{lab}_summary.json").write_text(json.dumps(report,indent=2)+"\n")
        print(lab, json.dumps(report["per_group"]["all"]))
if __name__=="__main__": main()
