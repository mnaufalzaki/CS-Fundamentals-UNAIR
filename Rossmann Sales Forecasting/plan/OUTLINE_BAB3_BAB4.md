# Outline Final BAB III, BAB IV, dan Lampiran: Rossmann Store Sales Forecasting

Dokumen ini adalah kerangka penulisan final khusus untuk bagian **BAB III (Metodologi Penelitian)**, **BAB IV (Hasil dan Pembahasan)**, dan **Lampiran**. Seluruh sub-bab, penomoran gambar/tabel, serta nama file telah diverifikasi 100% terhadap hasil eksekusi penuh di `plan/` (`844.338` baris operasional, rasio split `70:30`, `80:20`, `90:10`, tanpa `75:25`, dan tanpa eksperimen `BigMart`).

---

## Ringkasan Posisi & Sinkronisasi Lintas BAB

- **Posisi Proyek:** Replikasi terarah studi Rossmann dari Albassam et al. (2026) disertai ekstensi EDA lengkap (`eda.py`) dan pengujian variasi rasio split kronologis (`70:30`, `80:20`, `90:10` di `compare_splits.py`).
- **Sumber Angka Utama:** Seluruh tabel dan grafik di BAB IV berasal dari eksekusi lokal (`plan/EXPERIMENT_RESULTS.md`, `plan/tables/`, `plan/figures/`, `plan/split_comparison/`). Angka paper ditempatkan sebagai pembanding.
- **Titik Sinkronisasi ke Pemegang BAB I, II, dan V:**
  1. **BAB I (1.2, 1.3, 1.5, 1.6):** Hapus rasio `75:25` dari rumusan masalah (hanya `70:30`, `80:20`, `90:10`), hapus klaim `BigMart`, dan selaraskan hipotesis `C1 -> C2` (di lokal tidak signifikan karena *NaN passthrough* pada `scikit-learn` terbaru).
  2. **BAB II (2.3, 2.10):** Jangan menyebut `StandardScaler` pada `C2` (`src/preprocessing.py` memakai imputasi median/modus + OHE), dan gunakan istilah **"ablasi fitur promosi dan hari libur"** untuk `C4/C5`.
  3. **Front Matter (Daftar Tabel & Gambar):** Sesuaikan prefix penomoran (`Tabel 3.x`, `Tabel 4.x`, `Gambar 3.x`, `Gambar 4.x`) dengan `Tabel 2.x` milik pemegang BAB II.
  4. **BAB V (Kesimpulan & Saran):** Sinkronkan angka utama (`RF C3 Without_Customers`: `R2 = 0,8848`, `RMSE = 1.039,90`; `ET C3 With_Customers`: `R2 = 0,9658`, `RMSE = 566,48`; ablasi `C4/C5` RF: `0,7742`; split `80:20`: `0,8848`) dan batasan `table12` pada `RandomForest`.

---

## BAB III METODOLOGI PENELITIAN

### 3.1 Kerangka dan Alur Penelitian
- **Isi:** Penjelasan arsitektur pipeline *end-to-end* mulai dari penggabungan `train.csv` dan `store.csv`, penyaringan hari operasional, pembagian kronologis pada batas tanggal utuh, lima konfigurasi preprocessing (`C1`-`C5`), dua skenario `Customers`, pelatihan 7 model *tree-based* dan 3 baseline klasik, evaluasi holdout + 5-fold `TimeSeriesSplit`, uji Diebold-Mariano, analisis sensitivitas, hingga interpretabilitas SHAP.
- **Paper vs Kode:** Alur mereplikasi metodologi Rossmann pada Albassam et al. (2026) dengan tambahan cabang EDA (`eda.py`) dan variasi split kronologis (`compare_splits.py`).
- **Aset:**
  - *Gambar 3.1:* Diagram Alur Metodologi Penelitian (`plan/figures/fig1_research_flowchart.png`)

