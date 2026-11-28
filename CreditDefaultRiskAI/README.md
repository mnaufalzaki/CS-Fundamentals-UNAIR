<div align="center">

# Credit Default Risk AI

**End-to-end credit card default risk modeling and interactive Streamlit dashboard comparing Deep Neural Networks (MLP) and Hybrid PCA-DNN pipelines.**

![Python 3.10-3.12](https://img.shields.io/badge/Python-3.10--3.12-3776AB?logo=python&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-Keras-FF6F00?logo=tensorflow&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-PCA%20%26%20SMOTE-F7931E?logo=scikitlearn&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Prediction%20History-003B57?logo=sqlite&logoColor=white)

</div>

---

## Overview

Credit Default Risk AI predicts whether a credit card client will default in the following month (`0` = Non-default, `1` = Default) using the **UCI Credit Card Default** dataset (29,965 cleaned records, 23 features).

Because credit default datasets are heavily imbalanced (77.87% non-default vs. 22.13% default), the project benchmarks a standard **Deep Neural Network (MLP)** against a **Hybrid PCA-DNN** pipeline across three chronological/stratified split ratios (`80/20`, `75/25`, `70/30`) with leakage-safe **SMOTE** resampling, then exposes the winning model through a 7-page Streamlit dashboard backed by SQLite prediction logging.

## Experiment Summary & Best Model

| Metric | Value (Best Model: Hybrid PCA-DNN, 70/30 Split) |
|---|---|
| **Dataset Size** | 29,965 rows, 23 features, 0 missing values |
| **Class Balance** | 23,335 Non-default (77.87%) vs. 6,630 Default (22.13%) |
| **Accuracy** | `0.7874` |
| **Precision** | `0.5186` |
| **Recall (Default)** | `0.5455` |
| **F1-Score** | `0.5317` |
| **ROC-AUC** | `0.7703` |

### Model Selection Priority

Because accuracy alone is misleading under class imbalance, `src/train.py` selects the winning artifact strictly in this order:
1. Highest **F1-score**
2. Highest **default-class recall**
3. Highest **precision**
4. Highest **accuracy**
5. Lowest **validation loss**

## System Architecture

```mermaid
flowchart LR
    RAW[UCI Credit Default CSV<br/>29,965 rows x 23 features] --> LOAD[data_loader.py<br/>Header cleanup & numeric cast]
    LOAD --> SPLIT[Train / Test Split<br/>80/20 · 75/25 · 70/30]
    SPLIT --> SCALE[StandardScaler<br/>fit on train only]
    SCALE --> SMOTE[SMOTE Resampling<br/>train split only]
    SMOTE --> M1[Pipeline A: DNN / MLP]
    SMOTE --> PCA[PCA Feature Extraction] --> M2[Pipeline B: Hybrid PCA-DNN]
    M1 & M2 --> EVAL[evaluate.py<br/>F1-first model selection]
    EVAL --> ART[Saved Artifacts<br/>best_model.keras · scaler.pkl · pca.pkl]
    ART --> APP[Streamlit Dashboard<br/>7 pages + 23-feature form]
    APP <--> DB[(SQLite<br/>Prediction History)]
```

## Key Features

- **Leakage-safe preprocessing:** `StandardScaler`, `PCA`, and `SMOTE` are fitted strictly on training partitions after splitting.
- **UCI header normalization:** `src/data_loader.py` automatically detects the embedded Excel header row (`ID, LIMIT_BAL, ..., default payment next month`), drops `ID`, renames the target to `default_status`, and casts all 23 features to numeric types.
- **7-page Streamlit dashboard (`app.py`):**
  - *Home* & *Dataset*: schema summary and class imbalance breakdown.
  - *Preprocessing* & *Feature Extraction*: scaling, SMOTE balance, and PCA explained variance.
  - *Model Evaluation*: cross-split comparison tables and charts.
  - *Risk Prediction*: 23-feature single-customer scoring form with default probability and decision recommendation.
  - *Prediction History*: persistent SQLite log of past dashboard inferences.

## Installation & Usage

**Prerequisite:** Python `3.10` to `3.12` (for TensorFlow compatibility).

```bash
cd CreditDefaultRiskAI
pip install -r requirements.txt
```

### 1. Train & Evaluate Models

```bash
python src/train.py
```

Training generates artifacts (excluded from Git via `.gitignore` to keep the repository lightweight):
- `models/best_model.keras`, `models/scaler.pkl`, `models/pca.pkl` (when PCA wins), `models/model_metadata.json`, `models/feature_columns.json`
- `outputs/tables/evaluation_results.csv`, `outputs/figures/*`, `outputs/reports/experiment_summary.md`

### 2. Launch the Dashboard

```bash
streamlit run app.py
```

## Directory Structure

```text
CreditDefaultRiskAI/
├── app.py                             # 7-page Streamlit dashboard
├── requirements.txt                   # Python dependencies
├── data/
│   ├── raw/                           # UCI Credit Card Default CSV
│   └── processed/                     # Generated preprocessed splits (gitignored)
├── notebooks/
│   └── exploration_and_training.ipynb # Exploratory analysis notebook
├── src/
│   ├── config.py                      # Paths and experiment configuration
│   ├── data_loader.py                 # CSV cleaning & header normalization
│   ├── preprocessing.py               # Scaling, SMOTE, and train/test splitting
│   ├── model_dnn.py                   # Standard MLP architecture
│   ├── model_pca_dnn.py               # Hybrid PCA-DNN architecture
│   ├── train.py                       # End-to-end training & model selection
│   ├── evaluate.py                    # Metrics and evaluation tables
│   ├── export_all_charts.py           # Chart export utilities
│   ├── predict.py                     # Single-customer inference pipeline
│   ├── database.py                    # SQLite prediction history layer
│   └── utils.py                       # Shared helpers
├── models/                            # Saved Keras/pickle artifacts (gitignored)
├── outputs/                           # Tables, figures, and experiment_summary.md
├── database/                          # Runtime SQLite database (gitignored)
└── poster/                            # Academic poster materials
```

## Tech Stack

| Layer | Tools |
|---|---|
| **Deep Learning & ML** | TensorFlow / Keras, scikit-learn, imbalanced-learn (SMOTE) |
| **Dashboard & Charts** | Streamlit, Plotly, Matplotlib, Seaborn |
| **Data & Storage** | pandas, NumPy, SQLite |
