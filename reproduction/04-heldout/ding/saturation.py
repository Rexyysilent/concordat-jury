"""Sensitivity replacing the q-grid by exact calibration-count categories.
Run after heldout.py, from the same directory, with OPENBLAS_NUM_THREADS=1.
"""
import csv
from pathlib import Path
import numpy as np
from heldout import crossfit, hats, TKNOTS

def main():
    folder=Path(__file__).resolve().parent
    data=list(csv.DictReader((folder/'predictions.csv').open()))
    metrics=[]
    for seed in sorted({r['seed'] for r in data}):
        rr=[r for r in data if r['seed']==seed]
        c=np.array([int(r['cal_correct']) for r in rr])
        t=np.array([float(r['collision_shrunk']) for r in rr])
        y=np.array([float(r['heldout_gain']) for r in rr])
        b=np.array([r['benchmark'] for r in rr]); f=np.array([int(r['fold']) for r in rr])
        x=np.eye(26)[c]
        z=hats(t,TKNOTS)-hats(np.array([.5]),TKNOTS)
        x_t=np.column_stack([x,np.einsum('ij,ik->ijk',x,z).reshape(len(x),-1)])
        preds=np.column_stack([crossfit(xx,y,f,b) for xx in [x,x_t]])
        metrics.append((preds-y[:,None])**2)
        print(seed,*(100*np.sqrt(metrics[-1].mean(axis=0))))
    print("all",*(100*np.sqrt(np.concatenate(metrics).mean(axis=0))))

if __name__=="__main__":main()