### 3.2 Sumber Data, Kamus Data, dan Penyaringan Hari Operasional
- **Isi:**
  - Sumber dataset Kaggle Rossmann (`train.csv`, `store.csv`) serta alasan `test.csv` tidak dipakai (tidak memiliki label target `Sales`).
  - Penggabungan *left join* berdasarkan `Store`, deteksi otomatis pemisah (`;` vs `,`) dan format tanggal (`src/data_loader.py`), serta normalisasi kolom `StateHoliday` (`str`).
  - Penyaringan hari operasional `Open == 1 & Sales > 0`: menyaring `172.871` baris (`16,99%`, terdiri dari `172.817` hari tutup dan `54` hari buka bersales nol) sehingga tersisa `844.338` baris dari `1.115` toko (`2013-01-01` s.d. `2015-07-31`, `942` tanggal unik).
  - Ekstraksi komponen tanggal (`Date_Year`, `Date_Month`, `Date_Day`) dan perlakuan `Store` sebagai integer numerik.
- **Paper vs Kode:** Jelaskan secara jujur bahwa filter `Open == 1 & Sales > 0` dan `Store` numerik adalah keputusan desain implementasi lokal yang memfokuskan evaluasi pada hari transaksi operasional aktif.
- **Aset:**
  - *Tabel 3.1:* Profil Dataset Mentah dan Operasional (`plan/tables/eda_dataset_profile.csv`)
  - *Tabel 3.2:* Ringkasan Fitur dan Statistik Missing Values (`plan/tables/eda_missing_values.csv`)

### 3.3 Desain Eksperimen: Konfigurasi `C1`-`C5` dan Skenario `Customers`
- **Isi:**
  - Lima konfigurasi pipeline *fold-safe* (`src/preprocessing.py`):
    - `C1` (Baseline): OHE kategorikal saja, *NaN passthrough* (`allow_nan_passthrough=True`) untuk model aman-NaN (`RandomForest`, `ExtraTrees`, `DecisionTree`, `HistGradientBoosting`, `XGBoost`), serta sentinel `-1` untuk `AdaBoost` dan `GradientBoosting`.
    - `C2` (Preprocessed): `SimpleImputer(strategy="median")` untuk numerik, `SimpleImputer(strategy="most_frequent")` + `OneHotEncoder(handle_unknown="ignore", sparse_output=False)` untuk kategorikal.
    - `C3` (Preprocessed + Selected): `C2` + `VarianceThreshold(threshold=0.0)`.
    - `C4` (Preprocessed, No Seasonality): Skema fitur `C2` setelah penyaringan regex `SEASONAL_PROMO_REGEX`.
    - `C5` (Preprocessed + Selected, No Seasonality): Skema fitur `C3` setelah penyaringan regex `SEASONAL_PROMO_REGEX`.
  - Dikotomi dua skenario: `Without_Customers` (realistis operasional, karena jumlah pelanggan harian tidak tersedia sebelum periode prediksi) vs `With_Customers` (batas atas informasional), menghasilkan `7 x 5 x 2 = 70` run utama.
- **Paper vs Kode:** Paparkan `SEASONAL_PROMO_REGEX = r"(holiday|weather|temp|season|weekend|quarter|weekday|promo)"` (`src/config.py`) yang hanya menghapus `Promo`, `Promo2`, `Promo2SinceWeek`, `Promo2SinceYear`, `PromoInterval`, `StateHoliday`, dan `SchoolHoliday`, sementara `DayOfWeek`, `Date_Day`, `Date_Month`, `Date_Year` tetap bertahan. Jelaskan pula bahwa kode mengekspor `C3 vs C4` sekaligus `C3 vs C5`.
- **Aset:**
  - *Tabel 3.3:* Definisi Lima Konfigurasi Preprocessing `C1` sampai `C5` (disusun dari `src/preprocessing.py`)
  - *Tabel 3.4:* Matriks Eksperimen dan Cakupan Fitur per Konfigurasi (disusun dari `run_experiments.py` dan `src/config.py`)

