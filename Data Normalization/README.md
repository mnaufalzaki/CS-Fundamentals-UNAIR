<div align="center">

# Data Normalization

**Comparative preprocessing script evaluating Min-Max Scaling, Z-Score Standardization, and Robust Scaling across healthcare and retail datasets.**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Preprocessing-F7931E?logo=scikitlearn&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-Data%20Cleaning-150458?logo=pandas&logoColor=white)

</div>

---

## Overview

Distance-based and gradient-based machine learning models are sensitive to differences in feature magnitude. `TugasTM2.py` demonstrates missing-value imputation and side-by-side feature scaling using three standard `scikit-learn` scalers on two semicolon-delimited datasets: **Lung Cancer Prediction** and **Shopping Mall Customers**.

## Scaling Methods Compared

| Method | `scikit-learn` Class | Formula | Best Use Case |
|---|---|---|---|
| **Min-Max Scaling** | `MinMaxScaler` | `(x - min) / (max - min)` | Bounded `[0, 1]` range when outliers are minimal. |
| **Z-Score Standardization** | `StandardScaler` | `(x - mean) / std` | Zero-mean, unit-variance features for linear models, PCA, and neural networks. |
| **Robust Scaling** | `RobustScaler` | `(x - median) / IQR` | Skewed numerical distributions containing extreme outliers. |

## Datasets & Preprocessing Steps

| Dataset | File | Preprocessing in `TugasTM2.py` |
|---|---|---|
| **Lung Cancer Prediction** | `Lung Cancer Prediction.csv` | Semicolon-delimited load, whitespace header cleanup, drops `LUNG_CANCER` & `GENDER`, scales remaining numerical columns. |
| **Shopping Mall Customers** | `Shopping.csv` | Semicolon-delimited load, mean imputation on `Age`, `Annual Income (k$)`, and `Spending Score (1-100)`, drops `CustomerID` & `Genre`, scales numerical columns. |

## Getting Started

```bash
cd "Data Normalization"
pip install pandas scikit-learn
python TugasTM2.py
```

## Directory Structure

```text
Data Normalization/
├── README.md                    # Project overview
├── TugasTM2.py                  # Normalization & imputation script
├── Lung Cancer Prediction.csv   # Healthcare dataset (semicolon-delimited)
└── Shopping.csv                 # Retail customer dataset (semicolon-delimited)
```
