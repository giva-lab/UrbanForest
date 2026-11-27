#!/usr/bin/env python3
"""Independent, strict comparison of full BYM-NB1 outputs against archived reference.

A PASS means agreement within declared Monte Carlo tolerances, not bitwise identity.
No file in expected/ is modified. Missing or nonfinite results cause FAIL.
"""
import argparse
import json
import math
from pathlib import Path
import pandas as pd

OUTCOMES={"aggregate":14705,"theft":12172,"robbery":2533}
ENV_COLS=["mean","q2.5","q97.5","nonspatial_beta"]
# Monte Carlo differences are expected between independent chains. Tolerances
# are conservative screening bounds, NOT a substitute for convergence checks.
ABS_ENV=0.0015
ABS_NB1=0.0001
ABS_MORAN=0.025
RHAT_MAX=1.05

def fail(msg, failures):
    failures.append(msg)

def check(label, root, reference, failures, warnings):
    op=root/label
    ep=reference/label
    out={"outcome":label,"checks":{},"differences":{}}
    required=["_environmental.csv","_diagnostics.csv","_ESS_completo.csv","_report.json"]
    for suffix in required:
        if not (root/(label+suffix)).is_file(): fail(f"{label}: missing output {label+suffix}",failures)
        if not (reference/(label+suffix)).is_file(): fail(f"{label}: missing reference {label+suffix}",failures)
    if any(not (root/(label+s)).is_file() or not (reference/(label+s)).is_file() for s in required): return out
    env=pd.read_csv(root/(label+'_environmental.csv')).set_index('parameter')
    ref=pd.read_csv(reference/(label+'_environmental.csv')).set_index('parameter')
    for name in ['vegetation','shadow']:
        if name not in env.index or name not in ref.index:
            fail(f'{label}: missing environmental parameter {name}',failures);continue
        for col in ENV_COLS:
            if col not in env.columns or col not in ref.columns:
                fail(f'{label}: missing environmental column {col}',failures);continue
            a=float(env.loc[name,col]);b=float(ref.loc[name,col])
            tol=ABS_NB1 if col=='nonspatial_beta' else ABS_ENV
            delta=a-b
            out['differences'][f'{name}.{col}']={'observed':a,'reference':b,'difference':delta,'tolerance':tol}
            if not (math.isfinite(a) and math.isfinite(b) and abs(delta)<=tol):
                fail(f'{label}: {name}.{col}: {a:.8g} vs {b:.8g} (delta {delta:.5g}, tolerance {tol})',failures)
        lo=float(env.loc[name,'q2.5']);hi=float(env.loc[name,'q97.5']);mu=float(env.loc[name,'mean'])
        if not lo<=mu<=hi: fail(f'{label}: invalid interval for {name}',failures)
    with open(root/(label+'_report.json'),encoding='utf8') as f: rep=json.load(f)
    with open(reference/(label+'_report.json'),encoding='utf8') as f: expected=json.load(f)
    if rep.get('outcome')!=label: fail(f'{label}: report outcome mismatch',failures)
    if rep.get('events')!=OUTCOMES[label]: fail(f'{label}: unexpected event count',failures)
    if rep.get('events')!=expected.get('events'): fail(f'{label}: event count differs from reference',failures)
    if rep.get('divergences')!=0: fail(f'{label}: divergences={rep.get("divergences")}',failures)
    moran=float(rep.get('residual_moran_70_72m',float('nan')))
    old=float(expected.get('residual_moran_70_72m',float('nan')))
    out['differences']['residual_moran']={'observed':moran,'reference':old,'difference':moran-old,'tolerance':ABS_MORAN}
    if not (math.isfinite(moran) and abs(moran-old)<=ABS_MORAN): fail(f'{label}: Moran I differs beyond tolerance',failures)
    diag=pd.read_csv(root/(label+'_diagnostics.csv'))
    if 'split_rhat' not in diag.columns: fail(f'{label}: missing split_rhat',failures)
    else:
        rhat=pd.to_numeric(diag['split_rhat'],errors='coerce')
        if rhat.isna().any() or (rhat>RHAT_MAX).any(): fail(f'{label}: split Rhat nonfinite or >{RHAT_MAX}',failures)
        if (rhat>1.01).any(): warnings.append(f'{label}: some split Rhat values exceed 1.01; inspect latent scale parameters')
    ess=pd.read_csv(root/(label+'_ESS_completo.csv'))
    for col in ['ess_bulk','ess_tail','r_hat']:
        if col not in ess.columns: fail(f'{label}: missing ESS diagnostic {col}',failures)
        elif not pd.to_numeric(ess[col],errors='coerce').notna().all(): fail(f'{label}: nonfinite ESS diagnostic {col}',failures)
    if all(c in ess.columns for c in ['ess_bulk','r_hat']):
        ess_bulk=pd.to_numeric(ess['ess_bulk']);rh=pd.to_numeric(ess['r_hat'])
        out['checks']['min_ess_bulk']=float(ess_bulk.min())
        out['checks']['max_rhat']=float(rh.max())
        if (rh>RHAT_MAX).any(): fail(f'{label}: ArviZ Rhat >{RHAT_MAX}',failures)
        if (ess_bulk<400).any(): warnings.append(f'{label}: some ESS bulk values below 400; inspect affected parameters')
    out['checks']['divergences']=rep.get('divergences')
    out['checks']['events']=rep.get('events')
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--results',default='outputs_bayesian')
    p.add_argument('--expected',default='expected')
    p.add_argument('--report',default='outputs_bayesian/full_validation_report.json')
    p.add_argument('--outcomes',nargs='+',choices=list(OUTCOMES),default=list(OUTCOMES))
    p.add_argument('--strict-convergence',action='store_true',help='Fail if any convergence warning is raised; recommended before publication')
    args=p.parse_args()
    results=Path(args.results);expected=Path(args.expected)
    failures=[];warnings=[]
    details=[check(label,results,expected,failures,warnings) for label in args.outcomes]
    if args.strict_convergence and warnings:
        failures.extend('convergence: '+w for w in warnings)
    report={'status':'FAIL' if failures else 'PASS','scope':'full MCMC numerical agreement within explicit tolerances; NOT raw-data preprocessing reproduction','outcomes':args.outcomes,'thresholds':{'environmental_abs':ABS_ENV,'nonspatial_abs':ABS_NB1,'moran_abs':ABS_MORAN,'max_rhat':RHAT_MAX},'details':details,'warnings':warnings,'failures':failures}
    path=Path(args.report);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    print(json.dumps({'status':report['status'],'warnings':warnings,'failures':failures,'report':str(path)},indent=2,ensure_ascii=False))
    raise SystemExit(1 if failures else 0)
if __name__=='__main__': main()
