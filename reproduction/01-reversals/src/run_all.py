"""Reproduce the research results, or verify archived certificates only."""
from __future__ import annotations
import argparse,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main() -> None:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--verify-only',action='store_true',help='Use only the standard-library rational checker.')
    args=p.parse_args()
    jobs=[['verify_certificates.py']] if args.verify_only else [
        ['run_exact.py'],['run_grid.py'],['run_simulation.py'],
        ['run_simulation.py','--seed-start','20261919','--prefix','replication'],
        ['verify_certificates.py'],['make_figures.py']]
    for job in jobs:
        command=[sys.executable,str(ROOT/'src'/job[0]),*job[1:]]
        print('\nRUN:', ' '.join(command),flush=True)
        subprocess.run(command,cwd=ROOT,check=True)
    print('\nAll requested steps completed.')
if __name__=='__main__':
    main()