### 3.4 Spesifikasi Model Tree-Based dan Baseline Klasik
- **Isi:**
  - Spesifikasi 7 model *tree-based* (`src/models.py`) dengan kontrol konsisten `n_estimators = 100` dan `random_state = 42` tanpa tuning hiperparameter agar dampak konfigurasi preprocessing terisolasi (`DecisionTree max_depth=10`, `GradientBoosting n_iter_no_change=10`).
  - Spesifikasi 3 baseline klasik pada `C3 Without_Customers` (`src/baselines.py`): `Ridge Regression` (`alpha=1.0`), `Seasonal-Naive` (lag-7 dengan backoff hingga 8 minggu dan fallback rata-rata hari/toko), serta `ETS` per toko (Holt-Winters *additive damped trend* + *additive weekly seasonality*, `seasonal_periods=7`).
- **Aset:**
  - *Tabel 3.5:* Ringkasan Hiperparameter 7 Model Tree-Based dan 3 Baseline Klasik (`src/config.py`, `src/models.py`, `src/baselines.py`)

### 3.5 Strategi Validasi Kronologis dan Ekstensi Split (`70:30`, `80:20`, `90:10`)
- **Isi:**
  - Holdout kronologis 80:20 pada batas tanggal utuh (`chronological_train_val_split` di `src/data_loader.py`): `674.844` baris latih (`2013-01-01` s.d. `2015-01-29`) dan `169.494` baris uji (`2015-01-30` s.d. `2015-07-31`, `183` hari unik) sehingga satu tanggal tidak pernah terbelah di kedua sisi.
  - 5-fold `TimeSeriesSplit` berbasis tanggal unik pada keseluruhan data untuk mengukur stabilitas `CV R2` dan `CV R2 Std`.
  - Pencegahan *data leakage* via `sklearn.pipeline.Pipeline` *fold-safe*.
  - Desain ekstensi `compare_splits.py` untuk menguji rasio `70:30`, `80:20`, dan `90:10` menggunakan `RandomForest` (`n_estimators = 100`, `C3 Without_Customers`) guna mengamati pola *generalization gap* (`Train` vs `Test`).
- **Aset:**
  - *Gambar 3.2:* Skema Chronological Split 80:20 dan 5-Fold `TimeSeriesSplit` (`plan/figures/fig2_chronological_split_and_cv.png`)

### 3.6 Protokol Evaluasi, Uji Diebold-Mariano, dan Analisis Sensitivitas
- **Isi:**
  - Definisi rumus `MAE`, `RMSE`, `RMSE%` (`RMSE / mean(y_train) * 100%`), `R2`, `CV R2`, dan `CV R2 Std` (`src/metrics.py`).
  - Uji signifikansi Diebold-Mariano harian (`T = 183` hari validasi, `src/statistics.py`) pada loss `MAE` dan `MSE` dengan koreksi autokorelasi Newey-West HAC (`lag = 7`) dan penyesuaian *multiple comparison* Holm-Bonferroni untuk pasangan: RF vs ET (`Without_Customers` dan `With_Customers`), RF vs 3 baseline klasik, `C1 vs C2`, `C2 vs C3`, `C3 vs C4`, dan `C3 vs C5`.
  - Analisis sensitivitas (`src/sensitivity.py`) pada `RandomForest` (`C3 Without_Customers`): `n_estimators` (`50`, `100`, `200`) dan `max_depth = 15`.
- **Paper vs Kode:** Jelaskan penambahan pasangan uji `RF: C3 vs. C4` di uji DM lokal serta keputusan memfokuskan `table12` pada model operasional terbaik (`RandomForest`).

