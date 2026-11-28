<div align="center">

# Clustering & Customer Segmentation

**Unsupervised customer segmentation comparing K-Means (numerical retail spending) and K-Modes (categorical/mixed credit card behavior).**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-K--Means-F7931E?logo=scikitlearn&logoColor=white)
![kmodes](https://img.shields.io/badge/kmodes-K--Modes-2E7D32)

**[Final Report (PDF)](report-customer-segmentation.pdf)** · [K-Modes Notebook 1](TM10_Clustering_KModes.ipynb) · [K-Modes Notebook 2](TM10_KModes_Clustering.ipynb)

</div>

---

## Overview

Customer segmentation requires matching the clustering distance metric to the data type. This coursework explores two unsupervised paradigms across two real-world customer datasets:

1. **K-Means Clustering** on numerical customer profiles (`Mall_Customers.csv`) using Euclidean distance, evaluated via the **Elbow Method** and **Silhouette Score**.
2. **K-Modes Clustering** on discretized/categorical credit card usage profiles (`CC GENERAL.csv`) using matching dissimilarity and mode updates, exporting labeled segments to `CC_GENERAL_KModes_Result.csv`.

## Analytical Workflow

```mermaid
flowchart LR
    D1[Mall_Customers.csv<br/>Numerical features] --> KM[K-Means Clustering<br/>Elbow & Silhouette]
    D2[CC GENERAL.csv<br/>Credit card behavior] --> BIN[Preprocessing & Binning<br/>Categorical profiles]
    BIN --> KMO[K-Modes Clustering<br/>Dissimilarity & Modes]
    KM & KMO --> PROF[Cluster Profiling &<br/>Marketing Personas]
    KMO --> OUT[CC_GENERAL_KModes_Result.csv]
```

## Datasets

| Dataset | File | Size | Target Method | Purpose |
|---|---|---:|---|---|
| **Mall Customers** | `Mall_Customers.csv` | 3.9 KB | K-Means | Segment shoppers by age, annual income, and spending score. |
| **Credit Card General** | `CC GENERAL.csv` | 902 KB | K-Modes | Segment credit card holders by balance, purchase frequency, and payment habits. |
| **Cluster Output** | `CC_GENERAL_KModes_Result.csv` | 1.0 MB | K-Modes Output | Labeled credit card records with assigned cluster IDs. |

## Getting Started

```bash
cd "Clustering & Customer Segmentation"
pip install pandas numpy matplotlib seaborn scikit-learn kmodes jupyter
jupyter notebook
```

Open `TM10_Clustering_KModes.ipynb` or `TM10_KModes_Clustering.ipynb` to inspect the preprocessing steps, cluster diagnostics, and segment visualizations.

## Directory Structure

```text
Clustering & Customer Segmentation/
├── README.md                           # Project overview
├── TM10_Clustering_KModes.ipynb        # Primary clustering & K-Modes analysis notebook
├── TM10_KModes_Clustering.ipynb        # Complementary K-Modes clustering notebook
├── Mall_Customers.csv                  # Retail customer dataset
├── CC GENERAL.csv                      # Credit card holder dataset
├── CC_GENERAL_KModes_Result.csv        # Exported K-Modes cluster assignments
└── report-customer-segmentation.pdf    # Complete coursework report
```
