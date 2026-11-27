from input_paths import locate
import os
os.environ['OPENBLAS_NUM_THREADS']='1'; os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import warnings
import geopandas as gpd, pandas as pd, numpy as np, statsmodels.api as sm
from sklearn.cluster import KMeans
from scipy.spatial import cKDTree
from scipy.special import gammaln
from statsmodels.discrete.discrete_model import NegativeBinomial,Poisson
import argparse
p=argparse.ArgumentParser()
p.add_argument('--input-dir',default=None)
p.add_argument('--output-dir',default='outputs')
a=p.parse_args()
inputs=locate(Path(__file__).resolve().parents[1], a.input_dir, required=('gpkg',)); OUT=Path(a.output_dir).resolve(); OUT.mkdir(parents=True,exist_ok=True)
g=gpd.read_file(inputs['gpkg']); d=g[g.complete].copy().reset_index(drop=True)
E=['veg_pct','shadow_pct']; C=['infrastructure_index','high_income','streetlight','schools_r500m','transport_hubs_r500m','police_station_r500m','private_parking_r500m','paid_parking_distance','moradores','distancia_marco_zero']; F=E+C
for c in ['class_ARTERIAL','class_COLETORA','class_RODOVIA','class_VIA DE PEDESTRES','class_VTR']: d[c+'_share']=d[c]/d.road_m.replace(0,np.nan)
d['log_road_m']=np.log1p(d.road_m)
R=['log_road_m','class_ARTERIAL_share','class_COLETORA_share','class_RODOVIA_share','class_VIA DE PEDESTRES_share','class_VTR_share']
xy=d[['x','y']].to_numpy(); fold=KMeans(n_clusters=5,random_state=42,n_init=20).fit_predict(xy); y=d.veiculo_n.to_numpy(); rows=[]
for k in range(5):
    te=fold==k; dist=cKDTree(xy[te]).query(xy)[0]; tr=(~te)&(dist>300)
    for spec,cols in [('ten_control',F),('road_adjusted',F+R)]:
        raw=d[cols].astype(float); m=raw[tr].mean(); s=raw[tr].std(ddof=0).replace(0,1)
        X=sm.add_constant((raw-m)/s,has_constant='add')
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            pois=Poisson(y[tr],X.loc[tr]).fit(method='bfgs',disp=False,maxiter=300)
            res=NegativeBinomial(y[tr],X.loc[tr],loglike_method='nb1').fit(start_params=np.r_[pois.params,1.],method='bfgs',maxiter=800,disp=False,gtol=1e-7)
        eta=X.loc[te].to_numpy()@res.params.iloc[:-1].to_numpy(); mu=np.exp(eta); alpha=float(res.params.iloc[-1]); yt=y[te]; rr=mu/alpha
        ll=gammaln(yt+rr)-gammaln(rr)-gammaln(yt+1)-rr*np.log1p(alpha)+yt*(np.log(alpha)-np.log1p(alpha))
        rows.append(dict(fold=k,spec=spec,n_train=int(tr.sum()),n_test=int(te.sum()),logscore=float(ll.mean()),obs=float(yt.mean()),pred=float(mu.mean()),converged=bool(res.mle_retvals['converged'])))
        print(k,spec,'score',round(ll.mean(),12),'converged',res.mle_retvals['converged'],flush=True)
        pd.DataFrame(rows).to_csv(OUT/'nb1_cv_reproduced.csv',index=False)
print('MEANS',pd.DataFrame(rows).groupby('spec').logscore.mean().to_dict(),flush=True)