### 3.7 Metode Interpretabilitas (SHAP) dan Lingkungan Eksekusi
- **Isi:**
  - Perbandingan *impurity-based feature importance* terhadap `TreeExplainer` SHAP pada `500` sampel validasi kronologis (`random_state = 42`, `src/interpretability.py`) dan agregasi ke lima kategori (`Customer`, `Promotional`, `Store`, `Competition`, `Calendar/Temporal`).
  - Lingkungan eksekusi `.venv` Python 3.12 (`MacBook Air M3 16 GB`, `--n-jobs 4`), mekanisme checkpoint/resume berbasis hash SHA-256 (`src/evaluation.py`), serta optimasi memori (menyimpan pipeline penuh di RAM hanya untuk `C3`).

---

## BAB IV HASIL DAN PEMBAHASAN

### 4.1 Eksplorasi dan Visualisasi Data (EDA)

#### 4.1.1 Profil Kualitas Data dan Distribusi Target (`Sales`)
- **Isi:** Ulasan `1.017.209` baris mentah menjadi `844.338` baris operasional (`172.817` hari tutup `16,99%`), statistik deskriptif (`Mean Sales = 6.955,96`, `Median = 6.369,0`, `Max = 41.551`, `Skewness = 1,595`), dan pola *missing values* terstruktur pada `CompetitionOpenSince*` (`31,81%`) serta `Promo2*` (`50,13%`).
- **Aset:**
  - *Tabel 4.1:* Statistik Deskriptif Fitur Numerik Utama (`plan/tables/eda_descriptive_stats.csv`)
  - *Gambar 4.1:* Distribusi `Sales` Skala Asli dan Log (`plan/figures/eda_01_sales_distribution.png`)

#### 4.1.2 Dinamika Tren Temporal dan Pola Musiman
- **Isi:** Analisis tren harian & rata-rata bulanan 2013-2015 serta musiman mingguan/bulanan (tertinggi pada Senin `8.216,25` dan akhir tahun Desember; terendah pada Sabtu `5.875,08`).
- **Aset:**
  - *Gambar 4.2:* Tren Penjualan Harian dan Bulanan 2013-2015 (`plan/figures/eda_02_sales_trend.png`)
  - *Gambar 4.3:* Pola Musiman Penjualan per Hari dan Bulan (`plan/figures/eda_03_seasonality.png`)

#### 4.1.3 Dampak Promosi (`Promo`, `Promo2`) dan Hari Libur
- **Isi:** Analisis lonjakan penjualan saat `Promo = 1` (`8.228,74` vs `5.929,83`, `+38,77%`), pola `Promo2` (`6.558,99` vs `7.350,82` akibat bias komposisi tipe toko peserta `Promo2`), serta perilaku penjualan pada `StateHoliday` (`a/b/c`) dan `SchoolHoliday`.
- **Aset:**
  - *Tabel 4.2:* Ringkasan Statistik Penjualan per Kelompok Fitur (`plan/tables/eda_group_summaries.csv`)
  - *Gambar 4.4:* Dampak `Promo` Terhadap Penjualan (`plan/figures/eda_04_promo_effect.png`)
  - *Gambar 4.5:* Perbandingan `Promo2` dan `PromoInterval` (`plan/figures/eda_05_promo2_effect.png`)
  - *Gambar 4.6:* Perilaku Penjualan pada Hari Libur (`plan/figures/eda_06_holidays.png`)

#### 4.1.4 Karakteristik Toko, Kompetisi, dan Heterogenitas Antar Toko
- **Isi:** Pengaruh `StoreType` (`b` tertinggi `10.233,38`) dan `Assortment` (`b` sebesar `8.642,50`), hubungan nonlinier `CompetitionDistance` (`median = 2.320` m), serta variasi skala penjualan di `1.115` toko.
- **Aset:**
  - *Gambar 4.7:* Penjualan Menurut `StoreType` dan `Assortment` (`plan/figures/eda_07_storetype_assortment.png`)
  - *Gambar 4.8:* Hubungan `CompetitionDistance` Terhadap Penjualan (`plan/figures/eda_08_competition_distance.png`)
  - *Gambar 4.9:* Heterogenitas Penjualan Antar 1.115 Toko (`plan/figures/eda_11_store_heterogeneity.png`)

