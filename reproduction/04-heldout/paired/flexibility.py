"""Post hoc accuracy-curve sensitivity on Wen's primary split.

Both fits retain the original B1..B3 basis and offset. Both add Bk*q,
then optionally Bk*q². Only the enhanced fit adds the original Bk*t.
The folds, stage-specific coefficients, standardization and penalty are
unchanged. Results use the same fixed-prediction stratified bootstrap.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import predict


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('predictions',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    with args.predictions.open() as source:
        rows = list(csv.DictReader(source))
    for r in rows:
        for key in ('cal_q','cal_t','target'):
            r[key] = float(r[key])

    original_design = predict.design
    results = {}
    for degree in (0,1,2):
        def flexible(q,t,enhanced):
            basis, offset = original_design(q,t,False)
            pieces = [basis*q[:,None]**j for j in range(degree+1)]
            if enhanced:
                pieces.append(basis*t[:,None])
            return np.concatenate(pieces,axis=1),offset

        predict.design = flexible
        for suffix,enhanced in [('q',False),('qt',True)]:
            predictions = predict.run_folds(rows,'loqo',enhanced)
            for row, pred in zip(rows,predictions):
                row['loqo_'+suffix] = pred
        results[str(degree)] = predict.metrics(rows,'loqo',10000)
    predict.design = original_design
    summary = json.dumps(results,indent=2)
    args.output.write_text(summary+'\n')
    print(summary)


if __name__=='__main__':
    main()
