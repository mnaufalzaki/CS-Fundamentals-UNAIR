<div align="center">

# CS-Fundamentals-UNAIR

📚 **Academic Projects & Development Portfolio** · Information Systems, Universitas Airlangga (UNAIR)

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Flutter](https://img.shields.io/badge/Flutter-02569B?style=for-the-badge&logo=flutter&logoColor=white)](https://flutter.dev/)
[![PHP](https://img.shields.io/badge/PHP-777BB4?style=for-the-badge&logo=php&logoColor=white)](https://www.php.net/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

</div>

A collection of data science, machine learning, and software engineering projects completed during the Information Systems program at **Universitas Airlangga**. The repository is split into **primary projects** (full applications) and **coursework** (focused assignments on individual techniques). Every folder is self-contained and has its own README.

---

## 🗺️ Repository Map

```mermaid
flowchart TD
    Root[CS-Fundamentals-UNAIR] --> Primary[Primary Projects]
    Root --> Coursework[Coursework]

    Primary --> P1[NusaCarbon Ecosystem]
    P1 --> P1a[Nusa Carbon Mobile]
    P1 --> P1b[NusaCarbonWEB]
    Primary --> P2[Credit Default Risk AI]
    Primary --> P3[Academic Advising DSS]
    Primary --> P4[Stock Price Prediction]
    Primary --> P5[Rossmann Sales Forecasting]
    Primary --> P6[Library Management System]
    Primary --> P7[Jadwal Ujian Mobile]

    Coursework --> C1[Data Preprocessing]
    C1 --> D1[Data Normalization]
    C1 --> D2[Feature Extraction & Selection]
    C1 --> D3[Imbalanced Data Handling]

    Coursework --> C2[Machine Learning & Deep Learning]
    C2 --> D4[Decision Tree Classification]
    C2 --> D5[Wine Quality Classification]
    C2 --> D6[Car Price Prediction]
    C2 --> D7[Clustering & Customer Segmentation]
    C2 --> D8[Deep Learning Classification]

    Coursework --> C3[Systems, Web, Networks & OOP]
    C3 --> D9[Student Information Portal]
    C3 --> D10[Customer CRUD Web PHP]
    C3 --> D11[Blockchain Simulation]
    C3 --> D12[Computer Networks Packet Tracer]
    C3 --> D13[OOP Fundamentals Java & Python]
```

---

## 🚀 Primary Projects

### 1. NusaCarbon Ecosystem (Mobile & Web)

A digital marketplace for trading carbon credit tokens with dMRV (digital Measurement, Reporting and Verification) workflows.

- **[`Nusa Carbon Mobile`](./Nusa%20Carbon%20Mobile)**: a **Flutter** client for buyers and project owners, backed by a **Spring Boot** API. It shows portfolio metrics, hosts dMRV upload forms, and simulates blockchain transaction states. A release APK is included.
- **[`NusaCarbonWEB`](./NusaCarbonWEB)**: a **PHP + MySQL** web portal with role-based dashboards for Buyers, Project Owners, Verifiers and Admins. It runs locally with Docker and was previously deployed on Railway. A static HTML/CSS prototype is included alongside it.

### 2. [`Credit Default Risk AI`](./CreditDefaultRiskAI)

A Streamlit dashboard that predicts next-month credit card default risk.

- Compares a **Deep Neural Network (MLP)** with a hybrid **PCA-DNN** pipeline (TensorFlow).
- Evaluated on 80/20, 75/25 and 70/30 train-test splits, with **SMOTE** applied only to training data to avoid leakage.
- Includes single-customer prediction and SQLite-backed prediction history.

### 3. [`Academic Advising Decision Support System (AADSS)`](./Academic%20Advising%20Decision%20Support%20System%20%28AADSS%29)

A full-stack, rule-based **Academic Advising Decision Support System** for Universitas Airlangga, deployed live at **[aadss.naufalzaki.tech](https://aadss.naufalzaki.tech)** with an accompanying [Interactive Figma Prototype](https://www.figma.com/design/jHGv2LRKoFVZBfwCsV7eAC).

- **Architecture & Cloud Stack:** Python **FastAPI** ASGI backend deployed on **Vercel Fluid Compute**, paired with **Upstash Redis** cloud persistence (with automatic local JSON fallback for offline execution).
- **Multi-Tier Scope:** 5 role-based views covering *Mahasiswa*, *Dosen Wali* (15 permanent Information Systems lecturers, 120 students), *Koordinator Program Studi*, *Akademik Fakultas* (8 FST undergraduate programs, 312 students), and anonymized *Akademik Universitas* (14 faculties, 40 undergraduate programs across Campus A, B, and C, 4,902 students).
- **Rule Engine & Advising Workflows:** Deterministic credit ceiling calculation, Evaluation I/II/III early warning detection, graduation projection, interactive comparison charts, privacy-scoped advising notes, and 40 automated tests.
- A standalone **Individual Check** calculator that works without any dataset.
- Covered by unit tests and runs on **synthetic** student data only.

### 4. [`Stock Price Prediction (GA + RF)`](./Stock%20Price%20Prediction%20%28GA%20%2B%20RF%29)

A model pipeline that predicts the price direction of BBCA (Bank Central Asia) stock.

- **Genetic Algorithm** selects the best combination of technical indicators (RSI, MACD, Bollinger Bands, etc.).
- **Random Forest** classifies positive or negative price direction.
- **Decision threshold tuning** maximizes precision to reduce losing trades.
- Full analytics: ROC-AUC curves, GA fitness history, ablation studies, and multi-seed experiments.

### 5. [`Rossmann Sales Forecasting`](./Rossmann%20Sales%20Forecasting)

An empirical benchmarking, feature ablation, and chronological split study reproducing Albassam et al. (2026) on the **Rossmann Store Sales** dataset.

- Compares **7 tree-based models** (`RandomForest`, `ExtraTrees`, `XGBoost`, `HistGradientBoosting`, `GradientBoosting`, `DecisionTree`, `AdaBoost`) across **5 preprocessing configurations (`C1`-`C5`)** and **3 classical baselines** (`Ridge`, `Seasonal-Naive`, per-store `ETS`).
- Enforces **whole-date chronological splits** and **unique-date 5-fold `TimeSeriesSplit`** so stores on the same date never leak across train and validation sets, with controlled ablation for `Customers` and seasonal/promotional features.
- Includes `compare_splits.py` to evaluate 70:30, 80:20, and 90:10 chronological Random Forest splits with train-test generalization gaps and visual diagnostics.
- Supports hash-isolated checkpoint/resume, Diebold-Mariano significance tests (Newey-West HAC, Holm-Bonferroni), sensitivity analysis, SHAP interpretability, and includes the reference paper in `docs/`.

### 6. [`Library Management System (Laravel & MySQL)`](./Sistem%20Informasi%20Perpustakaan)

A full-stack **Laravel 11 + MySQL** library management system built for Information Systems Analysis and Design coursework.

- Manages book catalogs, categories, member roles, multi-book borrowing transactions, and returns.
- Automates overdue fine calculation with InnoDB relational constraints.
- Preconfigured for local MySQL and Railway Nixpacks deployment.

### 7. [`Jadwal Ujian Mobile`](./Jadwal%20Ujian%20Mobile)

A cross-platform **Flutter** mobile application for managing university exam schedules on Android and iOS.

- Grouped exam list with filter chips, detail screen, local favorites, and reminder views.
- Modular architecture separating models, screens, API/database services, and reusable widgets.

---

## 📂 Coursework

| Area | Folder | Methods | Description |
|---|---|---|---|
| **Data Preprocessing** | [`Data Normalization`](./Data%20Normalization) | Min-Max, Z-Score, Robust Scaling | Scales the Lung Cancer and Shopping datasets to remove numerical scale bias. |
| **Dimensionality Reduction** | [`Feature Extraction & Selection`](./Feature%20Extraction%20%26%20Selection) | PCA, ANOVA, Pearson/Spearman | Reduces dimensions with PCA and ranks features with statistical filters. |
| **Resampling** | [`Imbalanced Data Handling`](./Imbalanced%20Data%20Handling) | Random Over/Undersampling | Handles class imbalance on the Wine Quality dataset with `imbalanced-learn`. |
| **Classification** | [`Decision Tree Classification`](./Decision%20Tree%20Classification) | Gini & Entropy Decision Trees | Classifies tabular data with confusion matrix metrics and tree visualization. |
| **Interactive Dashboard** | [`Wine Quality Classification`](./Wine%20Quality%20Classification) | Streamlit, Plotly | Explores wine chemical properties and predicts quality in real time. |
| **Regression & Ensembles** | [`Car Price Prediction`](./Car%20Price%20Prediction) | XGBoost, LightGBM | Compares ensemble regressors to predict used car prices, with a Streamlit app. |
| **Unsupervised Learning** | [`Clustering & Customer Segmentation`](./Clustering%20%26%20Customer%20Segmentation) | K-Means, K-Modes | Segments mall customers and credit card users using Elbow and Silhouette evaluation. |
| **Deep Learning** | [`Deep Learning Classification`](./Deep%20Learning%20Classification) | TensorFlow / Keras MLP | Reproducible Sequential Dense neural network classifier with full evaluation report. |
| **Web Frontend** | [`Student Information Portal`](./Student%20Information%20Portal) | HTML5, CSS3, Vanilla JS | Responsive student portal with custom JavaScript contact form validation and PDF docs. |
| **Web Backend** | [`Customer CRUD Web (PHP)`](./Customer%20CRUD%20Web%20(PHP)) | Native PHP, MySQL | Full relational CRUD web app for customer management (`kota` and `pelanggan` schema). |
| **Distributed Ledger** | [`Blockchain Simulation`](./Blockchain%20Simulation) | Python (SHA-256, PoW) | From-scratch blockchain with Proof-of-Work mining and smart contract simulation. |
| **Computer Networks** | [`Computer Networks (Packet Tracer)`](./Computer%20Networks%20(Packet%20Tracer)) | Cisco Packet Tracer | 11 `.pkt` network topologies (subnetting, DHCP, static/dynamic routing, UTS, UAS) + 5 modules. |
| **OOP Foundations** | [`OOP Fundamentals (Java & Python)`](./OOP%20Fundamentals%20(Java%20%26%20Python)) | Java OOP, Python OOP | 19 Java OOP practicum classes, console `TicTacToe` & `NimGame`, and Python matrix/vector structures. |

---

## 🛠️ Tech Stack

| Category | Tools |
|---|---|
| **Languages** | Python, Dart, PHP, Java, JavaScript, SQL |
| **Machine Learning** | scikit-learn, TensorFlow, XGBoost, LightGBM, imbalanced-learn |
| **Data & Visualization** | pandas, NumPy, Matplotlib, Seaborn, Plotly |
| **Apps & Frameworks** | Streamlit, Flutter, Spring Boot, vanilla PHP |
| **Data & Infrastructure** | MySQL, SQLite, Docker, Railway, Streamlit Community Cloud |

---

## ⚙️ Repository Notes

- **`requirements.txt`** at the root is used by Streamlit Community Cloud to deploy the AADSS app.
- Trained model files (`*.pkl`), logs, build outputs and `.env` files are excluded by `.gitignore`. See each project's README for how to regenerate them.

---

## 👤 Author

**Muhammad Naufal Zaki**
NIM: 187241115
Information Systems, Faculty of Science and Technology, Universitas Airlangga
