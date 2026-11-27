#!/usr/bin/env python3
"""Reproduce 500/1000/2000-m cluster-robust Wald intervals for vehicle NB1.
The 50-m observation grid is unchanged; only the inference clusters vary.
"""
import argparse, warnings
from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.discrete.discrete_model import NegativeBinomial, Poisson
from statsmodels.stats.sandwich_covariance import cov_cluster
from input_paths import locate

p=argparse.ArgumentParser()
p.add_argument('--input-dir', default=None)
p.add_argument('--output-dir', default='outputs')
a=p.parse_args()
root=Path(__file__).resolve().parents[1]
paths=locate(root,a.input_dir)
out=Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
g=gpd.read_file(paths['gpkg'])
d=g[g.complete].copy()
if len(d)!=45004 or int(d.veiculo_n.sum())!=14705:
    raise ValueError('Analytical sample differs from documented vehicle NB1 sample')
E=['veg_pct','shadow_pct']
C=['infrastructure_index','high_income','streetlight','schools_r500m','transport_hubs_r500m','police_station_r500m','private_parking_r500m','paid_parking_distance','moradores','distancia_marco_zero']
for c in ['class_ARTERIAL','class_COLETORA','class_RODOVIA','class_VIA DE PEDESTRES','class_VTR']:
    d[c+'_share']=d[c]/d.road_m.replace(0,np.nan)
d['log_road_m']=np.log1p(d.road_m)
R=['log_road_m','class_ARTERIAL_share','class_COLETORA_share','class_RODOVIA_share','class_VIA DE PEDESTRES_share','class_VTR_share']
cols=E+C+R
raw=d[cols].astype(float)
if not np.isfinite(raw.to_numpy()).all():raise ValueError('Non-finite covariates')
means=raw.mean();scales=raw.std(ddof=0)
if (scales<=0).any():raise ValueError('Constant covariate')
X=sm.add_constant((raw-means)/scales,has_constant='add')
y=d.veiculo_n.to_numpy()
with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    pr=Poisson(y,X).fit(method='bfgs',disp=False,maxiter=300)
    fit=NegativeBinomial(y,X,loglike_method='nb1').fit(start_params=np.r_[pr.params,1.0],method='bfgs',maxiter=800,disp=False,gtol=1e-7)
if not fit.mle_retvals['converged']:raise RuntimeError('NB1 did not converge')
rows=[]
for block in (500,1000,2000):
    x=np.floor(d.x.to_numpy()/block).astype(np.int64)
    yy=np.floor(d.y.to_numpy()/block).astype(np.int64)
    groups=pd.factorize(pd.MultiIndex.from_arrays([x,yy]))[0]
    cov=cov_cluster(fit,groups)
    se=np.sqrt(np.diag(cov))
    for var in E:
        k=list(X.columns).index(var)
        beta=float(fit.params.iloc[k]/scales[var]); err=float(se[k]/scales[var])
        rows.append(dict(variable=var,block_m=block,clusters=int(np.unique(groups).size),beta=beta,se=err,lo=beta-1.96*err,hi=beta+1.96*err,model='NB1',n=len(d),events=int(y.sum())))
result=pd.DataFrame(rows)
# Published intervals from final NB1 manuscript; rounding tolerance is 1e-6.
expected={(500,'veg_pct'):(-0.005728,-0.002243),(500,'shadow_pct'):(0.002038,0.005336),
          (1000,'veg_pct'):(-0.006180,-0.001790),(1000,'shadow_pct'):(0.001939,0.005436),
          (2000,'veg_pct'):(-0.006888,-0.001083),(2000,'shadow_pct'):(0.001754,0.005620)}
for r in result.itertuples():
    lo,hi=expected[(r.block_m,r.variable)]
    if abs(r.lo-lo)>1.1e-6 or abs(r.hi-hi)>1.1e-6:
        raise AssertionError(f'Published NB1 interval mismatch for {r.block_m}m/{r.variable}: {r.lo}, {r.hi}')
result.to_csv(out/'spatial_cluster_robust_nb1.csv',index=False)
print('PASS: all six published NB1 intervals reproduced within rounding tolerance')
print(result.to_string(index=False))
print('Saved',out/'spatial_cluster_robust_nb1.csv')
