#!/usr/bin/env python3
from input_paths import locate
"""Six-outcome NB1/NB2 fits on the final complete-cell sample. No hardcoded paths."""
import argparse,warnings
from pathlib import Path
import geopandas as gpd,numpy as np,pandas as pd,statsmodels.api as sm
from statsmodels.discrete.discrete_model import NegativeBinomial,Poisson
p=argparse.ArgumentParser();p.add_argument('--input-dir',default=None);p.add_argument('--output-dir',default='outputs');a=p.parse_args()
inputs=locate(Path(__file__).resolve().parents[1], a.input_dir);out=Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
g=gpd.read_file(inputs['gpkg'])
for typ,fn,prefix,agg in [('vehicle','vei_sp_2024_clean.csv','v','veiculo_n'),('cellphone','cel_sp_2024_clean.csv','c','celular_n')]:
 cr=pd.read_csv(inputs['vehicle'] if typ=='vehicle' else inputs['cellphone'],sep=';',low_memory=False)
 cr=cr[cr.RUBRICA.isin(['Furto (art. 155)','Roubo (art. 157)'])]
 pts=gpd.GeoDataFrame(cr[['RUBRICA']],geometry=gpd.points_from_xy(cr.LONGITUDE,cr.LATITUDE),crs='EPSG:4326').to_crs(g.crs)
 joined=gpd.sjoin(pts,g[['id','geometry']],predicate='within',how='inner')
 ct=pd.crosstab(joined.id,joined.RUBRICA)
 for typ2,desc in [('theft','Furto (art. 155)'),('robbery','Roubo (art. 157)')]:
  g[prefix+'_'+typ2]=g.id.map(ct.get(desc,pd.Series(dtype=int))).fillna(0).astype(int)
 assert ((g[prefix+'_theft']+g[prefix+'_robbery'])==g[agg]).all(),typ+' subtype reconstruction mismatch'
d=g[g.complete].copy();assert len(d)==45004
assert (int(d.veiculo_n.sum()),int(d.v_theft.sum()),int(d.v_robbery.sum()))==(14705,12172,2533)
assert (int(d.celular_n.sum()),int(d.c_theft.sum()),int(d.c_robbery.sum()))==(58695,36757,21938)
E=['veg_pct','shadow_pct'];C=['infrastructure_index','high_income','streetlight','schools_r500m','transport_hubs_r500m','police_station_r500m','private_parking_r500m','paid_parking_distance','moradores','distancia_marco_zero'];F=E+C
for c in ['class_ARTERIAL','class_COLETORA','class_RODOVIA','class_VIA DE PEDESTRES','class_VTR']:d[c+'_share']=d[c]/d.road_m.replace(0,np.nan)
d['log_road_m']=np.log1p(d.road_m);R=['log_road_m','class_ARTERIAL_share','class_COLETORA_share','class_RODOVIA_share','class_VIA DE PEDESTRES_share','class_VTR_share']
rows=[]
for label,y,cols in [('vehicle_aggregate','veiculo_n',F+R),('vehicle_theft','v_theft',F+R),('vehicle_robbery','v_robbery',F+R),('cellphone_aggregate','celular_n',F),('cellphone_theft','c_theft',F),('cellphone_robbery','c_robbery',F)]:
 raw=d[cols].astype(float);sd=raw.std(ddof=0);assert (sd>0).all();X=sm.add_constant((raw-raw.mean())/sd,has_constant='add');yy=d[y].to_numpy()
 with warnings.catch_warnings():
  warnings.simplefilter('ignore');pr=Poisson(yy,X).fit(method='bfgs',disp=False,maxiter=300)
  for fam in ['nb1','nb2']:
   res=NegativeBinomial(yy,X,loglike_method=fam).fit(start_params=np.r_[pr.params,1. if fam=='nb1' else 5.],method='bfgs',maxiter=800,disp=False,gtol=1e-7)
   assert res.mle_retvals['converged'],(label,fam,'non-convergence')
   rows.append(dict(outcome=label,family=fam.upper(),n=len(d),events=int(yy.sum()),aic=float(res.aic),alpha=float(res.params.iloc[-1]),converged=True))
   print(label,fam,'AIC',res.aic,flush=True)
 pd.DataFrame(rows).to_csv(out/'aic_six_outcomes.csv',index=False)
print('DONE',flush=True)
