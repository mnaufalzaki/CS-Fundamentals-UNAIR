<div align="center">

# Deep Learning Classification (TM12)

**Supervised tabular classification using a TensorFlow/Keras Sequential Dense Neural Network with reproducible seeding, StandardScaler preprocessing, and full diagnostic reporting.**

![Python](https://img.shields.io/badge/Python-3.10--3.12-3776AB?logo=python&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-Keras-FF6F00?logo=tensorflow&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Preprocessing-F7931E?logo=scikitlearn&logoColor=white)

**[Final Report (PDF)](Laporan_187241115.pdf)** · [Training Script (`TM12_Deep_Learning_187241115.py`)](TM12_Deep_Learning_187241115.py)

</div>

---

## Overview

Completed for Week 12 (TM12) of Machine Learning coursework at Universitas Airlangga, `TM12_Deep_Learning_187241115.py` implements an end-to-end **Sequential Dense Neural Network** in TensorFlow/Keras. It fixes random seeds (`42`) across Python, NumPy, and TensorFlow for reproducible experiments, audits missing values, standardizes numerical features, trains the neural classifier, and exports confusion matrices and classification reports to `output_tm12/`.

## Pipeline Flow

```mermaid
flowchart LR
    DATA[Tabular Dataset<br/>BlaBla.xlsx] --> EDA[Audit & Missing Value Check<br/>info · describe · isna]
    EDA --> SPLIT[Train / Test Split<br/>seed = 42]
    SPLIT --> SCALE[StandardScaler<br/>Feature normalization]
    SCALE --> NN[Keras Sequential Model<br/>Dense Layers]
    NN --> EVAL[Evaluation & Charts<br/>Confusion Matrix · Classification Report -> output_tm12/]
```

## Getting Started

```bash
cd "Deep Learning Classification"
pip install pandas numpy seaborn matplotlib scikit-learn tensorflow openpyxl
python TM12_Deep_Learning_187241115.py
```

*Note: `TM12_Deep_Learning_187241115.py` expects the local coursework spreadsheet `BlaBla.xlsx` in the same folder. Full experiment results, training curves, and analysis are documented in [`Laporan_187241115.pdf`](Laporan_187241115.pdf).*

## Directory Structure

```text
Deep Learning Classification/
├── README.md                       # Project overview
├── TM12_Deep_Learning_187241115.py # Reproducible TensorFlow/Keras training script
└── Laporan_187241115.pdf           # Complete coursework report & results
```
