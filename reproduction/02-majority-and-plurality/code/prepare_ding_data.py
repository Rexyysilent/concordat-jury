"""Decode and validate Ding's CC BY 4.0 answer-count release without new inference.

Source: https://github.com/dingkaihua/self_consistency_as_predictor_of_accuracy
Commit: daa16cf0da38d6a4acb4cc30400959ba9bb41d01
This transformation joins public model/prompt metadata by the four row keys.
It preserves the source's answer labels and gold answer; it does not regrade.
"""
from pathlib import Path
import hashlib
import json
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]/'data/ding'
KEYS = ['student_id', 'axis', 'condition', 'case_id']


def main():
    dist_path = ROOT / 'answer_distributions_deid.parquet'
    meta_path = ROOT / 'case_results_deid.csv'
    d = pd.read_parquet(dist_path)
    m = pd.read_csv(meta_path, dtype={'ground_truth': str, 'majority_answer': str})
    assert not d.duplicated(KEYS).any()
    assert not m.duplicated(KEYS).any()
    metadata_cols = KEYS + ['model', 'prompt', 'axis_ok', 'meta_ok']
    joined = d.merge(m[metadata_cols], on=KEYS, validate='one_to_one', how='outer', indicator=True)
    assert len(joined) == 5300 and (joined['_merge'] == 'both').all()
    joined = joined.drop(columns='_merge')
    assert joined['axis_ok'].all() and joined['meta_ok'].all()
    cross = d.merge(m, on=KEYS, validate='one_to_one', suffixes=('_parquet','_csv'))
    cross_mismatches = {}
    for col in sorted((set(d.columns) & set(m.columns)) - set(KEYS)):
        left, right = cross[col+'_parquet'], cross[col+'_csv']
        if pd.api.types.is_numeric_dtype(left):
            ok = np.isclose(left.astype(float), right.astype(float), atol=1e-12, rtol=0, equal_nan=True)
        else:
            ok = left.fillna('<MISSING>').astype(str) == right.fillna('<MISSING>').astype(str)
        cross_mismatches[col] = int(len(ok)-sum(ok))
    assert not any(cross_mismatches.values()), cross_mismatches
    records = []
    audits = {'rows': len(joined), 'unique_cases': joined.case_id.nunique(),
              'anonymous_runners': joined.student_id.nunique(),
              'join_one_to_one': True, 'all_axis_and_metadata_valid': True,
              'cross_file_shared_field_mismatch_counts': cross_mismatches,
              'total_calls': 0, 'correct_calls': 0, 'unparseable_calls': 0,
              'tied_mode_rows': 0, 'tied_mode_including_gold_rows': 0}
    errors = []
    auxiliary_issues = []
    zero_key_rows = []
    for i, row in joined.iterrows():
        counts = json.loads(row.answer_counts)
        gold = str(row.ground_truth)
        n = int(row.K)
        c = counts.get(gold, 0)
        modal = max(counts.values())
        modes = [k for k,v in counts.items() if v == modal]
        if not all(isinstance(k,str) and isinstance(v,int) and v>=0 for k,v in counts.items()):
            errors.append([i, 'negative_or_noninteger_counts'])
        checks = {
            'sum_is_K': sum(counts.values()) == n == int(row.total),
            'accuracy_matches_gold_count': np.isclose(c/n, row.A, rtol=0, atol=1e-12),
            'self_consistency_matches_mode': np.isclose(modal/n, row.C, rtol=0, atol=1e-12),
            'reported_correctness_matches_label': bool(row.majority_is_correct) == (str(row.majority_answer) == gold),
            'source_distinct_matches_all_json_keys': len(counts) == row.n_distinct_answers,
            'unparseable_matches': counts.get('_UNPARSEABLE_', 0) == row.n_unparseable,
        }
        errors.extend([int(i), k] for k,v in checks.items() if not v)
        reported_mode_is_modal = str(row.majority_answer) in modes
        if not reported_mode_is_modal:
            auxiliary_issues.append({'source_row_index': int(i),
                **{k: str(row[k]) for k in KEYS},
                'issue': 'reported_majority_answer_is_not_a_mode',
                'source_majority_answer': str(row.majority_answer),
                'recomputed_modal_labels': modes})
        distinct_positive = sum(v > 0 for v in counts.values())
        if distinct_positive != len(counts):
            zero_key_rows.append(int(i))
        record = {k: str(row[k]) for k in KEYS + ['model','prompt','benchmark']}
        record.update({'K': n, 'gold_label': gold, 'answer_counts': counts,
                       'correct_count': c, 'unparseable_count': counts.get('_UNPARSEABLE_',0),
                       'source_majority_answer': str(row.majority_answer),
                       'source_majority_is_correct': bool(row.majority_is_correct),
                       'source_majority_is_modal': reported_mode_is_modal,
                       'modal_labels': modes,
                       'source_n_distinct_answers': int(row.n_distinct_answers),
                       'positive_frequency_answer_count': distinct_positive,
                       'uniform_tie_plurality_at_50': (1/len(modes) if gold in modes else 0),
                       'subject': row.subject if pd.notna(row.subject) else None,
                       'year': int(row.year) if pd.notna(row.year) else None})
        records.append(record)
        audits['total_calls'] += n
        audits['correct_calls'] += c
        audits['unparseable_calls'] += counts.get('_UNPARSEABLE_',0)
        audits['tied_mode_rows'] += int(len(modes)>1)
        audits['tied_mode_including_gold_rows'] += int(len(modes)>1 and gold in modes)
    audits['validation_errors'] = errors
    assert not errors, errors[:10]
    audits['auxiliary_metadata_issues'] = auxiliary_issues
    audits['nonmodal_reported_majority_rows'] = len(auxiliary_issues)
    audits['zero_frequency_placeholder_rows'] = len(zero_key_rows)
    audits['source_distinct_definition'] = 'Number of JSON keys, including any zero-frequency answer placeholders; all rows match this definition.'
    audits['all_case_ids_have_consistent_gold_labels_across_runners'] = bool((joined.groupby('case_id').ground_truth.nunique() == 1).all())
    audits['group_sizes'] = joined.groupby(['model','prompt','benchmark']).size().rename('rows').reset_index().to_dict('records')
    audits['row_order'] = 'source answer_distributions_deid.parquet order'
    audits['preserved_source_labels'] = True
    audits['invalid_label_policy'] = 'Keep all _UNPARSEABLE_ outputs as one incorrect answer label, as source.'
    audits['provenance'] = {
        'author': 'Kaihua Ding',
        'paper': 'https://arxiv.org/abs/2607.08065',
        'repository': 'https://github.com/dingkaihua/self_consistency_as_predictor_of_accuracy',
        'commit': 'daa16cf0da38d6a4acb4cc30400959ba9bb41d01',
        'license': 'CC BY 4.0',
        'license_url': 'https://creativecommons.org/licenses/by/4.0/',
        'modifications': 'Decoded public Parquet and joined model/prompt metadata; retained answer-label identity and source gold labels; recomputed modes and positive-frequency support size; flagged inconsistent source majority fields; added exact uniform-tie full-pool score.',
        'source_files': [{'name': p.name, 'bytes': len(p.read_bytes()), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'git_blob_sha1': hashlib.sha1(f'blob {len(p.read_bytes())}\0'.encode()+p.read_bytes()).hexdigest()} for p in [dist_path, meta_path]]
    }
    (ROOT/'ding_answer_counts.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records))
    (ROOT/'ding_data_audit.json').write_text(json.dumps(audits,indent=2)+'\n')
    joined['source_majority_is_modal'] = [r['source_majority_is_modal'] for r in records]
    joined['positive_frequency_answer_count'] = [r['positive_frequency_answer_count'] for r in records]
    joined['recomputed_modal_labels'] = [json.dumps(r['modal_labels']) for r in records]
    joined['uniform_tie_plurality_at_50'] = [r['uniform_tie_plurality_at_50'] for r in records]
    joined.to_csv(ROOT/'ding_joined_rows.csv',index=False)
    print(json.dumps(audits,indent=2))


if __name__ == '__main__':
    main()
