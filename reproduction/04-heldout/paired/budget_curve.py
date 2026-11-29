"""Exploratory calibration-budget curve for the prespecified Wen evaluation half."""
import argparse
import csv
import gzip
import hashlib
import json
import math
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

from predict import STAGES, histogram, plurality7, run_folds, split_ids

BUDGETS = (8,16,32,64,128,256,512)
N_REPEATS = 4


def order(year, problem, ids, repeat):
    def key(response_id):
        fields = [f'budget-v1-{repeat}',year,problem,response_id]
        return hashlib.sha256(json.dumps(fields,separators=(',',':')).encode()).digest(), response_id
    return sorted(ids,key=key)


def prepare(input_path):
    with gzip.open(input_path,'rt',newline='') as f:
        questions = defaultdict(lambda: defaultdict(dict))
        for r in csv.DictReader(f):
            questions[r['year'],r['problem']][r['model']][r['response_id']] = (
                r['correct']=='1', r['label'])
    groups = []
    for (year, problem), stages in sorted(questions.items()):
        ids = set.intersection(*[set(stages[m]) for m in STAGES])
        ca, ev = split_ids(year,problem,ids)
        assert len(ca)==len(ev)==512
        targets = {}
        for model in STAGES:
            right, wrong = histogram(stages[model],ev)
            targets[model] = float(plurality7(right,wrong.values()) - Fraction(right,len(ev)))
        permutations = [order(year,problem,ca,rep) for rep in range(N_REPEATS)]
        groups.append((year,problem,stages,targets,permutations))
    return groups


def one_subset(groups, budget, repeat):
    rows = []
    for year, problem, stages, targets, permutations in groups:
        ids = permutations[repeat][:budget]
        for model in STAGES:
            right, wrong = histogram(stages[model],ids)
            pairs = math.comb(budget-right,2)
            t = sum(math.comb(v,2) for v in wrong.values()) / pairs if pairs else 0.
            direct = float(plurality7(right,wrong.values())-Fraction(right,budget))
            rows.append(dict(year=year, problem=problem,model=model,target=targets[model],
                             cal_q=right/budget,cal_t=t,direct=direct))
    target = np.array([r['target'] for r in rows]).reshape(-1,2)
    scores = {}
    for name, values in [('direct', [r['direct'] for r in rows]),
                         ('q',run_folds(rows,'loqo',False)),('qt',run_folds(rows,'loqo',True))]:
        errors = np.asarray(values).reshape(-1,2)-target
        scores['pooled_'+ name] = float(np.mean(errors**2))
        scores['difference_'+name] = float(np.mean((errors[:,1]-errors[:,0])**2))
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    groups = prepare(args.input)
    results = []
    for budget in BUDGETS:
        scores = [one_subset(groups,budget,i) for i in range(1 if budget==512 else N_REPEATS)]
        for metric in scores[0]:
            mse = np.array([s[metric] for s in scores])
            results.append(dict(calibration_calls=budget, metric=metric,
                                rmse=float(np.sqrt(mse.mean())),rep_min=float(np.sqrt(mse.min())),
                                rep_max=float(np.sqrt(mse.max()))))
    with args.output.open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=results[0])
        w.writeheader()
        w.writerows(results)
    for b in BUDGETS:
        print(b, ' '.join(f"{v['metric']}={v['rmse']*100:.2f}" for v in results
                          if v['calibration_calls'] == b))


if __name__=='__main__':
    main()