#### 4.1.5 Hubungan `Customers` dengan `Sales`, Korelasi Fitur, dan Implikasi Pemodelan
- **Isi:** Visualisasi keterkaitan erat `Customers` dan `Sales` (dasar konseptual skenario *With Customers* vs *Without Customers*), pembacaan heatmap korelasi fitur numerik, dan tabel sintesis implikasi temuan EDA ke desain fitur & model.
- **Aset:**
  - *Gambar 4.10:* Scatter Hubungan `Customers` dan `Sales` (`plan/figures/eda_09_customers_vs_sales.png`)
  - *Gambar 4.11:* Heatmap Korelasi Fitur Numerik (`plan/figures/eda_10_correlation_heatmap.png`)
  - *Tabel 4.3:* Matriks Temuan EDA dan Implikasi ke Pemodelan (sintesis narasi `4.1.1`-`4.1.4`)

### 4.2 Hasil Benchmark Skenario Realistis (`Without_Customers`)
- **Isi:** Pembahasan kinerja 7 model pada `C3 Without_Customers`: `RandomForest` unggul (`RMSE = 1.039,90`, `15,04%`, `MAE = 699,49`, `R2 = 0,8848`, `CV R2 = 0,8347`), diikuti `ExtraTrees` (`0,8727`) dan `XGBoost` (`0,8288`); evaluasi *trade-off* kecepatan vs akurasi (`XGBoost` `10,49` dtk vs `RandomForest` `469,74` dtk), kinerja menengah `HistGradientBoosting` (`0,6652`), kelemahan `DecisionTree` (`0,4326`) dan `GradientBoosting` (`0,3971`), serta kegagalan `AdaBoost` (`R2 = -1,3228`).
- **Aset:**
  - *Tabel 4.4:* Hasil Benchmark 7 Model pada `Without_Customers` (`plan/tables/table4_rossmann_without_customers.csv`)
  - *Gambar 4.12:* Scatter Actual vs Predicted `RandomForest` (`Without_Customers`) (`plan/figures/fig3a_actual_vs_pred_without_customers.png`)

### 4.3 Hasil Benchmark Skenario Batas Atas (`With_Customers`) dan Ablasi `Customers`
- **Isi:** Pembahasan seluruh model saat `Customers` disertakan (`C3`): `ExtraTrees` teratas (`RMSE = 566,48`, `8,19%`, `MAE = 386,72`, `R2 = 0,9658`), diikuti rapat `RandomForest` (`RMSE = 576,92`, `R2 = 0,9645`) dan `XGBoost` (`R2 = 0,9581`); analisis `Delta R2` dan `Delta RMSE%` dari ablasi `Customers` (lonjakan terbesar pada `AdaBoost` `+1,8165`, `GradientBoosting` `+0,4706`, `DecisionTree` `+0,4374`) beserta implikasi kenapa skenario `Without_Customers` tetap menjadi model produksi utama.
- **Paper vs Kode:** Jelaskan konsistensi arah peringkat dengan paper sekaligus keunggulan signifikan `ExtraTrees` lokal atas `RandomForest` di `With_Customers` (`p_Holm < 0,001`).
- **Aset:**
  - *Tabel 4.5:* Hasil Benchmark 7 Model pada `With_Customers` (`plan/tables/table5_rossmann_with_customers.csv`)
  - *Tabel 4.6:* Dampak Ablasi Fitur `Customers` pada `C3` (`plan/tables/table6_customer_ablation_c3.csv`)
  - *Gambar 4.13:* Scatter Actual vs Predicted `ExtraTrees` (`With_Customers`) (`plan/figures/fig3b_actual_vs_pred_with_customers.png`)
  - *Gambar 4.14:* Perbandingan `R2` 7 Model Lintas Skenario & `RMSE%` vs Baseline (`plan/figures/fig4_model_comparison_r2.png`)

