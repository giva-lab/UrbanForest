#!/usr/bin/env python3
"""Fail-closed numerical checks. Missing files, duplicate folds, and drift are errors."""
from pathlib import Path
import argparse,sys,numpy as np,pandas as pd
p=argparse.ArgumentParser();p.add_argument('--output-dir',default='outputs');p.add_argument('--expected-dir',default=str(Path(__file__).resolve().parents[1]/'expected'));p.add_argument('--check',choices=['cv','aic','all'],default='all');a=p.parse_args()
out=Path(a.output_dir);exp=Path(a.expected_dir); errors=[]
def read(path):
 if not path.is_file(): errors.append(f'MISSING {path}');return None
 try:return pd.read_csv(path)
 except Exception as exc:errors.append(f'UNREADABLE {path}: {exc}');return None
if a.check in ('cv','all'):
 x=read(out/'nb1_cv_reproduced.csv');e=read(exp/'nb1_cv.csv')
 if x is not None and e is not None:
  if len(x)!=10 or len(e)!=10 or e.duplicated(['fold','spec']).any() or x.duplicated(['fold','spec']).any() or set(map(tuple,x[['fold','spec']].itertuples(index=False,name=None))) != {(k,s) for k in range(5) for s in ('ten_control','road_adjusted')}:errors.append('CV fold/spec completeness or uniqueness failure')
  else:
   q=e.merge(x,on=['fold','spec'],how='outer',indicator=True,suffixes=('_ref','_new'),validate='one_to_one')
   if (q._merge!='both').any():errors.append('CV keys mismatch')
   else:
    for c in ['n_train','n_test','logscore','obs','pred']:
     if not (np.isfinite(pd.to_numeric(q[c+'_ref'],errors='coerce')).all() and np.isfinite(pd.to_numeric(q[c+'_new'],errors='coerce')).all() and np.allclose(q[c+'_ref'],q[c+'_new'],rtol=1e-5,atol=1e-6,equal_nan=False)):errors.append('CV drift: '+c)
    if not x.converged.astype(str).str.lower().eq('true').all():errors.append('CV did not converge')
if a.check in ('aic','all'):
 x=read(out/'aic_six_outcomes.csv');e=read(exp/'key_aic_comparison.csv')
 if x is not None and e is not None:
  if len(x)!=12 or len(e)!=6 or e.model.duplicated().any() or x.duplicated(['outcome','family']).any() or not x.converged.astype(str).str.lower().eq('true').all():errors.append('AIC output incomplete/duplicates/nonconverged')
  else:
   mapping={'vehicle_aggregate':'vehicle_road','vehicle_theft':'vehicle_theft','vehicle_robbery':'vehicle_robbery','cellphone_aggregate':'cell_10','cellphone_theft':'cell_theft','cellphone_robbery':'cell_robbery'}
   if set(map(tuple,x[['outcome','family']].itertuples(index=False,name=None))) != {(o,f) for o in mapping for f in ('NB1','NB2')}:errors.append('AIC outcome/family mismatch')
   if not (x.n.eq(45004).all() and x.events.eq(x.outcome.map({'vehicle_aggregate':14705,'vehicle_theft':12172,'vehicle_robbery':2533,'cellphone_aggregate':58695,'cellphone_theft':36757,'cellphone_robbery':21938})).all()):errors.append('AIC sample/event counts mismatch')
   if not (np.isfinite(x.aic).all() and np.isfinite(x.alpha).all() and (x.alpha>0).all()):errors.append('AIC nonfinite or invalid dispersion')
   for _,r in x.iterrows():
    match=e[e.model==mapping.get(r.outcome,'__INVALID__')]
    if len(match)!=1:errors.append('Missing reference for '+str(r.outcome));continue
    col='AIC_'+r.family
    if not np.isfinite(r.aic) or not np.isfinite(float(match.iloc[0][col])) or not np.isclose(r.aic,float(match.iloc[0][col]),rtol=0,atol=0.05):errors.append('AIC mismatch '+str(r.outcome)+' '+str(r.family))
if errors:
 for e in errors:print('FAIL',e,file=sys.stderr)
 sys.exit(1)
print('PASS: requested deterministic checks complete')
