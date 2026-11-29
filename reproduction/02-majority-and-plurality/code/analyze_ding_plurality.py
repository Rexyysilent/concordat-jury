"""Exact descriptive recorded-pool plurality; no inference or iid-row CIs.

Source: Ding (2026), CC BY 4.0; see ding_data_audit.json.
Primary parser policy: _UNPARSEABLE_ is one shared wrong label.
"""
from fractions import Fraction
import json
from math import comb
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data/ding'
OUT = ROOT/'results'
sys.path.insert(0, str(ROOT/'code'))
from plurality_exact import binary_pool, rescue3_pool, rescue5_pool, plurality_pool

GROUP = ['benchmark','model','prompt']
METRICS = ['q','B3','P3','R3','U3','B5','P5','R5','U5','P3_minus_q','P5_minus_q']

def choose(n,k):
    return comb(n,k) if 0<=k<=n else 0

def upper(counts,k):
    c,*v=counts; w=sum(v); n=c+w; den=choose(n,k)
    one=c*choose(w,k-1)
    return Fraction(k*(den-choose(w,k)-one)+one,k*den)

def aggregate(df,name):
    out=[]
    for key,cell in df.groupby(GROUP,sort=True):
        case_values=cell.groupby('case_id')[METRICS].mean()
        repeats=cell.groupby('case_id').size()
        for weighting,vals in [('recorded_pool_equal_weight',cell[METRICS]),
                               ('case_equal_weight_within_cell',case_values)]:
            r=dict(zip(GROUP,key))
            r.update(sample=name,weighting=weighting,pools=len(cell),
                     cases=cell.case_id.nunique(),runners=cell.student_id.nunique(),
                     min_pools_per_case=int(repeats.min()),max_pools_per_case=int(repeats.max()))
            r.update(vals.mean().to_dict()); out.append(r)
    return out

def main():
    records=[json.loads(s) for s in (DATA/'ding_answer_counts.jsonl').read_text().splitlines()]
    rows=[]; exact_dp_checks=0
    for i,r in enumerate(records):
        v=[n for label,n in r['answer_counts'].items() if label!=r['gold_label'] and n>0]
        c=r['correct_count']; counts=[c,*v]; w=sum(v); n=c+w
        row={k:r[k] for k in ['student_id','axis','condition','case_id','model','prompt','benchmark','K',
                              'gold_label','correct_count','unparseable_count','source_majority_is_modal',
                              'positive_frequency_answer_count']}
        row.update(source_row_index=i,q=c/n)
        for k,rescue in [(3,rescue3_pool(counts)),(5,rescue5_pool(counts))]:
            binary=binary_pool(counts,k); plurality=binary+rescue; high=upper(counts,k)
            assert 0<=binary<=plurality<=high<=1
            if i%131==0:
                assert plurality==plurality_pool(counts,k)
                exact_dp_checks+=1
            row.update({f'B{k}':float(binary),f'P{k}':float(plurality),
                        f'R{k}':float(rescue),f'U{k}':float(high),f'P{k}_minus_q':float(plurality-Fraction(c,n))})
        row['wrong_pair_collision_without_replacement']=sum(a*(a-1) for a in v)/(w*(w-1)) if w>=2 else None
        rows.append(row)
    df=pd.DataFrame(rows)
    assert len(df)==5300 and abs(df.q.mean()-95226/265000)<1e-15
    df.to_csv(OUT/'ding_pool_plurality.csv',index=False)
    summaries=[]
    for name,sub in [('all_pools',df),('exclude_nonmodal_source_majority_30',df[df.source_majority_is_modal]),
                     ('exclude_runner_S003',df[df.student_id!='S003'])]:
        summaries.extend(aggregate(sub,name))
    ag=pd.DataFrame(summaries)
    ag.to_csv(OUT/'ding_plurality_aggregates.csv',index=False)
    report={
        'estimand':'Uniform subsets of 3 or 5 responses without replacement from each recorded 50-answer pool; uniform modal tie credit.',
        'source':'Kaihua Ding (2026), https://github.com/dingkaihua/self_consistency_as_predictor_of_accuracy, commit daa16cf0da38d6a4acb4cc30400959ba9bb41d01; CC BY 4.0.',
        'primary_label_policy':'Keep _UNPARSEABLE_ as one shared wrong label; preserve source gold and normalized labels.',
        'statistics':'q: one-call; Bk: strict correct majority; Pk: answer plurality; Rk=Pk-Bk: rescue; Uk: sharp correctness-only upper endpoint over unrestricted wrong-label assignments.',
        'weighting':'Primary: equal recorded-pool weights within each benchmark/model/prompt cell. Secondary: average overlapping pools within each case/cell, then equal case weights.',
        'uncertainty':'Descriptive only, without iid-row confidence intervals. Case overlap, runner variation, and heterogeneous protocols limit population generalization.',
        'validation':{'essential_data_checks':'all pass; see ding_data_audit.json',
                      'exact_occupancy_dp_identity_checks':exact_dp_checks,'maximum_exact_identity_error':0,
                      'all_5300_rows_obey_binary_plurality_upper_order':True},
        'whole_dataset_pool_equal_weight':df[METRICS].mean().to_dict(),
        'sensitivity_counts':{'all_pools':len(df),'exclude_nonmodal_source_majority_30':int(df.source_majority_is_modal.sum()),
                              'exclude_runner_S003':int((df.student_id!='S003').sum())}}
    base=ag[(ag['sample']=='all_pools')&(ag.weighting=='recorded_pool_equal_weight')].set_index(GROUP)
    for sample in ['exclude_nonmodal_source_majority_30','exclude_runner_S003']:
        sub=ag[(ag['sample']==sample)&(ag.weighting=='recorded_pool_equal_weight')].set_index(GROUP)
        report['max_absolute_cell_change_'+sample]=(sub[METRICS]-base[METRICS]).abs().max().to_dict()
    (OUT/'ding_plurality_summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
    print(base[['pools','cases','runners']+METRICS].to_string())

if __name__=='__main__':main()
