#!/usr/bin/env python3
"""Dependency and input preflight. Bayesian check is optional and does not run MCMC."""
import argparse, sys
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--input-dir',default=None)
p.add_argument('--bayesian',action='store_true')
p.add_argument('--vehicle-only',action='store_true',help='Only the vehicle GeoPackage/CSV needed for BYM notebooks')
a=p.parse_args()
errors=[]
try:
    from input_paths import locate
    found=locate(Path(__file__).resolve().parents[1], a.input_dir, required=('gpkg','vehicle') if a.vehicle_only else ('gpkg','vehicle','cellphone'))
    for kind, file in found.items(): print(f'FOUND {kind}: {file}')
except (FileNotFoundError, OSError) as exc:
    errors.append(str(exc))
for name in ['numpy','pandas','scipy','statsmodels','sklearn','geopandas','shapely']:
    try: __import__(name)
    except Exception as exc: errors.append(f'{name} cannot be imported: {exc}')
if a.bayesian:
    for name in ['pymc','pytensor','arviz']:
        try: __import__(name)
        except Exception as exc: errors.append(f'{name} cannot be imported: {exc}')
    if not errors:
        import arviz as az
        if not callable(getattr(az,'summary',None)):
            errors.append('arviz.summary is unavailable: use compatible ArviZ version')
if errors:
    for msg in errors: print('FAIL:',msg,file=sys.stderr)
    sys.exit(1)
print('PASS: inputs and requested dependencies are importable (not a full execution test)')
