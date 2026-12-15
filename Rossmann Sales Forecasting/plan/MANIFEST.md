# Manifest Aset Grafik dan Tabel Laporan Rossmann Sales Forecasting

Semua grafik (PNG 300 DPI dengan palet seragam consulting) dan tabel hasil eksperimen (CSV) sudah disalin ke folder `plan/` dan siap dipakai untuk penyusunan laporan BAB I sampai BAB IV.

## Ringkasan Kondisi Eksekusi
- **Dataset:** 844.338 baris transaksi operasional (`Open == 1` dan `Sales > 0`) dari 1.115 toko Rossmann (01 Jan 2013 sampai 31 Jul 2015).
- **Split Kronologis Utama (80:20):** Train 674.844 baris (`2013-01-01` s.d. `2015-01-29`), Validation/Holdout 169.494 baris (`2015-01-30` s.d. `2015-07-31`, 183 hari unik).
- **Validasi Silang:** 5-fold `TimeSeriesSplit` pada training set.
- **Catatan Sensitivity Analysis:** `table12_sensitivity_analysis.csv` mengevaluasi `RandomForest` pada C3 Without Customers (Reference `n_estimators=100`, `n_estimators=50`, `n_estimators=200`, dan `max_depth=15`).

## Pemetaan ke Outline Laporan

### BAB III: Metodologi Penelitian
- `figures/fig1_research_flowchart.png`: Diagram alur metodologi penelitian.
- `figures/fig2_chronological_split_and_cv.png`: Skema chronological split 80:20 dan 5-fold `TimeSeriesSplit`.
- `tables/eda_dataset_profile.csv`, `tables/eda_missing_values.csv`: Profil dataset dan audit missing values.

### BAB IV: Hasil dan Pembahasan

#### 4.1 Eksplorasi Data (EDA)
- `tables/eda_descriptive_stats.csv`: Statistik deskriptif numerik.
- `tables/eda_group_summaries.csv`: Ringkasan penjualan per kelompok fitur (Promo, Promo2, Holiday, StoreType, Assortment, DayOfWeek).
- `figures/eda_01_sales_distribution.png` sampai `figures/eda_11_store_heterogeneity.png` (11 grafik EDA lengkap).

#### 4.2 Perbandingan Rasio Split Kronologis (70:30, 80:20, 90:10)
- `split_comparison/train_test_metrics.csv`: Metrik Training vs Testing untuk `RandomForest` (`n_estimators=100`, Without Customers) pada rasio 70:30, 80:20, dan 90:10.
- `split_comparison/generalization_gaps.csv`: Gap generalisasi Training vs Testing tiap rasio.
- `split_comparison/comparison_r2.png`, `split_comparison/comparison_rmse.png`, `split_comparison/comparison_mae.png`, `split_comparison/actual_vs_predicted_by_split.png`.

#### 4.3 Hasil Benchmark Model Tree-Based (C1-C5) dan Classical Baselines
- `tables/table4_rossmann_without_customers.csv`: Hasil lengkap 7 model x 5 konfigurasi (`C1`-`C5`) skenario realistis (`Without_Customers`).
- `tables/table5_rossmann_with_customers.csv`: Hasil lengkap 7 model x 5 konfigurasi (`C1`-`C5`) skenario batas atas (`With_Customers`).
- `tables/table6_customer_ablation_c3.csv`: Perbandingan dampak penambahan fitur `Customers` pada C3.
- `tables/table7_seasonality_ablation_c3_vs_c4.csv` dan `tables/table7_seasonality_ablation_c3_vs_c5.csv`: Hasil ablasi fitur promosi dan musiman (`C3` vs `C4` dan `C3` vs `C5`).
- `tables/table8_classical_baselines_c3.csv`: Perbandingan `RandomForest` C3 dengan baseline klasik (`Ridge Regression`, `Seasonal-Naive`, `ETS`).
- `figures/fig4_model_comparison_r2.png`: Perbandingan `R2` seluruh 7 model dan `RMSE%` terhadap baseline klasik.
- `figures/fig4b_c1_to_c5_ablation.png`: Dampak konfigurasi `C1`-`C5` pada 4 model teratas.
- `figures/fig3a_actual_vs_pred_without_customers.png`: Scatter actual vs predicted model terbaik `Without_Customers` (`RandomForest`).
- `figures/fig3b_actual_vs_pred_with_customers.png`: Scatter actual vs predicted model terbaik `With_Customers` (`ExtraTrees`).

#### 4.4 Uji Signifikansi Statistik dan Analisis Sensitivitas
- `tables/table10_diebold_mariano_tests.csv`: Uji Diebold-Mariano harian (`T = 183` hari, Newey-West HAC lag=7, koreksi Holm-Bonferroni) pada loss MAE dan MSE.
- `tables/table12_sensitivity_analysis.csv`: Analisis sensitivitas `RandomForest` C3 `Without_Customers` (`n_estimators` 50/100/200 dan `max_depth=15`).

#### 4.5 Interpretabilitas Model (Feature Importance & SHAP)
- `tables/feature_importance_without_customers.csv` dan `figures/fig5_feature_importance_without_customers.png`.
- `tables/feature_importance_with_customers.csv` dan `figures/fig6_feature_importance_with_customers.png`.
- `tables/shap_features_without_customers.csv`, `tables/shap_categories_without_customers.csv`, `figures/shap_summary_without_customers.png`, `figures/shap_category_without_customers.png`, `figures/shap_dependence_without_customers.png`.
- `tables/shap_features_with_customers.csv`, `tables/shap_categories_with_customers.csv`, `figures/shap_summary_with_customers.png`, `figures/shap_category_with_customers.png`, `figures/shap_dependence_with_customers.png`.
