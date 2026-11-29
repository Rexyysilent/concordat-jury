"""Normalize projected answer labels and validate all four Wen et al. splits.

Run python normalize_aime_rollouts.py path/to/projected/parquets. Source
answer_correct=True rows share __CORRECT__. Otherwise normalize stripped ASCII
digit strings representing 0..999. All other wrong values share __INVALID__.
Sensitivity labels preserve exact invalid strings (UTF-8 SHA-256) and nulls.
"""
import csv, gzip, hashlib, io, json, os, re, sys
from collections import Counter, defaultdict
from pathlib import Path
import pyarrow.parquet as pq

BASE_SUFFIX = " Let's think step by step and output the final answer within \\boxed{}."
RL_PREFIX = 'Solve the following math problem step by step. The last line of your response should be of the form Answer: $Answer (without quotes) where $Answer is the answer to the problem.\n\n '
RL_SUFFIX = ' \n\nRemember to put your answer on its own line after "Answer:".'

def sha(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

def integer(s):
    if s is None: return None
    t = s.strip()
    if re.fullmatch('[0-9]+', t):
        digits = t.lstrip('0') or '0'
        if len(digits) <= 3: return digits
    return None

def normalize(out):
    groups = {}; audit = {}; rows = []
    for model, source_model in [('base','base'),('rl','rlvr')]:
        for year in [2024,2025]:
            split = f'{source_model}_aime{year}'
            table = pq.read_table(out/f'{split}_projection.parquet')
            stats = Counter(); problems = defaultdict(list)
            for row in table.to_pylist():
                problems[row['problem_id']].append(row)
            assert len(problems)==30 and table.num_rows==30720
            for problem, responses in problems.items():
                assert len(responses)==1024
                assert {r['response_id'] for r in responses} == set(range(1,1025))
                prompt, = {r['prompt'] for r in responses}
                gold, = {r['ground_truth'] for r in responses}
                task, = {r['task_id'] for r in responses}
                assert isinstance(gold,str) and gold
                gold_number=integer(gold.removesuffix(r'^\circ'))
                assert gold_number is not None, gold
                if model=='base':
                    assert prompt.endswith(BASE_SUFFIX)
                    body = prompt[:-len(BASE_SUFFIX)]
                else:
                    assert prompt.startswith(RL_PREFIX) and prompt.endswith(RL_SUFFIX)
                    body = prompt[len(RL_PREFIX):-len(RL_SUFFIX)]
                groups[(model,year,problem)]={'task':task,'gold':gold,'prompt_sha256':sha(prompt),'body_sha256':sha(body)}
                for r in responses:
                    correct = r['answer_correct']; val = r['extract_answer']; num = integer(val)
                    assert type(correct) is bool
                    stats['rows'] += 1; stats['correct'] += correct
                    if correct:
                        label = literal = '__CORRECT__'
                        stats['correct_with_noncanonical_or_different_extraction'] += num!=gold_number
                    elif num is not None:
                        label = literal = num
                        stats['incorrect_with_parsed_gold'] += num==gold_number
                    else:
                        label = '__INVALID__'
                        literal = '__NULL__' if val is None else 'text:'+sha(val)
                        stats['incorrect_invalid'] += 1
                        stats['incorrect_invalid_hyphen'] += val=='-'
                        stats['incorrect_invalid_null'] += val is None
                    rows.append((year,problem,model,r['response_id'],int(correct),label,literal))
            audit[split] = dict(stats)
    metadata = []
    for (model,year,problem), item in groups.items():
        if model!='base': continue
        rl = groups['rl',year,problem]
        assert rl['task']==item['task'] and rl['gold']==item['gold']
        assert rl['body_sha256']==item['body_sha256'], problem
        assert rl['prompt_sha256']!=item['prompt_sha256'], problem
        metadata.append({'year':year,'problem':problem,'task':item['task'],'gold':item['gold'],'base_prompt_sha256':item['prompt_sha256'],'rl_prompt_sha256':rl['prompt_sha256'],'body_sha256':item['body_sha256']})
    assert len(metadata)==60
    final_path = out/'aime_rollouts.csv.gz'; temp = out/'aime_rollouts.csv.gz.tmp'
    with temp.open('wb') as raw_out, gzip.GzipFile(filename='',mode='wb',fileobj=raw_out,mtime=0) as bin_out:
        with io.TextIOWrapper(bin_out,encoding='utf-8',newline='') as dest:
            w=csv.writer(dest,lineterminator='\n'); w.writerow(('year','problem','model','response_id','correct','label','label_literal')); w.writerows(sorted(rows))
    os.replace(temp,final_path)
    audit['matched_problem_count'] = len(metadata)
    audit['identical_raw_prompt_count'] = 0
    audit['identical_stripped_body_hash_count'] = len(metadata)
    audit['output_sha256'] = hashlib.sha256(final_path.read_bytes()).hexdigest()
    (out/'aime_rollout_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    with (out/'aime_problem_provenance.csv').open('w',newline='') as dest:
        w = csv.DictWriter(dest, fieldnames=list(metadata[0]),lineterminator='\n'); w.writeheader(); w.writerows(metadata)
    print(json.dumps(audit,indent=2))

if __name__=='__main__': normalize(Path(sys.argv[1] if len(sys.argv)>1 else '.'))
