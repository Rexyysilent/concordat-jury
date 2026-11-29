"""Paired, held-out prediction of the gain from seven-way plurality.

Run python predict.py aime_rollouts.csv.gz --out results
or python predict.py --self-test. See analysis_plan.md for the prespecification.
"""
import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path

import numpy as np

STAGES = ('base', 'rl')
SEED = 'paired-aime-seven-v1'


def split_ids(year, question, common):
    def key(response_id):
        payload = json.dumps([SEED, year, question, response_id],
                             ensure_ascii=True, separators=(',', ':')).encode()
        return hashlib.sha256(payload).digest(), response_id

    ordered = sorted(common, key=key)
    middle = len(ordered) // 2
    return ordered[:middle], ordered[middle:]


def histogram(data, ids):
    right = 0
    wrong = Counter()
    for response_id in ids:
        correct, label = data[response_id]
        if correct:
            right += 1
        else:
            wrong[label] += 1
    return right, wrong


def plurality7(right, wrong_counts):
    """Exact success over size-seven subsets, tie-broken uniformly over labels."""
    wrong_counts = tuple(wrong_counts)
    n_wrong = sum(wrong_counts)
    n = right + n_wrong
    if n < 7:
        raise ValueError('The evaluation group contains fewer than seven draws.')
    successful = Fraction(0)
    for k in range(1, min(right, 7) + 1):
        take = 7 - k
        if take > n_wrong:
            continue
        if k >= 4:
            successful += math.comb(right, k) * math.comb(n_wrong, take)
            continue
        # DP[(j,h)] counts choices of j wrong draws with every occupancy <= k
        # and exactly h wrong labels at occupancy k, after processing each label.
        dp = {(0, 0): 1}
        for count in wrong_counts:
            new = defaultdict(int)
            for (used, ties), ways in dp.items():
                for add in range(min(k, count, take - used) + 1):
                    new[used + add, ties + (add == k)] += ways * math.comb(count, add)
            dp = new
        conditional = sum((Fraction(ways, 1 + ties)
                           for (used, ties), ways in dp.items() if used == take), Fraction(0))
        successful += math.comb(right, k) * conditional
    return successful / math.comb(n, 7)


def summarize(year, problem, model, data, calibration, evaluation):
    right, wrong = histogram(data, calibration)
    n_wrong = sum(wrong.values())
    pairs = math.comb(n_wrong, 2)
    collision = sum(math.comb(v, 2) for v in wrong.values()) / pairs if pairs else 0.0
    e_right, e_wrong = histogram(data, evaluation)
    seven = plurality7(e_right, e_wrong.values())
    direct = plurality7(right, wrong.values()) - Fraction(right, len(calibration)) if len(calibration) >= 7 else None
    fraction = Fraction(e_right, len(evaluation))
    return dict(year=year, problem=problem, model=model,
                n_cal=len(calibration), n_eval=len(evaluation), cal_wrong=n_wrong,
                cal_q=right / len(calibration), cal_t=collision,
                direct_cal_gain=float(direct) if direct is not None else float('nan'),
                eval_q=float(fraction), eval_seven=float(seven), target=float(seven-fraction))