### 4.4 Pengaruh Konfigurasi Preprocessing (`C1`-`C3`) dan Ablasi Promosi/Hari Libur (`C4`-`C5`)
- **Isi:**
  - Analisis transisi `C1 -> C2 -> C3` (`RandomForest`: `0,8854 -> 0,8844 -> 0,8848`) dan bukti bahwa `VarianceThreshold` (`C2 -> C3`) hampir tidak mengubah performa.
  - Analisis ablasi `C3 -> C4` dan `C3 -> C5`: `RandomForest` tanpa `Customers` turun dari `0,8848` ke `0,7742` (`Delta R2 = -0,1106`), sedangkan `ExtraTrees` turun dari `0,8727` ke `0,8335` (`C4`) / `0,8320` (`C5`); kontras dengan penurunan minimal pada `With_Customers` (`RF`: `-0,0068`) karena `Customers` menyerap informasi promosi secara tidak langsung.
- **Paper vs Kode:** Bahas tuntas dua perbedaan kritis dari hasil paper: (1) `C1` lokal sudah setara `C2` akibat `allow_nan_passthrough=True` di `scikit-learn` modern, berbeda dari lompatan paper `0,8562 -> 0,8838`, dan (2) penurunan `C4/C5` lokal yang lebih moderat (`0,7742` vs `0,6066` di paper) akibat bertahannya komponen tanggal dasar di `SEASONAL_PROMO_REGEX`.
- **Aset:**
  - *Tabel 4.7:* Perbandingan Efek Konfigurasi `C1`, `C2`, `C3` (`plan/tables/table4_rossmann_without_customers.csv`, `table5_rossmann_with_customers.csv`)
  - *Tabel 4.8:* Dampak Ablasi Promosi & Hari Libur (`C3 vs C4` dan `C3 vs C5`) (`plan/tables/table7_seasonality_ablation_c3_vs_c4.csv`, `plan/tables/table7_seasonality_ablation_c3_vs_c5.csv`)
  - *Gambar 4.15:* Perbandingan Dampak `C1`-`C5` pada 4 Model Teratas (`plan/figures/fig4b_c1_to_c5_ablation.png`)

### 4.5 Perbandingan Baseline Klasik, Uji Diebold-Mariano, dan Analisis Sensitivitas
- **Isi:**
  - Perbandingan `RandomForest` C3 (`RMSE% = 15,04%`, `R2 = 0,8848`) vs `Seasonal-Naive` (`27,05%`, `0,6274`), `ETS` (`27,40%`, `0,6175`), dan `Ridge Regression` (`39,00%`, `0,2252`), menurunkan error sekitar 44% terhadap baseline klasik terbaik.
  - Pembahasan lengkap 9 perbandingan x 2 loss (18 baris) uji Diebold-Mariano harian HAC (`T = 183`, `p_Holm < 0,001` pada RF vs ET, RF vs seluruh baseline, `C3 vs C4/C5`, serta ET vs RF di `With_Customers`; dan `ns` pada `C1 vs C2` dan `C2 vs C3`).
  - Interpretasi sensitivitas `RandomForest`: stabil di `n_estimators = 50/100/200` (`R2` `0,8839`-`0,8849`) dan turun drastis saat `max_depth = 15` (`R2 = 0,6779`), membuktikan bahwa interaksi fitur toko dan kalender ritel membutuhkan pohon yang dalam.
