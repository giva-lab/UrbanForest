
# UrbanForest

Repository hosting urban vegetation datasets and reproducibility materials for research conducted in São Paulo, Brazil.

## 🌳 Urban Forest Mapping

This repository hosts the datasets generated for the article **"Generating Urban Forest Datasets from Satellite Imagery: Application to the City of São Paulo"**.

Data were produced using CBERS-4A imagery and open-source tools, providing accurate and reproducible information on urban green cover distribution.

## 🔬 Urban Vegetation, Shadow Coverage, and Property Crime

This repository also hosts the reproducibility materials for the manuscript:

**"Fine-Scale Spatial Associations Between Urban Vegetation, Shadow Coverage, and Property Crime in São Paulo"**

The study investigates fine-scale spatial associations between satellite-derived vegetation, shadow coverage, and property crime across 26 central districts of São Paulo, using a 50 × 50 m grid.

The computational materials include:

- Frequentist negative-binomial regression models.
- Road-network-adjusted analyses.
- Spatial cross-validation.
- Bayesian spatial negative-binomial models (BYM–NB1).
- Bayesian prior-sensitivity analyses.
- Spatial sensitivity analyses using 500 m, 1 km, and 2 km blocks for aggregated vehicle crime.
- Complementary analyses of cellphone crime.
- Reference results and Supplementary Tables S1–S5.
- Computational environment requirements and execution instructions.

All crime analysis materials are available in:

➡️ [`crime_analysis/`](crime_analysis/)

Execution instructions are provided in [`crime_analysis/README.txt`](crime_analysis/README.txt).

Third-party source data required for full reproduction are not redistributed in this repository.

## 📂 Repository Structure

| Directory or file | Description |
|---|---|
| [`data/`](data/) | Urban forest datasets |
| [`docs/`](docs/) | Dataset documentation and metadata |
| [`crime_analysis/`](crime_analysis/) | Crime analysis reproducibility materials |
| [`crime_analysis/scripts/`](crime_analysis/scripts/) | Statistical analysis scripts |
| [`crime_analysis/notebooks/`](crime_analysis/notebooks/) | Computational notebooks |
| [`crime_analysis/sensitivity/`](crime_analysis/sensitivity/) | Prior and spatial sensitivity analyses |
| [`crime_analysis/expected/`](crime_analysis/expected/) | Reference results and model diagnostics |
| [`crime_analysis/supplementary/`](crime_analysis/supplementary/) | Supplementary Tables S1–S5 |
| [`crime_analysis/requirements.txt`](crime_analysis/requirements.txt) | Computational dependencies |
| [`crime_analysis/requirements-bayesian.txt`](crime_analysis/requirements-bayesian.txt) | Bayesian modeling dependencies |
| [`crime_analysis/run.py`](crime_analysis/run.py) | Analysis execution script |
| [`LICENSE`](LICENSE) | Repository license |

## 📖 Citation

If you use the Urban Forest dataset, please cite:

> Normando Amazonas, Rogério Negri, and Luis Gustavo Nonato. “Generating Urban Forest Datasets from Satellite Imagery: Application to the City of São Paulo”. In: Conf. on Graphics, Patterns and Images (SIBGRAPI). 2025, pp. 1–6.

The manuscript associated with the crime analysis materials is:

> Normando Amazonas, Rogério Negri, and Luis Gustavo Nonato. “Fine-Scale Spatial Associations Between Urban Vegetation, Shadow Coverage, and Property Crime in São Paulo”. Manuscript.

## 📜 License

The Urban Forest dataset is released under the [Creative Commons Zero v1.0 Universal (CC0 1.0)](https://creativecommons.org/publicdomain/zero/1.0/) license.

**Note:** While CC0 allows free use, sharing, and modification without restriction, we recommend citing the corresponding article when using the datasets.

Third-party source data used in the crime analysis are subject to the terms and conditions of their respective data providers and are not redistributed as part of the reproducibility materials.

## 📬 Contact

For questions regarding the datasets, reproducibility materials, or associated research, please contact:

- **Normando Amazonas** – University of São Paulo (USP), ICMC – normandoamazonas@usp.br
- **Prof. Dr. Rogério Negri** – São Paulo State University (UNESP), ICT – rogerio.negri@unesp.br
- **Prof. Dr. Luis Gustavo Nonato** – University of São Paulo (USP), ICMC – gnonato@icmc.usp.br
