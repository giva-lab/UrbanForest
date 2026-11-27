# Urban vegetation, shadow coverage, and property crime in São Paulo

Reproducible analysis code accompanying *Fine-Scale Spatial Associations Between Urban Vegetation, Shadow Coverage, and Property Crime in São Paulo* (manuscript prepared for Applied Geography).

The analysis uses 50 × 50 m grid cells in São Paulo, with frequentist negative-binomial models (NB1/NB2), spatial cross-validation, cluster-robust inference, and Bayesian spatial BYM–NB1 models.

## Repository contents

- `run.py`: command-line entry point for frequentist fits, spatial CV and spatial robustness.
- `scripts/`: implementations, input discovery, environment checks and numerical comparisons.
- `notebooks/`: full Bayesian BYM–NB1 models for aggregate vehicle crime, theft and robbery.
- `sensitivity/`: Bayesian alternative-prior analyses for aggregate vehicle crime, theft and robbery.
- `expected/`: reference numerical outputs for comparison with newly generated results.

## Input data

Create an `input/` directory at the repository root and place these files in it:

| File | Purpose |
| --- | --- |
| `audit_cells.gpkg` | Analytical spatial grid and covariates |
| `vei_sp_2024_clean.csv` | Vehicle crime records |
| `cel_sp_2024_clean.csv` | Cellphone crime records |

These third-party data files are not redistributed here. The scripts start from the prepared analytical GeoPackage and cleaned crime CSVs; preparing these inputs from raw source datasets is outside this repository. Users need lawful access to matching input files and their variable schema. The code checks expected counts and sample size in relevant stages.

## Frequentist analysis, spatial CV, and robustness

Python 3.11 or a compatible environment is recommended. From the repository root:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/preflight.py
python run.py --stage all
```

The three stages may also be run individually:

```bash
python run.py --stage frequentist
python run.py --stage cv
python run.py --stage robustness
```

Outputs are written to `outputs/` by default. The runner checks the AIC and CV tables against numerical reference outputs in `expected/`; the robustness stage checks its output structure. To compare generated frequentist and CV results again:

```bash
python scripts/verify.py --check all
```

Use `--input-dir PATH` and `--output-dir PATH` with `run.py` to customize locations. Spatial CV may be computationally intensive.

## Bayesian BYM–NB1 models

Install the Bayesian dependencies and start Jupyter from the repository root:

```bash
python -m pip install -r requirements-bayesian.txt
python -m pip install notebook
python scripts/preflight.py --bayesian --vehicle-only
jupyter notebook
```

Run the notebooks:

1. `notebooks/BYM_NB1_aggregate_robbery.ipynb` — aggregate vehicle crime and robbery.
2. `notebooks/BYM_NB1_theft.ipynb` — theft.

The notebooks locate the project root and required vehicle data automatically when Jupyter is started inside the repository. Full sampling uses four chains, 2,000 tuning iterations and 2,000 posterior draws per chain, with `target_accept=0.99`; it can take several hours. Bayesian output files are written to `outputs_bayesian/`.

For optional numerical comparison of generated Bayesian summaries with archived reference results, run:

```bash
python scripts/verify_bayesian_full.py --help
```

## Prior sensitivity

After installing Bayesian dependencies, open and execute:

- `sensitivity/aggregate/BYM_NB1_aggregate_weak_priors.ipynb`
- `sensitivity/theft/BYM_NB1_theft_weak_priors.ipynb`
- `sensitivity/robbery/BYM_NB1_robbery_weak_priors.ipynb`

The sensitivity notebooks locate input files automatically when launched from the repository, or accept a custom `DATA_DIR` in their setup cell. Their outputs are written under `results/prior_sensitivity_weak/`.

## Spatial-block sensitivity

Run notebooks/BYM_NB1_multiescala_500m_2000m_SEM_CSV.ipynb with Jupyter's working directory containing audit_cells_BYM.gpkg and grid_50_model_complete_cases.gpkg. The notebook uses the existing vehicle counts and verifies the analytical sample against the reference grid. Outputs are written to outputs_bayesian_multiscale/. These prepared input files are not bundled.

## Supplementary tables

supplementary/ contains CSV transcriptions of Tables S1–S5 from the final manuscript, at the precision reported there. The raw multiscale output files are not included; S5 provides the manuscript summaries. The robbery weaker-prior environmental, split-Rhat diagnostic and JSON report files are included in expected/. The rank-normalized Rhat and ESS in S4 are manuscript values, distinct from the split-Rhat in the raw CSV. Posterior pickle files are not bundled.

## Reproducibility notes

- The repository provides executable code and numerical reference outputs, not restricted third-party input data.
- Reference results are provided to facilitate comparison; rerunning stochastic MCMC may yield Monte Carlo variation.
- The statistical models estimate associations and do not by themselves establish causal effects.
- The published analysis should be cited when using or adapting this code.
