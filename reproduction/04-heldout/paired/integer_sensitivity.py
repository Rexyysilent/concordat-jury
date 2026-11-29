"""Evaluate plurality using only the release parser's extracted text at vote time.

Run after fetch_aime_projection.py, from this script's directory:
  python integer_sensitivity.py .
  python predict.py aime_integer_rollouts.csv.gz --out predict_integer
The primary sensitivity pools invalid extractions as one ordinary voting label.
A separate sensitivity treats invalid outputs as abstentions with seven calls
still charged. Uniform ties are used and seven abstentions score zero.
"""
import csv, gzip, math, sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from normalize_aime_rollouts import integer
from predict import plurality7

INVALID = '__INVALID__'

def success_with_abstention(hist, gold, budget=7):
    n = sum(hist.values()); abstain = hist.get(INVALID, 0); right = hist.get(gold, 0)
    wrong = [v for l, v in hist.items() if l not in {INVALID, gold}]
    win = Fraction(0)
    for k in range(1,min(right,budget)+1):
        remaining = budget-k
        if k>remaining:
            win += math.comb(right,k)*math.comb(n-right,remaining)
            continue
        dp = {(0,0):1}
        for v in wrong:
            nxt = defaultdict(int)
            for (used,ties),ways in dp.items():
                for j in range(min(remaining-used,k,v)+1):
                    nxt[used+j, ties+(j==k)] += ways*math.comb(v,j)
            dp = nxt
        conditional = sum(Fraction(ways*math.comb(abstain,remaining-used),1+ties)
                          for (used,ties),ways in dp.items() if remaining-used<=abstain)
        win += math.comb(right,k)*conditional
    return win/math.comb(n,budget)

def run(directory):
    sums = defaultdict(Counter); correction = Counter(); by_question = {}
    with gzip.open(directory/'aime_integer_rollouts.csv.gz','wt',newline='') as f:
        writer = csv.writer(f,lineterminator='\n'); writer.writerow(['year','problem','model','response_id','correct','label'])
        for model,source_model in [('base','base'),('rl','rlvr')]:
            for year in (2024,2025):
                table = pq.read_table(directory/f'{source_model}_aime{year}_projection.parquet',columns=['problem_id','ground_truth','extract_answer','response_id','answer_correct'])
                hist = defaultdict(Counter); reported = defaultdict(Counter); golds = {}
                for r in table.to_pylist():
                    problem = r['problem_id']; raw_gold = r['ground_truth']; gold = integer(raw_gold)
                    if gold is None:
                        assert problem=='2025 AIME II - Problem 5' and raw_gold==r'336^\circ'
                        # https://areteem.org/blog/2025-aime-ii-answer-key-released/
                        gold = '336'
                    golds[problem] = gold
                    label = integer(r['extract_answer']) or INVALID
                    success = label==gold
                    correction[(model, int(r['answer_correct']), int(success))] += 1
                    hist[problem][label] += 1
                    reported[problem]['__CORRECT__' if r['answer_correct'] else label] += 1
                    writer.writerow([year,problem,model,r['response_id'],int(success),label])
                for problem,counts in hist.items():
                    gold = golds[problem]; n = sum(counts.values()); assert n==1024
                    one = Fraction(counts[gold], n)
                    seven = plurality7(counts[gold], (v for l,v in counts.items() if l!=gold))
                    abstention = success_with_abstention(counts, gold)
                    v = reported[problem]; r = v.pop('__CORRECT__',0)
                    published_one, published_seven = Fraction(r,n),plurality7(r,v.values())
                    for rule,q,p in [('published_flag',published_one,published_seven),('integer_pooled_invalid',one,seven),('integer_abstain_invalid',one,abstention)]:
                        by_question[rule,str(year),problem,model] = float(p-q)
                        for yr in [str(year),'all']:
                            g = sums[rule,yr,model]; g['n']+=1; g['one']+=q; g['seven']+=p
    results=[]
    for (rule,year) in sorted({(rule,year) for rule,year,_ in sums}):
        row={'rule':rule,'year':year}
        for model in ('base','rl'):
            g=sums[rule,year,model]; q=g['one']/g['n']; p=g['seven']/g['n']
            row.update({model+'_one':float(q),model+'_seven':float(p),model+'_gain':float(p-q)})
        row['rl_minus_base_gain']=row['rl_gain']-row['base_gain']
        keys = sorted((y,problem) for r,y,problem,m in by_question if r==rule and m=='base' and (year=='all' or y==year))
        gains = np.array([by_question[rule,y,problem,'rl']-by_question[rule,y,problem,'base'] for y,problem in keys])
        years = np.array([y for y,_ in keys]); rng = np.random.default_rng(47291)
        strata = [np.flatnonzero(years==y) for y in sorted(set(years))]
        idx = np.column_stack([rng.choice(ix,size=(4000,len(ix))) for ix in strata])
        row['gain_change_ci_low'], row['gain_change_ci_high'] = np.quantile(gains[idx].mean(1),[0.025,0.975])
        results.append(row)
    with (directory/'integer_sensitivity.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(results[0]),lineterminator='\n');writer.writeheader();writer.writerows(results)
    print('transition_counts (model,published,integer)', sorted(correction.items()))
    for row in results:
        if row['year']=='all': print(row)

if __name__=='__main__': run(Path(sys.argv[1] if len(sys.argv)>1 else '.'))
