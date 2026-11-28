<div align="center">

# Wine Quality Classification

**Interactive Streamlit & Plotly web application classifying red wine quality (`Good` vs. `Bad`) from 11 physicochemical properties using a Decision Tree Classifier.**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Interactive%20App-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Visualizations-3F4F75?logo=plotly&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-DecisionTree-F7931E?logo=scikitlearn&logoColor=white)

**[Final Report (PDF)](report-wine-quality.pdf)** · [App Source (`app.py`)](app.py)

</div>

---

## Overview

This coursework pairs a **Decision Tree Classifier** with a custom dark-maroon **Streamlit** dashboard (`app.py`) built on the **Red Wine Quality (`WineQT.csv`)** dataset (1,143 samples, 11 physicochemical features). Users can explore feature correlations, inspect model evaluation metrics and tree splits, and adjust chemical sliders in real time to predict whether a wine sample falls into the **Good** or **Bad** quality tier.

## Classification Target & Features

- **Binary Target Mapping:**
  - **Bad:** quality score `3`, `4`, or `5`
  - **Good:** quality score `6`, `7`, or `8`
- **11 Physicochemical Inputs:** fixed acidity, volatile acidity, citric acid, residual sugar, chlorides, free sulfur dioxide, total sulfur dioxide, density, pH, sulphates, and alcohol.

## Application Flow

```mermaid
flowchart LR
    DATA[WineQT.csv<br/>1,143 samples x 11 features] --> EDA[Data Exploration<br/>Distributions & Plotly Correlation Heatmap]
    DATA --> MODEL[Decision Tree Classifier<br/>Train / Test Evaluation]
    MODEL --> EVAL[Model Evaluation<br/>Accuracy · Confusion Matrix · Tree Splits]
    MODEL --> PRED[Real-Time Prediction<br/>Interactive Chemical Sliders -> Good / Bad]
```

## Key Features

- **Data Exploration:** Dataset summary, class distribution plots, and interactive Plotly correlation heatmaps.
- **Model Diagnostics:** Accuracy metrics, confusion matrix, classification report, and decision tree split visualization.
- **Real-Time Inference:** Custom-styled slider inputs for all 11 chemical attributes with instant `Good` / `Bad` quality prediction and hover-animated metric cards.

## Getting Started

```bash
cd "Wine Quality Classification"
pip install streamlit pandas numpy matplotlib seaborn plotly scikit-learn
streamlit run app.py
```

## Directory Structure

```text
Wine Quality Classification/
├── README.md                   # Project overview
├── app.py                      # Streamlit dashboard & Decision Tree pipeline
├── WineQT.csv                  # Red wine dataset (1,143 samples, 11 features)
└── report-wine-quality.pdf     # Complete coursework report
```
