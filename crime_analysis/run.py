#!/usr/bin/env python3
import argparse,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--input-dir',default=None);p.add_argument('--output-dir',default='outputs');p.add_argument('--stage',choices=['cv','frequentist','robustness','all'],default='all');a=p.parse_args()
input_dir=Path(a.input_dir) if a.input_dir else None
if input_dir is not None and not input_dir.is_absolute(): input_dir=(root/input_dir).resolve()
output_dir=Path(a.output_dir); output_dir=(root/output_dir).resolve() if not output_dir.is_absolute() else output_dir
for stage,script,check in [('frequentist','frequentist.py','aic'),('cv','cv_nb1.py','cv'),('robustness','robustness_nb1.py',None)]:
 if a.stage not in ('all',stage):continue
 outfile=output_dir/({'frequentist':'aic_six_outcomes.csv','cv':'nb1_cv_reproduced.csv','robustness':'spatial_cluster_robust_nb1.csv'}[stage])
 if outfile.exists(): outfile.unlink()
 subprocess.run([sys.executable,str(root/'scripts'/script),*(['--input-dir',str(input_dir)] if input_dir is not None else []),'--output-dir',str(output_dir)],check=True)
 if check:
  subprocess.run([sys.executable,str(root/'scripts/verify.py'),'--output-dir',str(output_dir),'--check',check],check=True)
 else:
  import pandas as pd
  z=pd.read_csv(outfile)
  assert len(z)==6 and set(z.block_m)=={500,1000,2000} and z[['beta','se','lo','hi']].notna().all().all() and (z.se>0).all()
print('PASS: completed selected deterministic stages')
