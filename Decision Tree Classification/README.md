<div align="center">

# Decision Tree Classification

**Supervised classification using scikit-learn Decision Trees with 80/20 evaluation, confusion matrix metrics, and full split-tree visualization.**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-DecisionTree-F7931E?logo=scikitlearn&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Tree%20Plot-11557C)

**[Final Report (PDF)](report-decision-tree.pdf)** · [Tree Visualization (PNG)](decision_tree_visualization.png)

</div>

---

## Overview

This coursework implements a `DecisionTreeClassifier` pipeline (`decision_tree.py`) on a 13-feature tabular classification dataset (`A` through `M` predictors, `N` target label). It performs an 80/20 train-test split (`random_state=0`), computes accuracy, precision, recall, F1-score, and confusion matrices, and renders the learned decision splits into `decision_tree_visualization.png`.

## Tree Visualization

![Decision Tree Visualization](decision_tree_visualization.png)

## Pipeline Summary

```mermaid
flowchart LR
    DATA[13-Feature Dataset<br/>Columns A-M -> Target N] --> SPLIT[80/20 Train-Test Split<br/>random_state = 0]
    SPLIT --> FIT[DecisionTreeClassifier<br/>Gini / Entropy splits]
    FIT --> EVAL[Metrics & Report<br/>Accuracy · Precision · Recall · F1 · Confusion Matrix]
    FIT --> PLOT[plot_tree Visualization<br/>decision_tree_visualization.png]
```

## Getting Started

```bash
cd "Decision Tree Classification"
pip install numpy pandas seaborn matplotlib scikit-learn openpyxl
python decision_tree.py
```

*Note: `decision_tree.py` reads from a local spreadsheet named `BlaBla.xlsx` (not bundled in this repository). Place a compatible 14-column Excel file (`A` to `N`) in the folder before re-running, or inspect `report-decision-tree.pdf` and `decision_tree_visualization.png` for the recorded coursework results.*

## Directory Structure

```text
Decision Tree Classification/
├── README.md                        # Project overview
├── decision_tree.py                 # Training, evaluation, and tree plotting script
├── decision_tree_visualization.png  # Rendered decision tree diagram
└── report-decision-tree.pdf         # Complete coursework report
```
