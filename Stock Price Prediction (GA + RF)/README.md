<div align="center">

# BBCA Stock Price Direction Prediction (GA + Random Forest)

**Quantitative ML pipeline predicting daily price direction of BBCA (Bank Central Asia) using a custom Genetic Algorithm for feature selection, Random Forest classification, and decision threshold tuning.**

![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Random%20Forest-F7931E?logo=scikitlearn&logoColor=white)
![yfinance](https://img.shields.io/badge/Data-Yahoo%20Finance-6001D2)
![Optimization: GA](https://img.shields.io/badge/Feature%20Selection-Genetic%20Algorithm-2E7D32)

**[Detailed Research Log](DOCUMENTATION.md)** · [CLI Execution Log](experiment_log.md) · [CSV Metrics](output/data/) · [Generated Charts](output/charts/)

</div>

---

## Overview

Predicting daily equity direction on emerging-market blue chips like **BBCA (Bank Central Asia)** is noisy: feeding dozens of correlated technical indicators directly into a classifier leads to overfitting and costly false-positive buy signals.

This pipeline pairs a **custom Genetic Algorithm (GA)** with **Time-Series Cross-Validation**, **Random Forest**, and **post-hoc decision threshold tuning** to prune 96 engineered technical features down to compact, high-signal subsets while benchmarking stability across `80/20`, `75/25`, and `70/30` chronological splits (2018-02-01 to 2026-06-25).

## Pipeline Architecture

```mermaid
flowchart LR
    DATA[BBCA Daily OHLCV<br/>Yahoo Finance 2018-2026] --> FE[Technical Indicators<br/>96 lagged features: RSI, MACD, BB, etc.]
    FE --> SPLIT[Chronological Splits<br/>80/20 · 75/25 · 70/30]
    SPLIT --> GA[Custom Genetic Algorithm<br/>Binary feature-mask evolution]
    GA --> RF[Random Forest Classifier<br/>TimeSeriesSplit tuning]
    RF --> TH[Decision Threshold Tuning<br/>Precision vs. Recall trade-off]
    TH --> OUT[Evaluation Artifacts<br/>ROC-AUC · Ablation · Multi-seed CSVs & Charts]
```

## Benchmark Results (`split_scenario_results.csv`)

Chronological train/test comparison between the **Baseline Random Forest** (all 96 features) and **RF + GA (seed 42)**:

| Split | Model | Features | Accuracy | Balanced Acc. | AUROC | Precision | Recall | F1-Score |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **80/20** | Baseline RF | 96 | 0.6408 | 0.5012 | 0.5981 | 0.3333 | 0.0963 | 0.1494 |
| **80/20** | **RF + GA (seed 42)** | **48** | **0.6723** | **0.5475** | **0.6101** | **0.5000** | **0.1852** | **0.2703** |
| **75/25** | Baseline RF | 96 | 0.6518 | 0.5048 | 0.5748 | 0.3636 | 0.0706 | 0.1182 |
| **75/25** | **RF + GA (seed 42)** | **36** | 0.6479 | 0.5034 | **0.5892** | 0.3514 | **0.0765** | **0.1256** |
| **70/30** | Baseline RF | 96 | 0.6759 | 0.5234 | 0.5880 | 0.5769 | 0.0735 | 0.1304 |
| **70/30** | **RF + GA (seed 42)** | **41** | 0.6596 | 0.5151 | 0.5838 | 0.4286 | **0.0882** | **0.1463** |

*Key takeaway:* On the primary `80/20` chronological split, GA cuts the feature space in half (96 to 48) while lifting AUROC (`0.5981` to `0.6101`), Precision (`0.3333` to `0.5000`), and F1-score (`0.1494` to `0.2703`). Full multi-seed runs and threshold curves are archived in [`output/data/`](output/data/).

## Visual Diagnostics

| GA Convergence | Model Optimization Comparison |
|---|---|
| ![GA Fitness Evolution](output/charts/ga_fitness_chart.png) | ![RF Optimization Comparison](output/charts/rf_optimization_comparison_chart.png) |

| ROC Curves | Ablation Study |
|---|---|
| ![ROC Curve](output/charts/roc_curve_chart.png) | ![Ablation Study](output/charts/ablation_study_chart.png) |

All 9 generated charts live in [`output/charts/`](output/charts/):
- `bbca_price_history_chart.png` (historical BBCA price & technical overlays)
- `ga_fitness_chart.png` & `ga_seed_comparison_chart.png` (evolutionary convergence & multi-seed stability)
- `selected_features_frequency_chart.png` (most consistently selected technical indicators)
- `rf_optimization_comparison_chart.png`, `roc_curve_chart.png`, `confusion_matrix_comparison.png`
- `ablation_study_chart.png` & `recent_estimation_chart.png`

## Installation & Execution

**Requirements:** Python 3.9+ and internet access (to fetch BBCA market data via `yfinance`).

```bash
cd "Stock Price Prediction (GA + RF)"
pip install yfinance pandas numpy scikit-learn matplotlib
python main.py
```

## Directory Structure

```text
Stock Price Prediction (GA + RF)/
├── README.md              # Project overview & benchmark summary
├── main.py                # End-to-end feature extraction, GA, RF, and chart pipeline
├── DOCUMENTATION.md       # Detailed research methodology and progress log
├── experiment_log.md      # Full CLI execution output log
└── output/
    ├── charts/            # 9 evaluation & diagnostic PNG plots
    └── data/              # experiment_results.csv, ga_fitness_history.csv,
                           # split_scenario_results.csv, threshold_tuning_results.csv
```