- **Paper vs Kode:** Jelaskan pembalikan posisi tipis `Seasonal-Naive` (`0,6274`) atas `ETS` (`0,6175`) vs paper (`ETS 0,6458 > Seasonal-Naive 0,5922`) dan cakupan `table12` lokal yang difokuskan ke `RandomForest`.
- **Aset:**
  - *Tabel 4.9:* Perbandingan `RandomForest` C3 terhadap Baseline Klasik (`plan/tables/table8_classical_baselines_c3.csv`)
  - *Tabel 4.10:* Hasil Lengkap Uji Signifikansi Diebold-Mariano (`plan/tables/table10_diebold_mariano_tests.csv`)
  - *Tabel 4.11:* Hasil Analisis Sensitivitas `RandomForest` (`plan/tables/table12_sensitivity_analysis.csv`)

### 4.6 Interpretabilitas Model: Feature Importance dan SHAP
- **Isi:**
  - Kontras peringkat *impurity importance* (`Without_Customers`: `CompetitionDistance` `0,185`, `Store` `0,155`, `Promo` `0,134`; `With_Customers`: `Customers` `0,652`, `Promo` `0,115`) dengan atribusi `TreeExplainer` SHAP (`500` sampel validasi).
  - Dominasi kategori SHAP: di `Without_Customers`, `Promotional` (`39,39%`, dipimpin `Promo` `23,46%`) + `Store` (`22,26%`) + `Competition` (`20,18%`) + `Calendar/Temporal` (`18,16%`); di `With_Customers`, `Customer` menyerap `41,24%` dan menggeser `Promotional` ke `23,73%`.
  - Kesesuaian temuan SHAP dengan pola EDA (`eda_04`, `eda_08`, `eda_09`), disertai catatan kehati-hatian bahwa SHAP mencerminkan kontribusi prediktif, bukan hubungan kausal.
- **Aset:**
  - *Tabel 4.12:* Agregasi Kontribusi SHAP per Kategori & Top Fitur Kedua Skenario (`plan/tables/shap_categories_*.csv`, `plan/tables/shap_features_*.csv`)
  - *Gambar 4.16:* Impurity Feature Importance `Without_Customers` (`plan/figures/fig5_feature_importance_without_customers.png`)
  - *Gambar 4.17:* Impurity Feature Importance `With_Customers` (`plan/figures/fig6_feature_importance_with_customers.png`)
  - *Gambar 4.18:* SHAP Summary Plot `Without_Customers` (`plan/figures/shap_summary_without_customers.png`)
  - *Gambar 4.19:* Agregasi SHAP per Kategori `Without_Customers` (`plan/figures/shap_category_without_customers.png`)
  - *Gambar 4.20:* SHAP Dependence Plot `Promo` (`plan/figures/shap_dependence_without_customers.png`)
  - *Gambar 4.21:* SHAP Summary Plot `With_Customers` (`plan/figures/shap_summary_with_customers.png`)
  - *Gambar 4.22:* Agregasi SHAP per Kategori `With_Customers` (`plan/figures/shap_category_with_customers.png`)
  - *Gambar 4.23:* SHAP Dependence Plot `Customers` (`plan/figures/shap_dependence_with_customers.png`)

### 4.7 Ekstensi Eksperimen: Perbandingan Rasio Split Kronologis (`70:30`, `80:20`, `90:10`)
- **Isi:**
  - Penyajian tabel induk pembanding `70:30` (`Test R2 = 0,8534`, `RMSE = 1.210,03`), `80:20` lokal (`Test R2 = 0,8848`, `RMSE = 1.039,90`) bersama acuan `80:20` paper (`R2 = 0,8838`, `RMSE = 1.044,25`), dan `90:10` (`Test R2 = 0,8842`, `RMSE = 1.043,68`), seluruhnya mencatat `Train R2` sekitar `0,987`-`0,988`.
  - Analisis *generalization gap* (`0,1340` pada `70:30`; `0,1033` pada `80:20`; `0,1040` pada `90:10`) serta interpretasi kritis bahwa setiap rasio menguji rentang kalender uji yang berbeda (`70:30` mencakup akhir 2014), sehingga tidak dibaca seperti *random split* biasa melainkan memvalidasi kecukupan representasi rasio `80:20`.
