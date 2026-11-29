"""Project the pairs with fully identified flags under each pool's local evidence."""
import csv, gzip
from bounds import local_flags
from resolve import source, read_labels, P
from source_grading import norm
def main():
    data=source(('base','zoo'))
    with gzip.open(P/'kim_resolved_rollouts.csv.gz','wt',newline='') as f:
        w=csv.writer(f); w.writerow(['year','problem','model','response_id','label','correct'])
        for b in ('math500','gsm8k'):
            kept=dropped=0
            for i,g,_,rows in read_labels(data,b,False):
                labels=[local_flags(g,r) for _,r in rows]
                if any(x not in flags for flags,(_,r) in zip(labels,rows) for x in r['ans']):
                    dropped+=1; continue
                kept+=1
                for flags,(name,r) in zip(labels,rows):
                    assert sum(flags[x] for x in r['ans'])==r['c']
                    for k,ans in enumerate(r['ans']):
                        w.writerow([b,i,'base' if name=='base' else 'rl',k,norm(ans) or '__EMPTY__',flags[ans]])
            print(b,kept,'fully identified pairs,',dropped,'excluded pairs')
if __name__=='__main__': main()
