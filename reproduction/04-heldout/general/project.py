"""Normalize the two integer-answer Kim benchmarks from the uniform stage-1 draws."""
import csv
import gzip
import hashlib
import json
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import re

P=Path(__file__).parent
GIT_BLOBS={'base':'f24c7ac24f36b4c3575e146da77988f30ad27924','zoo':'504b879406c774a8adba85245a7c9d3bac2ae5af'}
NUMBER=re.compile(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)')
GROUPED=re.compile(r'[+-]?\d{1,3}(?:,\d{3})+(?:\.\d+)?')

def number(x):
    x=x.strip().replace(r'\,','')
    if '=' in x: x=x.rsplit('=',1)[1].strip().rstrip('$').removesuffix(r'\)').strip()
    if GROUPED.fullmatch(x): x=x.replace(',','')
    if NUMBER.fullmatch(x): return Fraction(Decimal(x))
    return None

def normalize(ans, benchmark, gold):
    n=number(ans)
    correct=n==gold
    valid_integer=(n is not None and n.denominator==1 and
                   (benchmark!='aime24' or 0<=n<=999))
    label=str(n) if valid_integer else '__INVALID__'
    separate=str(n) if n is not None else re.sub(r'\s+','',ans.strip()) or '__EMPTY__'
    return int(correct),label,separate

def main():
    fields='year problem model response_id label label_separate correct gold'.split()
    with gzip.open(P/'kim_integer_rollouts.csv.gz','wt',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader()
        for original,arm in [('base','base'),('zoo','rl')]:
            blob=(P/(original+'.json.gz')).read_bytes()
            hdr=f'blob {len(blob)}\0'.encode()
            assert hashlib.sha1(hdr+blob).hexdigest()==GIT_BLOBS[original]
            result=json.loads(gzip.decompress(blob))['_stream']
            for bench in ('aime24','amc23'):
                keys=json.loads((P/f'gold_{bench}.json').read_text())
                questions=result[bench]['s1']
                assert set(questions)==set(map(str,range(len(keys))))
                counts=Counter()
                for i,key in enumerate(keys):
                    v=questions[str(i)]; gold=Fraction(key)
                    counts_correct=0
                    assert len(v['ans'])==64
                    for rid,ans in enumerate(v['ans']):
                        correct,label,separate=normalize(ans,bench,gold)
                        counts_correct+=correct
                        counts['draws']+=1; counts['correct']+=correct; counts['invalid']+=label=='__INVALID__'
                        writer.writerow(dict(year=bench,problem=i,model=arm,response_id=rid,label=label,
                                             label_separate=separate,correct=correct,gold=str(gold)))
                    assert v['c']==counts_correct,(bench,i,v['c'],counts_correct)
                print(arm,bench,len(keys),dict(counts))
if __name__=='__main__': main()