- **Aset:**
  - *Tabel 4.13:* Tabel Induk Perbandingan Split Kronologis `70:30`, `80:20`, `90:10` vs Acuan Paper (`plan/split_comparison/train_test_metrics.csv`)
  - *Tabel 4.14:* Generalization Gap Training vs Testing per Rasio Split (`plan/split_comparison/generalization_gaps.csv`)
  - *Gambar 4.24:* Perbandingan `R2` Training vs Testing Antar Split (`plan/split_comparison/comparison_r2.png`)
  - *Gambar 4.25:* Perbandingan `RMSE` Antar Split (`plan/split_comparison/comparison_rmse.png`)
  - *Gambar 4.26:* Perbandingan `MAE` Antar Split (`plan/split_comparison/comparison_mae.png`)
  - *Gambar 4.27:* Actual vs Predicted `RandomForest` per Rasio Split (`plan/split_comparison/actual_vs_predicted_by_split.png`)

### 4.8 Sintesis Replikasi Terhadap Paper, Analisa Masalah, dan Solusi Teknis
- **Isi:**
  - Rekap perbandingan hasil lokal vs paper dan status pengujian hipotesis (`H1`-`H5`).
  - *Analisa Masalah dan Solusi* (format masalah, bukti, dampak, solusi): (1) risiko *temporal leakage* -> split/CV berbasis tanggal utuh, (2) kebocoran statistik praproses -> `Pipeline` *fold-safe*, (3) inkonsistensi CSV `;` vs `,` & format tanggal -> deteksi otomatis di `data_loader.py`, (4) batas memori 16 GB & durasi total `~10,9` jam (`~5,2` jam di SHAP) -> bertahap, `--n-jobs 4`, retention pipeline khusus `C3`, checkpoint SHA-256, (5) ketidaksamaan label ablasi `C4` vs `C5` -> pelaporan ganda berdampingan.
- **Aset:**
  - *Tabel 4.15:* Rekapitulasi Replikasi Lokal vs Albassam et al. (2026)
  - *Tabel 4.16:* Matriks Analisa Masalah Teknis dan Solusi Implementasi

### 4.9 Implikasi Bisnis dan Keterbatasan Penelitian
- **Isi:** Rekomendasi adopsi `RandomForest` (`C3`, `Without_Customers`) untuk perencanaan stok dan penjadwalan promo operasional, penegasan batas pemakaian fitur `Customers`, serta daftar keterbatasan objektif: tanpa tuning hiperparameter, `random_state = 42` tunggal, cakupan terbatas pada hari operasional (`Open == 1 & Sales > 0`), `Store` sebagai numerik, ketiadaan fitur lag historis/eksternal (cuaca/ekonomi), dan estimasi SHAP pada `500` sampel validasi.

---

## LAMPIRAN

- **Lampiran A:** Kamus Data Lengkap Dataset Rossmann (daftar kolom `train.csv`, `store.csv`, fitur tanggal turunan, dan statistik missing dari `plan/tables/eda_missing_values.csv`).
- **Lampiran B:** Tabel Lengkap Benchmark 70 Kombinasi (`plan/tables/table4_rossmann_without_customers.csv` dan `plan/tables/table5_rossmann_with_customers.csv`).
- **Lampiran C:** Tabel Lengkap Feature Importance & Nilai SHAP per Fitur (`plan/tables/feature_importance_*.csv` dan `plan/tables/shap_features_*.csv`).
- **Lampiran D:** Struktur Repositori, Rincian Runtime per Tahap (`~10,9` jam efektif dari `plan/EXPERIMENT_RESULTS.md`), dan Perintah Reproduksi (`eda.py`, `run_experiments.py`, `compare_splits.py`).
