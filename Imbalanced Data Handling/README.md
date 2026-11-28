<div align="center">

# Imbalanced Data Handling

**Class-imbalance resampling study applying Random Oversampling (ROS) and Random Undersampling (RUS) on the Red Wine Quality dataset.**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![imbalanced-learn](https://img.shields.io/badge/imbalanced--learn-ROS%20%26%20RUS-2E7D32)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Classification-F7931E?logo=scikitlearn&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)

**[Final Report (PDF)](report-imbalanced-data.pdf)** · [Exploration Notebook](DATASERWINE.ipynb)

</div>

---

## Overview

When one target class dominates a dataset, standard classifiers achieve high accuracy by ignoring the minority class. This coursework evaluates resampling strategies on the **Wine Quality (`WineQT.csv`)** dataset to balance class distributions before model training and compare the impact on precision, recall, and F1-score.

## Resampling Strategies

| Technique | Mechanism | Trade-Off |
|---|---|---|
| **Random Oversampling (ROS)** | Duplicates minority-class records until class counts match. | Preserves all majority-class data, but increases risk of overfitting duplicated minority points. |
| **Random Undersampling (RUS)** | Randomly drops majority-class records to match the minority count. | Faster training and balanced classes, but discards potentially informative majority samples. |

## Pipeline Flow

```mermaid
flowchart LR
    DATA[WineQT.csv<br/>1,143 red wine samples] --> CHECK[Class Distribution Audit<br/>Detect minority/majority skew]
    CHECK --> ROS[Random Oversampling<br/>random_oversampling.py]
    CHECK --> NB[Comparative Analysis<br/>DATASERWINE.ipynb]
    ROS & NB --> EVAL[Balanced Classification Metrics<br/>report-imbalanced-data.pdf]
```

## Getting Started

```bash
cd "Imbalanced Data Handling"
pip install pandas scikit-learn imbalanced-learn jupyter

# Run Random Oversampling script
python random_oversampling.py

# Or inspect the full analysis notebook
jupyter notebook DATASERWINE.ipynb
```

*Note: `random_oversampling.py` contains the standalone ROS script, while the full comparative exploration is documented in `DATASERWINE.ipynb` and `report-imbalanced-data.pdf`. (`random_undersampling.py` is currently an empty placeholder file.)*

## Directory Structure

```text
Imbalanced Data Handling/
├── README.md                    # Project overview
├── DATASERWINE.ipynb            # Full notebook analysis & resampling experiments
├── random_oversampling.py       # Standalone Random Oversampling (ROS) script
├── random_undersampling.py      # Placeholder file
├── WineQT.csv                   # Red wine chemical composition dataset
└── report-imbalanced-data.pdf   # Complete coursework report
```
