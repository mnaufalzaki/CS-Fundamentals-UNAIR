<div align="center">

# Feature Extraction & Selection

**Dimensionality reduction with PCA (Feature Extraction) and statistical filter ranking with ANOVA, Pearson, and Spearman (Feature Selection) across medical and education datasets.**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-PCA-F7931E?logo=scikitlearn&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-ANOVA%20%26%20Correlation-8CAAE6?logo=scipy&logoColor=white)

</div>

---

## Overview

This coursework contrasts two complementary ways to reduce feature dimensionality before modeling:

1. **Feature Extraction (`Ekstraksi Fitur/`):** Projects standardized variables into orthogonal **Principal Components (PCA)** while retaining maximum cumulative variance, generating scree plots, 2D PCA projections, and transformed CSV outputs.
2. **Feature Selection (`Seleksi Fitur/`):** Retains original interpretable features by matching the statistical test to the target variable type:
   - **One-way ANOVA (`f_oneway`)** for numerical predictors against a **categorical target** (`Diabetes.csv` -> `Outcome`).
   - **Pearson & Spearman correlation** for numerical/encoded predictors against a **continuous target** (`performance.csv` -> `Performance Index`).

## Methodology Map

```mermaid
flowchart TD
    D1[Diabetes.csv<br/>Categorical target: Outcome] --> FE1[Ekstraksi Fitur: StandardScaler + PCA]
    D1 --> FS1[Seleksi Fitur: One-Way ANOVA]
    D2[performance.csv<br/>Continuous target: Performance Index] --> FE2[Ekstraksi Fitur: StandardScaler + PCA]
    D2 --> FS2[Seleksi Fitur: Pearson & Spearman]
    FE1 & FE2 --> OUT1[Scree Plots · PCA Scatter Plots · Transformed CSVs]
    FS1 & FS2 --> OUT2[Ranked Feature Tables CSV]
```

## PCA Visual Diagnostics

| Diabetes Scree Plot | Diabetes PCA Projection |
|---|---|
| ![Scree Plot Diabetes](Ekstraksi%20Fitur/scree_plot_diabetes.png) | ![PCA Plot Diabetes](Ekstraksi%20Fitur/pca_plot_diabetes.png) |

| Student Performance Scree Plot | Student Performance PCA Projection |
|---|---|
| ![Scree Plot Performance](Ekstraksi%20Fitur/scree_plot_performance.png) | ![PCA Plot Performance](Ekstraksi%20Fitur/pca_plot_performance.png) |

## Datasets

| Dataset | File | Target Variable | Target Type | Applied Techniques |
|---|---|---|---|---|
| **Pima Indians Diabetes** | `Diabetes.csv` | `Outcome` (`0`/`1`) | Categorical | PCA (`ekstraksi_fitur_diabetes.py`), ANOVA (`seleksi_fitur_diabetes.py`) |
| **Student Performance** | `performance.csv` | `Performance Index` | Continuous | PCA, Pearson & Spearman (`seleksi_fitur_performance.py`) |

*Note: Scripts include Excel-formatting cleanup (stripping trailing `.00` artifacts and normalizing decimal commas to dots) prior to analysis.*

## Getting Started

```bash
cd "Feature Extraction & Selection"
pip install pandas numpy matplotlib scikit-learn scipy

# Run Feature Extraction (PCA)
python "Ekstraksi Fitur/ekstraksi_fitur_diabetes.py"

# Run Feature Selection (ANOVA & Correlation)
python "Seleksi Fitur/seleksi_fitur_diabetes.py"
python "Seleksi Fitur/seleksi_fitur_performance.py"
```

## Directory Structure

```text
Feature Extraction & Selection/
├── README.md
├── Diabetes.csv                                   # Medical dataset (semicolon-delimited)
├── performance.csv                                # Student performance dataset
├── Ekstraksi Fitur/
│   ├── ekstraksi_fitur_diabetes.py                # PCA extraction script
│   ├── hasil_pca_diabetes.csv                     # Transformed PCA output
│   ├── scree_plot_diabetes.png                    # Variance explained (Diabetes)
│   ├── pca_plot_diabetes.png                      # 2D PCA scatter (Diabetes)
│   ├── scree_plot_performance.png                 # Variance explained (Performance)
│   └── pca_plot_performance.png                   # 2D PCA scatter (Performance)
└── Seleksi Fitur/
    ├── seleksi_fitur_diabetes.py                  # One-way ANOVA ranking script
    ├── seleksi_fitur_performance.py               # Pearson & Spearman ranking script
    ├── hasil_seleksi_fitur_diabetes.csv           # ANOVA results table
    └── hasil_seleksi_fitur_performance.csv        # Correlation results table
```