def read_data(path, label_col):
    opener = gzip.open if str(path).endswith('.gz') else open
    questions = defaultdict(lambda: defaultdict(dict))
    with opener(path, 'rt', encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            stage = row['model']
            if stage not in STAGES:
                raise ValueError(f'Unexpected model {stage!r}')
            correct = {'0': False, '1': True}[row['correct']]
            group = questions[row['year'], row['problem']][stage]
            rid = row['response_id']
            if rid in group:
                raise ValueError(f'Duplicate response ID {rid!r} for {stage!r}')
            group[rid] = correct, row[label_col]

    rows = []
    discarded, ineligible = 0, []
    for (year, problem), data in sorted(questions.items()):
        common = set(data['base']).intersection(data['rl'])
        discarded += sum(len(data[stage]) - len(common) for stage in STAGES)
        calibration, evaluation = split_ids(year, problem, common)
        if len(calibration) < 2 or len(evaluation) < 7:
            ineligible.append([year, problem])
            continue
        for stage in STAGES:
            rows.append(summarize(year, problem, stage, data[stage], calibration, evaluation))
    return rows, dict(questions_read=len(questions), unmatched_rows=discarded,
                      excluded_questions=ineligible)


def design(q, t, enhanced):
    basis = np.column_stack([math.comb(7,k) * q**k * (1 - q)**(7-k) for k in (1,2,3)])
    offset = sum(math.comb(7,k) * q**k * (1-q)**(7-k) for k in range(4,8)) - q
    return (np.column_stack([basis, basis * t[:, None]]) if enhanced else basis), offset


def run_folds(rows, grouping, enhanced):
    """A held-out question or year never enters this fold's regressions/scaling."""
    q = np.array([r['cal_q'] for r in rows])
    t = np.array([r['cal_t'] for r in rows])
    gain = np.array([r['target'] for r in rows])
    stages = np.array([r['model'] for r in rows])
    folds = [(r['year'], r['problem']) if grouping == 'loqo' else r['year'] for r in rows]
    x, offset = design(q, t, enhanced)
    predicted = np.full(len(rows), np.nan)
    for fold in sorted(set(folds)):
        heldout = np.array([f == fold for f in folds])
        for stage in STAGES:
            train = (stages == stage) & ~heldout
            test = (stages == stage) & heldout
            if not np.any(train):
                raise ValueError('Each checkpoint requires other training questions or years.')
            scale = np.sqrt(np.mean(x[train]**2, axis=0))
            scale[scale == 0] = 1
            train_x = x[train] / scale
            gram = train_x.T @ train_x + np.eye(x.shape[1])
            coef = np.linalg.solve(gram, train_x.T @ (gain[train] - offset[train]))
            predicted[test] = offset[test] + (x[test] / scale) @ coef
    assert np.all(np.isfinite(predicted))
    return predicted


def metrics(rows, grouping, boot):
    questions = defaultdict(dict)
    for r in rows:
        questions[r['year'], r['problem']][r['model']] = r
    keys = sorted(questions)
    by_stage = [[questions[key][stage] for stage in STAGES] for key in keys]

    def column(name):
        return np.array([[r[name] for r in pair] for pair in by_stage])

    years = np.array([key[0] for key in keys])
    y = column('target')
    single_se, delta_se = {}, {}
    for name in ('q', 'qt'):
        error = column(f'{grouping}_{name}') - y
        single_se[name] = np.mean(error**2, axis=1)
        delta_se[name] = (error[:,1] - error[:,0])**2
    rng = np.random.default_rng(107104)
    strata = [np.where(years == yr)[0] for yr in sorted(set(years))]
    indices = np.hstack([rng.choice(ix, size=(boot,len(ix)), replace=True) for ix in strata])
    out = {}
    for label, squared in (('pooled', single_se), ('rl_minus_base', delta_se)):
        baseline = float(np.sqrt(np.mean(squared['q'])))
        enhanced = float(np.sqrt(np.mean(squared['qt'])))
        delta = np.sqrt(np.mean(squared['q'][indices], axis=1)) - np.sqrt(
            np.mean(squared['qt'][indices], axis=1))
        out[label] = dict(q_rmse=baseline, qt_rmse=enhanced, reduction=baseline-enhanced,
                          reduction_ci95=np.quantile(delta,[.025,.975]).tolist())
    return out


def direct_metrics(rows, grouping, boot):
    """Post-hoc direct calibration gain, paired against the enhanced estimator."""
    # Reuse the exact same scoring and bootstrap machinery. Baseline now is direct.
    subset = [dict(row) for row in rows if np.isfinite(row['direct_cal_gain'])]
    for row in subset:
        row[f'{grouping}_q'] = row['direct_cal_gain']
    if not subset:
        return None
    result = metrics(subset, grouping, boot)
    return {metric: dict(direct_rmse=v['q_rmse'], qt_rmse=v['qt_rmse'],
                         direct_minus_qt=v['reduction'],
                         direct_minus_qt_ci95=v['reduction_ci95'])
            for metric, v in result.items()}


def analyze(rows, boot):
    for grouping in ('loqo', 'loyo'):
        for enhanced, name in ((False,'q'),(True,'qt')):
            predictions = run_folds(rows, grouping, enhanced)
            for row, pred in zip(rows, predictions):
                row[f'{grouping}_{name}'] = float(pred)
    return {group: metrics(rows, group, boot) for group in ('loqo','loyo')}


def self_test():
    # Enumerate 7-subsets independently on several tie-heavy and degenerate inputs.
    samples = [[0]*3+[1]*3+[2]*3+[3], [0]+list(range(1,9)), [0]*9,
               [1]*5+[2]*3, [0]*2+[1]*4+[2]*2+[3]*2, [0]*4+[1]*6]
    for seq in samples:
        total = Fraction(0)
        for combo in combinations(seq,7):
            c = Counter(combo)
            m = max(c.values())
            total += Fraction(c[0] == m, sum(v == m for v in c.values()))
        exact = total / math.comb(len(seq),7)
        hist = Counter(seq)
        right = hist.pop(0,0)
        assert plurality7(right,hist.values()) == exact
    rows = []
    for year in ('a','b'):
        for p in range(3):
            ids = list(map(str,range(18)))
            ca, ev = split_ids(year, str(p), ids)
            assert (ca,ev) == split_ids(year,str(p),reversed(ids))
            assert not set(ca).intersection(ev)
            for j,stage in enumerate(STAGES):
                vals = {rid: (int(rid) % (2+j) == 0, str((int(rid)+p) % (2+p))) for rid in ids}
                rows.append(summarize(year,str(p),stage,vals,ca,ev))
    values = analyze(rows, 50)
    assert all(v['pooled']['q_rmse'] >= 0 for v in values.values())
    # Perturb the withheld pair's two labels. Neither prediction may change.
    old = [row['loqo_qt'] for row in rows[:2]]
    for row in rows[:2]:
        row['target'] += 100
    assert np.allclose(old, run_folds(rows,'loqo',True)[:2])
    print('Passed exact subset, paired split, end-to-end and fold-isolation checks.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', nargs='?',type=Path)
    parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--out',type=Path)
    parser.add_argument('--label-column',default='label')
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.input is None or args.out is None:
        parser.error('input and --out are required')
    rows, report = read_data(args.input, args.label_column)
    if not rows:
        raise ValueError('No eligible paired questions.')
    report['by_year'] = dict(Counter(r['year'] for r in rows if r['model']=='base'))
    report['records'] = len(rows)
    report['calibration_wrong_below_two'] = sum(r['cal_wrong'] < 2 for r in rows)
    report['draws_per_split'] = sorted(set((r['n_cal'],r['n_eval']) for r in rows))
    report['scores'] = analyze(rows, 10000)
    report['posthoc_direct'] = {g: direct_metrics(rows, g, 10000) for g in ('loqo', 'loyo')}
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out/'predictions.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = json.dumps(report,indent=2)
    (args.out/'metrics.json').write_text(summary+'\n')
    print(summary)


if __name__ == '__main__':
    main()
