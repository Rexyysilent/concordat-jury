"""Reproduce the core results, optionally figures and PDFs, without inference."""
from pathlib import Path
import argparse,json,os,subprocess,sys,time

ROOT=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figures',action='store_true')
    parser.add_argument('--pdf',action='store_true')
    args=parser.parse_args()
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
    jobs=[
        ('refined_certificate',['node','code/verify_threshold_refined.js']),
        ('exact_subset_checks',[sys.executable,'code/check_exact_pool.py']),
        ('finite_collision_checks',[sys.executable,'code/check_finite_collision.py']),
        ('correctness_analysis',[sys.executable,'code/analyze_counts.py']),
        ('answer_plurality_analysis',[sys.executable,'code/analyze_ding_plurality.py']),
    ]
    if args.figures:
        jobs.extend([('threshold_numerics',[sys.executable,'code/threshold_numerics.py']),('figures',[sys.executable,'code/make_figures.py'])])
    status=[]
    for name,cmd in jobs:
        start=time.monotonic()
        with (ROOT/'results'/f'{name}.log').open('w') as log:
            subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
        status.append({'step':name,'passed':True,'seconds':round(time.monotonic()-start,3)})
        print(name+': passed',flush=True)
    if args.pdf:
        subprocess.run([sys.executable, str(ROOT/'code/build_papers.py')],
                       cwd=ROOT, env=env, check=True)
        status.extend({'step':name+'_pdf','passed':True}
                      for name in ['log_concave_voting','collision_aware_voting'])
    (ROOT/'results/reproduction_run.json').write_text(json.dumps(status,indent=2)+'\n')

if __name__=='__main__':main()
