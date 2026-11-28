<div align="center">

# Car Price Prediction

**Used car price estimation benchmarking XGBoost and LightGBM regressors on 8,128 vehicle records, paired with an interactive Streamlit valuation dashboard.**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-R2%200.9839-EB5B2B)
![LightGBM](https://img.shields.io/badge/LightGBM-R2%200.9783-2E7D32)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)

**[Final Report (PDF)](report-car-price-prediction.pdf)** · [Analysis Notebook](car_price_prediction.ipynb) · [Model Metadata](model_metadata.json)

</div>

---

## Overview

This project builds a supervised regression pipeline to predict used car selling prices from 10 vehicle attributes (`year`, `km_driven`, `fuel`, `seller_type`, `transmission`, `owner`, `mileage`, `engine`, `max_power`, `seats`) on the **Car Details v3** dataset (8,128 rows). Two gradient-boosted tree ensembles (**XGBoost** and **LightGBM**) are trained, evaluated, and served inside a Streamlit web app (`streamlit_app.py`).

## Model Benchmark (`model_metadata.json`)

| Model | MAE | RMSE | MAPE (%) | R² | Winner |
|---|---:|---:|---:|---:|:---:|
| **XGBoost Regressor** | **64,021.63** | **105,666.45** | **15.28%** | **0.9839** | Best |
| **LightGBM Regressor** | 73,918.90 | 122,731.96 | 17.81% | 0.9783 | |

## Pipeline Architecture

```mermaid
flowchart LR
    RAW[Car details v3.csv<br/>8,128 used cars] --> CLEAN[Unit Cleaning & Parsing<br/>mileage · engine · max_power]
    CLEAN --> ENC[Label Encoding<br/>fuel · seller_type · transmission · owner]
    ENC --> TRAIN[Model Training<br/>XGBoost vs. LightGBM]
    TRAIN --> EVAL[Regression Diagnostics<br/>MAE · RMSE · MAPE · R² · Residuals]
    EVAL --> APP[Streamlit Valuation App<br/>streamlit_app.py]
```

## Visual Diagnostics

| Model Comparison | Actual vs. Predicted |
|---|---|
| ![Model Evaluation](evaluasi_model.png) | ![Actual vs Predicted](actual_vs_predicted.png) |

| Feature Importance | Residual Plot |
|---|---|
| ![Feature Importance](feature_importance.png) | ![Residual Plot](residual_plot.png) |

Additional EDA plots included in this folder: [`distribusi_harga.png`](distribusi_harga.png), [`distribusi_kategorik.png`](distribusi_kategorik.png), and [`correlation_heatmap.png`](correlation_heatmap.png).

## Getting Started

```bash
cd "Car Price Prediction"
pip install streamlit pandas numpy matplotlib seaborn scikit-learn xgboost lightgbm
streamlit run streamlit_app.py
```

*Note: Trained `.pkl` artifacts are excluded from Git by the root `.gitignore`. Run `car_price_prediction.ipynb` first if you need to regenerate `best_model.pkl`, `xgb_model.pkl`, `lgbm_model.pkl`, and `label_encoders.pkl`.*

## Directory Structure

```text
Car Price Prediction/
├── README.md                        # Project overview & benchmark summary
├── streamlit_app.py                 # Interactive Streamlit valuation dashboard
├── car_price_prediction.ipynb       # EDA, preprocessing, training, and evaluation notebook
├── Car details v3.csv               # Used car dataset (8,128 records)
├── model_metadata.json              # Feature list, encoder classes, and benchmark metrics
├── report-car-price-prediction.pdf  # Complete coursework report
├── evaluasi_model.png               # XGBoost vs. LightGBM metric comparison
├── actual_vs_predicted.png          # Scatter plot of actual vs. predicted prices
├── feature_importance.png           # Top predictive vehicle attributes
├── residual_plot.png                # Error residual distribution
├── correlation_heatmap.png          # Numerical feature correlation matrix
├── distribusi_harga.png             # Selling price distribution
└── distribusi_kategorik.png         # Categorical feature breakdown
```
