"""Direct single and seven-vote accuracy, resampling questions within competition."""
import collections, csv, gzip, sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT.parent/'paired'))
from predict import plurality7
STAGES=('base','rl')
def main():
    with gzip.open(ROOT/'kim_integer_rollouts.csv.gz','rt') as file: calls=list(csv.DictReader(file))
    boot_rng=np.random.default_rng(47291)
    for key in ('label','label_separate'):
        counts=collections.defaultdict(collections.Counter)
        for row in calls:
            label='__CORRECT__' if row['correct']=='1' else row[key]
            counts[row['year'],row['problem'],row['model']][label]+=1
        rows=[]
        for (bench,id,stage),count in sorted(counts.items()):
            n=count.total()
            right=count.pop('__CORRECT__',0)
            q=right/n
            seven=float(plurality7(right,count.values()))
            rows.append(dict(benchmark=bench,question=int(id),stage=stage,q=q,seven=seven,gain=seven-q))
        with (ROOT/f'direct_{key}.csv').open('w',newline='') as file:
            writer=csv.DictWriter(file,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
        benchmarks=('aime24','amc23')
        vectors={}
        picks={}
        for bench in benchmarks:
            vectors[bench]=np.stack([np.array([[r['q'],r['seven'],r['gain']] for r in rows if r['benchmark']==bench and r['stage']==arm]) for arm in STAGES],axis=1)
            m=len(vectors[bench])
            picks[bench]=boot_rng.integers(m,size=(10000,m))
        for bs in (benchmarks[:1],benchmarks[1:],benchmarks):
            arr=np.concatenate([vectors[b] for b in bs])
            est=arr.mean(axis=0)
            dif=arr[:,1]-arr[:,0]
            boot=np.concatenate([(vectors[b][:,1]-vectors[b][:,0])[picks[b]] for b in bs],axis=1).mean(axis=1)
            print(key,','.join(bs),'rows',len(arr))
            print('  base|rl one,seven,gain',np.round(est*100,4).tolist())
            print('  RL-base one,seven,gain',np.round(100*dif.mean(axis=0),4).tolist(),'CI',np.round(100*np.quantile(boot,[.025,.975],axis=0),4).tolist())
if __name__=='__main__': main()
