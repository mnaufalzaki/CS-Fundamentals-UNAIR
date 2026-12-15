# Dokumentasi Lengkap Hasil Eksperimen: Rossmann Store Sales Forecasting

Dokumen ini merangkum seluruh output eksperimen penuh pada dataset Rossmann Store Sales (`844.338` baris operasional) menggunakan `.venv` Python 3.12, validasi kronologis 80:20 (`674.844` baris train, `169.494` baris holdout across `183` hari unik), dan 5-fold `TimeSeriesSplit` CV pada data penuh tanpa subsampling. Seluruh angka berasal langsung dari file hasil di `plan/tables/` dan `plan/split_comparison/`.

---

## 1. Profil Dataset, Missing Values, dan Statistik Deskriptif (EDA)

Sumber: `plan/tables/eda_dataset_profile.csv`, `plan/tables/eda_missing_values.csv`, `plan/tables/eda_descriptive_stats.csv`, `plan/tables/eda_group_summaries.csv`.

| Metrik Dataset | Nilai |
|---|---|
| Total baris mentah (`train` + `store`) | `1.017.209` |
| Baris operasional (`Open == 1` dan `Sales > 0`) | `844.338` |
| Baris disaring (`Open == 0` atau `Sales == 0`) | `172.871` (`16,99%`), terdiri dari `172.817` hari tutup dan `54` hari buka dengan `Sales == 0` |
| Jumlah toko unik | `1.115` |
| Rentang tanggal operasional | `2013-01-01` s.d. `2015-07-31` (`942` tanggal unik) |

### Statistik Deskriptif Fitur Numerik Utama

| Variabel | Count | Mean | Std | Min | Median | Max | Skewness |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Sales` (Raw) | `1.017.209` | `5.773,82` | `3.849,93` | `0,0` | `5.744,0` | `41.551,0` | `0,641` |
| `Sales` (Operational) | `844.338` | `6.955,96` | `3.103,82` | `46,0` | `6.369,0` | `41.551,0` | `1,595` |
| `Customers` (Operational) | `844.338` | `762,78` | `401,19` | `8,0` | `676,0` | `7.388,0` | `2,789` |
| `CompetitionDistance` | `842.152` | `5.458,16` | `7.809,57` | `20,0` | `2.320,0` | `75.860,0` | `2,975` |
| `CompetitionOpenSinceYear` | `575.738` | `2008,70` | `5,98` | `1900,0` | `2010,0` | `2015,0` | `-7,522` |
| `Promo2SinceYear` | `421.046` | `2011,75` | `1,66` | `2009,0` | `2012,0` | `2015,0` | `-0,123` |

### Ringkasan Pola Penjualan per Segmen
- **Efek Promosi (`Promo`):** Hari dengan `Promo = 1` (`44,64%` data) mencatat rata-rata penjualan `8.228,74` (median `7.650,0`), naik `+38,77%` dibanding `Promo = 0` (`5.929,83`, median `5.459,0`).
- **Tipe Toko (`StoreType`):** `StoreType b` (`1,84%` observasi) memiliki rata-rata tertinggi sebesar `10.233,38`, diikuti `c` (`6.933,13`), `a` (`6.925,70`), dan `d` (`6.822,30`).
- **Assortment:** `Assortment b` (`0,97%`) mencatat rata-rata `8.642,50`, `c` (`46,34%`) sebesar `7.300,84`, dan `a` (`52,69%`) sebesar `6.621,52`.
- **Hari dalam Minggu (`DayOfWeek`):** Puncak rata-rata terjadi pada Senin (`DayOfWeek = 1`: `8.216,25`) dan Minggu untuk toko yang buka (`DayOfWeek = 7`: `8.224,72`, hanya `0,43%` observasi), sedangkan Sabtu (`DayOfWeek = 6`) paling rendah (`5.875,08`).

---

## 2. Perbandingan Rasio Split Kronologis (70:30, 80:20, 90:10)

Model evaluasi: `RandomForestRegressor(n_estimators=100)`, skenario `Without_Customers`, fitur C3. Sumber: `plan/split_comparison/train_test_metrics.csv` dan `plan/split_comparison/generalization_gaps.csv`.

| Split | Train Rows | Train Period | Test Rows | Test Period | Train RMSE | Train R2 | Test RMSE | Test RMSE% | Test MAE | Test R2 | Gap R2 (Train-Test) | Gap RMSE (Test-Train) |
|---|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `70:30` | `590.712` | `2013-01-01` s.d. `2014-10-17` | `253.626` | `2014-10-18` s.d. `2015-07-31` | `345,04` | `0,9874` | `1.210,03` | `17,71%` | `796,36` | `0,8534` | `0,1340` | `864,99` |
| `80:20` | `674.844` | `2013-01-01` s.d. `2015-01-29` | `169.494` | `2015-01-30` s.d. `2015-07-31` | `339,31` | `0,9881` | `1.039,90` | `15,04%` | `699,49` | `0,8848` | `0,1033` | `700,59` |
| `90:10` | `759.868` | `2013-01-01` s.d. `2015-05-01` | `84.470` | `2015-05-02` s.d. `2015-07-31` | `337,36` | `0,9882` | `1.043,68` | `15,06%` | `700,74` | `0,8842` | `0,1040` | `706,32` |

**Temuan:** Rasio `80:20` memberi performa generalisasi terbaik (`Test R2 = 0,8848`, `RMSE = 1.039,90`, gap R2 terkecil `0,1033`). Rasio `70:30` kehilangan data akhir 2014 sehingga `Test R2` turun ke `0,8534`, sedangkan `90:10` hampir identik dengan `80:20` (`R2 = 0,8842`) dengan ukuran sampel uji lebih kecil.

---

## 3. Hasil Benchmark Lengkap `Without_Customers` (Skenario Realistis)

Sumber: `plan/tables/table4_rossmann_without_customers.csv`. Konfigurasi: `C1` (minimal: OHE kategorikal saja + *NaN passthrough* atau sentinel `-1`), `C2` (imputasi median numerik + imputasi modus & OHE kategorikal), `C3` (`C2` + `VarianceThreshold(0.0)`), `C4` (seperti `C2`, tanpa fitur promosi & hari libur via `SEASONAL_PROMO_REGEX`), `C5` (seperti `C3`, tanpa fitur promosi & hari libur via `SEASONAL_PROMO_REGEX`).

| Config | Model | RMSE | RMSE% | MAE | Holdout R2 | CV R2 (5-fold) | CV R2 Std | Elapsed (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `C1` | `RandomForest` | `1.037,20` | `15,00%` | `698,26` | `0,8854` | `0,8360` | `0,0517` | `616,84` |
| `C1` | `ExtraTrees` | `1.094,20` | `15,83%` | `737,67` | `0,8724` | `0,8294` | `0,0511` | `609,41` |
| `C1` | `XGBoost` | `1.240,85` | `17,95%` | `881,04` | `0,8359` | `0,7979` | `0,0478` | `11,66` |
| `C1` | `HistGradientBoosting` | `1.752,49` | `25,35%` | `1.276,35` | `0,6728` | `0,6591` | `0,0416` | `22,13` |
| `C1` | `DecisionTree` | `2.292,93` | `33,16%` | `1.659,51` | `0,4398` | `0,4495` | `0,0180` | `7,86` |
| `C1` | `GradientBoosting` | `2.405,52` | `34,79%` | `1.725,96` | `0,3835` | `0,3919` | `0,0301` | `505,81` |
| `C1` | `AdaBoost` | `4.858,19` | `70,27%` | `4.263,54` | `-1,5147` | `-0,6617` | `0,3868` | `246,17` |
| `C2` | `RandomForest` | `1.041,42` | `15,06%` | `700,00` | `0,8844` | `0,8345` | `0,0519` | `651,77` |
| `C2` | `ExtraTrees` | `1.092,67` | `15,80%` | `737,21` | `0,8728` | `0,8283` | `0,0509` | `454,30` |
| `C2` | `XGBoost` | `1.267,68` | `18,34%` | `899,32` | `0,8288` | `0,7968` | `0,0488` | `12,61` |
| `C2` | `HistGradientBoosting` | `1.772,68` | `25,64%` | `1.288,74` | `0,6652` | `0,6572` | `0,0444` | `35,13` |
| `C2` | `DecisionTree` | `2.307,67` | `33,38%` | `1.672,65` | `0,4326` | `0,4489` | `0,0244` | `11,43` |
| `C2` | `GradientBoosting` | `2.378,76` | `34,41%` | `1.715,16` | `0,3971` | `0,3904` | `0,0306` | `678,46` |
| `C2` | `AdaBoost` | `4.669,15` | `67,53%` | `4.016,67` | `-1,3228` | `-0,7411` | `0,7357` | `277,10` |
| `C3` | `RandomForest` | `1.039,90` | `15,04%` | `699,49` | `0,8848` | `0,8347` | `0,0518` | `469,74` |
| `C3` | `ExtraTrees` | `1.093,23` | `15,81%` | `737,38` | `0,8727` | `0,8281` | `0,0507` | `432,14` |
| `C3` | `XGBoost` | `1.267,68` | `18,34%` | `899,32` | `0,8288` | `0,7968` | `0,0488` | `10,49` |
| `C3` | `HistGradientBoosting` | `1.772,68` | `25,64%` | `1.288,74` | `0,6652` | `0,6572` | `0,0444` | `30,20` |
| `C3` | `DecisionTree` | `2.307,66` | `33,38%` | `1.672,64` | `0,4326` | `0,4470` | `0,0234` | `12,73` |
| `C3` | `GradientBoosting` | `2.378,76` | `34,41%` | `1.715,16` | `0,3971` | `0,3904` | `0,0306` | `330,44` |
| `C3` | `AdaBoost` | `4.669,11` | `67,53%` | `4.016,67` | `-1,3228` | `-0,7534` | `0,7368` | `189,38` |
| `C4` | `ExtraTrees` | `1.250,03` | `18,08%` | `887,96` | `0,8335` | `0,7174` | `0,0948` | `392,53` |
| `C4` | `RandomForest` | `1.455,77` | `21,06%` | `971,45` | `0,7742` | `0,6696` | `0,0993` | `536,02` |
| `C4` | `XGBoost` | `1.506,90` | `21,80%` | `1.099,94` | `0,7581` | `0,6361` | `0,0879` | `7,55` |
| `C4` | `HistGradientBoosting` | `1.965,51` | `28,43%` | `1.461,57` | `0,5884` | `0,5315` | `0,0599` | `16,77` |
| `C4` | `GradientBoosting` | `2.588,98` | `37,45%` | `1.905,67` | `0,2858` | `0,2693` | `0,0335` | `278,03` |
| `C4` | `DecisionTree` | `2.669,21` | `38,61%` | `1.966,96` | `0,2409` | `0,2230` | `0,0567` | `6,86` |
| `C4` | `AdaBoost` | `4.706,78` | `68,08%` | `4.040,70` | `-1,3604` | `-0,6019` | `0,2696` | `208,96` |
| `C5` | `ExtraTrees` | `1.255,69` | `18,16%` | `890,64` | `0,8320` | `0,7178` | `0,0931` | `339,37` |
| `C5` | `RandomForest` | `1.455,88` | `21,06%` | `971,26` | `0,7742` | `0,6694` | `0,0988` | `457,49` |
| `C5` | `XGBoost` | `1.506,90` | `21,80%` | `1.099,94` | `0,7581` | `0,6361` | `0,0879` | `8,84` |
| `C5` | `HistGradientBoosting` | `1.965,51` | `28,43%` | `1.461,57` | `0,5884` | `0,5315` | `0,0599` | `22,56` |
| `C5` | `GradientBoosting` | `2.588,98` | `37,45%` | `1.905,67` | `0,2858` | `0,2693` | `0,0335` | `180,72` |
| `C5` | `DecisionTree` | `2.674,73` | `38,69%` | `1.973,00` | `0,2377` | `0,2208` | `0,0591` | `6,60` |
| `C5` | `AdaBoost` | `4.706,78` | `68,08%` | `4.040,70` | `-1,3604` | `-0,6019` | `0,2696` | `187,22` |

---

## 4. Hasil Benchmark Lengkap `With_Customers` (Skenario Batas Atas)

Sumber: `plan/tables/table5_rossmann_with_customers.csv`.

| Config | Model | RMSE | RMSE% | MAE | Holdout R2 | CV R2 (5-fold) | CV R2 Std | Elapsed (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `C1` | `ExtraTrees` | `564,74` | `8,17%` | `385,72` | `0,9660` | `0,9626` | `0,0079` | `678,22` |
| `C1` | `RandomForest` | `572,28` | `8,28%` | `390,60` | `0,9651` | `0,9629` | `0,0072` | `701,64` |
| `C1` | `XGBoost` | `633,86` | `9,17%` | `439,47` | `0,9572` | `0,9564` | `0,0079` | `12,10` |
| `C1` | `HistGradientBoosting` | `846,33` | `12,24%` | `608,92` | `0,9237` | `0,9287` | `0,0076` | `36,53` |
| `C1` | `DecisionTree` | `1.100,74` | `15,92%` | `795,71` | `0,8709` | `0,8786` | `0,0051` | `12,81` |
| `C1` | `GradientBoosting` | `1.115,11` | `16,13%` | `798,05` | `0,8675` | `0,8799` | `0,0101` | `880,19` |
| `C1` | `AdaBoost` | `2.102,43` | `30,41%` | `1.731,10` | `0,5290` | `0,3366` | `0,3080` | `364,20` |
| `C2` | `ExtraTrees` | `567,42` | `8,21%` | `387,00` | `0,9657` | `0,9620` | `0,0081` | `540,28` |
| `C2` | `RandomForest` | `576,94` | `8,34%` | `392,73` | `0,9645` | `0,9621` | `0,0074` | `680,85` |
| `C2` | `XGBoost` | `627,23` | `9,07%` | `435,01` | `0,9581` | `0,9566` | `0,0088` | `14,51` |
| `C2` | `HistGradientBoosting` | `855,30` | `12,37%` | `615,14` | `0,9221` | `0,9276` | `0,0075` | `33,74` |
| `C2` | `DecisionTree` | `1.104,42` | `15,97%` | `798,82` | `0,8700` | `0,8783` | `0,0056` | `13,00` |
| `C2` | `GradientBoosting` | `1.114,16` | `16,12%` | `797,56` | `0,8677` | `0,8803` | `0,0102` | `651,28` |
| `C2` | `AdaBoost` | `2.179,88` | `31,53%` | `1.823,57` | `0,4937` | `0,3514` | `0,3173` | `424,14` |
| `C3` | `ExtraTrees` | `566,48` | `8,19%` | `386,72` | `0,9658` | `0,9620` | `0,0082` | `374,66` |
| `C3` | `RandomForest` | `576,92` | `8,34%` | `392,88` | `0,9645` | `0,9621` | `0,0074` | `667,20` |
| `C3` | `XGBoost` | `627,23` | `9,07%` | `435,01` | `0,9581` | `0,9566` | `0,0088` | `12,14` |
| `C3` | `HistGradientBoosting` | `855,30` | `12,37%` | `615,14` | `0,9221` | `0,9276` | `0,0075` | `26,79` |
| `C3` | `DecisionTree` | `1.104,42` | `15,97%` | `798,82` | `0,8700` | `0,8784` | `0,0056` | `13,01` |
| `C3` | `GradientBoosting` | `1.114,16` | `16,12%` | `797,56` | `0,8677` | `0,8803` | `0,0102` | `499,14` |
| `C3` | `AdaBoost` | `2.179,88` | `31,53%` | `1.823,57` | `0,4937` | `0,3514` | `0,3173` | `398,85` |
| `C4` | `RandomForest` | `629,96` | `9,11%` | `434,28` | `0,9577` | `0,9528` | `0,0089` | `560,50` |
| `C4` | `ExtraTrees` | `653,71` | `9,46%` | `453,33` | `0,9545` | `0,9472` | `0,0122` | `311,42` |
| `C4` | `XGBoost` | `748,93` | `10,83%` | `531,47` | `0,9402` | `0,9287` | `0,0105` | `7,66` |
| `C4` | `HistGradientBoosting` | `969,66` | `14,02%` | `710,46` | `0,8998` | `0,8977` | `0,0054` | `18,93` |
| `C4` | `DecisionTree` | `1.217,01` | `17,60%` | `890,17` | `0,8422` | `0,8542` | `0,0077` | `8,96` |
| `C4` | `GradientBoosting` | `1.236,32` | `17,88%` | `899,93` | `0,8371` | `0,8488` | `0,0108` | `344,14` |
| `C4` | `AdaBoost` | `1.953,45` | `28,25%` | `1.559,44` | `0,5934` | `0,3986` | `0,3700` | `214,87` |
| `C5` | `RandomForest` | `630,02` | `9,11%` | `434,34` | `0,9577` | `0,9528` | `0,0089` | `568,71` |
| `C5` | `ExtraTrees` | `653,37` | `9,45%` | `453,31` | `0,9545` | `0,9473` | `0,0118` | `280,26` |
| `C5` | `XGBoost` | `748,93` | `10,83%` | `531,47` | `0,9402` | `0,9287` | `0,0105` | `25,94` |
| `C5` | `HistGradientBoosting` | `969,66` | `14,02%` | `710,46` | `0,8998` | `0,8977` | `0,0054` | `134,07` |
| `C5` | `DecisionTree` | `1.217,10` | `17,60%` | `890,19` | `0,8422` | `0,8542` | `0,0077` | `9,51` |
| `C5` | `GradientBoosting` | `1.236,32` | `17,88%` | `899,93` | `0,8371` | `0,8488` | `0,0108` | `343,87` |
| `C5` | `AdaBoost` | `1.953,45` | `28,25%` | `1.559,44` | `0,5934` | `0,3986` | `0,3700` | `225,67` |

---

## 5. Analisis Ablasi Fitur (`Customers` dan Promosi/Musiman)

### A. Ablasi Fitur `Customers` pada C3 (`table6_customer_ablation_c3.csv`)

| Model | R2 (`Without`) | R2 (`With`) | `Delta R2` | RMSE% (`Without`) | RMSE% (`With`) | `Delta RMSE%` |
|---|---:|---:|---:|---:|---:|---:|
| `RandomForest` | `0,8848` | `0,9645` | `+0,0798` | `15,04%` | `8,34%` | `-6,70%` |
| `ExtraTrees` | `0,8727` | `0,9658` | `+0,0932` | `15,81%` | `8,19%` | `-7,62%` |
| `XGBoost` | `0,8288` | `0,9581` | `+0,1293` | `18,34%` | `9,07%` | `-9,26%` |
| `HistGradientBoosting` | `0,6652` | `0,9221` | `+0,2569` | `25,64%` | `12,37%` | `-13,27%` |
| `DecisionTree` | `0,4326` | `0,8700` | `+0,4374` | `33,38%` | `15,97%` | `-17,40%` |
| `GradientBoosting` | `0,3971` | `0,8677` | `+0,4706` | `34,41%` | `16,12%` | `-18,29%` |
| `AdaBoost` | `-1,3228` | `0,4937` | `+1,8165` | `67,53%` | `31,53%` | `-36,00%` |

### B. Ablasi Promosi dan Musiman (`C3 vs C4` & `C3 vs C5`, `table7_seasonality_ablation_c3_vs_*.csv`)

| Model | R2 C3 (`wo`) | R2 C4 (`wo`) | `Delta R2 (C4-C3)` | R2 C5 (`wo`) | `Delta R2 (C5-C3)` | R2 C3 (`w`) | R2 C5 (`w`) | `Delta R2 (w)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `RandomForest` | `0,8848` | `0,7742` | `-0,1106` | `0,7742` | `-0,1106` | `0,9645` | `0,9577` | `-0,0068` |
| `ExtraTrees` | `0,8727` | `0,8335` | `-0,0391` | `0,8320` | `-0,0407` | `0,9658` | `0,9545` | `-0,0113` |
| `XGBoost` | `0,8288` | `0,7581` | `-0,0707` | `0,7581` | `-0,0707` | `0,9581` | `0,9402` | `-0,0178` |
| `HistGradientBoosting` | `0,6652` | `0,5884` | `-0,0768` | `0,5884` | `-0,0768` | `0,9221` | `0,8998` | `-0,0222` |
| `GradientBoosting` | `0,3971` | `0,2858` | `-0,1113` | `0,2858` | `-0,1113` | `0,8677` | `0,8371` | `-0,0306` |
| `DecisionTree` | `0,4326` | `0,2409` | `-0,1917` | `0,2377` | `-0,1949` | `0,8700` | `0,8422` | `-0,0279` |
| `AdaBoost` | `-1,3228` | `-1,3604` | `-0,0376` | `-1,3604` | `-0,0376` | `0,4937` | `0,5934` | `+0,0997` |

---

## 6. Perbandingan Baseline Klasik, Uji Diebold-Mariano, dan Analisis Sensitivitas

### A. Classical Baselines (C3, `Without_Customers`, `table8_classical_baselines_c3.csv`)

| Model | RMSE | RMSE% | MAE | Holdout R2 | CV R2 (5-fold) | CV R2 Std |
|---|---:|---:|---:|---:|---:|---:|
| `Ridge Regression` | `2.696,59` | `39,00%` | `1.958,37` | `0,2252` | `0,1962` | `0,0269` |
| `Seasonal-Naive` | `1.870,05` | `27,05%` | `1.410,41` | `0,6274` | `0,4499` | `0,0966` |
| `ETS` | `1.894,61` | `27,40%` | `1.425,29` | `0,6175` | `0,4990` | `0,0712` |
| `RandomForest` (Best ML) | `1.039,90` | `15,04%` | `699,49` | `0,8848` | `0,8347` | `0,0518` |

### B. Uji Diebold-Mariano Harian (`T = 183` Hari, Newey-West HAC lag=7, Koreksi Holm-Bonferroni, `table10_diebold_mariano_tests.csv`)

| Perbandingan | Loss | DM Stat | `p_Raw` | `p_Holm` | Sig |
|---|---|---:|---:|---:|:---:|
| `RF vs. ET, Without Customers (top-2)` | MAE | `-4,3619` | `1,29e-05` | `1,16e-04` | `***` |
| `RF vs. ET, Without Customers (top-2)` | MSE | `-4,3447` | `1,39e-05` | `1,16e-04` | `***` |
| `RF vs. Ridge (baseline)` | MAE | `-42,1264` | `0,00e+00` | `0,00e+00` | `***` |
| `RF vs. Ridge (baseline)` | MSE | `-15,6085` | `6,37e-55` | `9,56e-54` | `***` |
| `RF vs. Seasonal-Naive (baseline)` | MAE | `-16,5206` | `2,61e-61` | `4,44e-60` | `***` |
| `RF vs. Seasonal-Naive (baseline)` | MSE | `-7,5460` | `4,49e-14` | `5,83e-13` | `***` |
| `RF vs. ETS (baseline)` | MAE | `-15,7779` | `4,42e-56` | `7,06e-55` | `***` |
| `RF vs. ETS (baseline)` | MSE | `-7,8960` | `2,88e-15` | `4,03e-14` | `***` |
| `RF: C1 vs. C2 (preprocessing effect)` | MAE | `0,7785` | `4,36e-01` | `9,16e-01` | `ns` |
| `RF: C1 vs. C2 (preprocessing effect)` | MSE | `0,0777` | `9,38e-01` | `9,38e-01` | `ns` |
| `RF: C2 vs. C3 (zero-variance effect)` | MAE | `1,1432` | `2,53e-01` | `9,16e-01` | `ns` |
| `RF: C2 vs. C3 (zero-variance effect)` | MSE | `1,2029` | `2,29e-01` | `9,16e-01` | `ns` |
| `RF: C3 vs. C4 (paper ablation comparison)` | MAE | `-6,2086` | `5,34e-10` | `6,30e-09` | `***` |
| `RF: C3 vs. C4 (paper ablation comparison)` | MSE | `-4,2065` | `2,59e-05` | `1,65e-04` | `***` |
| `RF: C3 vs. C5 (seasonal/promotional ablation)` | MAE | `-6,2115` | `5,25e-10` | `6,30e-09` | `***` |
| `RF: C3 vs. C5 (seasonal/promotional ablation)` | MSE | `-4,2279` | `2,36e-05` | `1,65e-04` | `***` |
| `RF vs. ET, With Customers (ablation)` | MAE | `4,8968` | `9,74e-07` | `9,74e-06` | `***` |
| `RF vs. ET, With Customers (ablation)` | MSE | `3,8455` | `1,20e-04` | `6,02e-04` | `***` |

### C. Analisis Sensitivitas `RandomForest` (C3, `Without_Customers`, `table12_sensitivity_analysis.csv`)

Scope: evaluasi empat konfigurasi `RandomForest` (sesuai preferensi fokus analisis pada `RandomForest`).

| Hyperparameter Setting | RMSE | RMSE% | MAE | Holdout R2 | CV R2 | CV R2 Std | Elapsed (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Reference (n_estimators=100)` | `1.039,90` | `15,04%` | `699,49` | `0,8848` | `0,8347` | `0,0518` | `355,78` |
| `n_estimators = 50` | `1.044,07` | `15,10%` | `702,36` | `0,8839` | `0,8329` | `0,0516` | `189,31` |
| `n_estimators = 200` | `1.039,32` | `15,03%` | `698,67` | `0,8849` | `0,8353` | `0,0519` | `698,70` |
| `max_depth = 15 (reduced complexity)` | `1.738,71` | `25,15%` | `1.221,29` | `0,6779` | `0,6776` | `0,0386` | `220,56` |

---

## 7. Interpretabilitas Model: Feature Importance & SHAP (`500` Sampel Validasi)

### A. Agregasi Kategori SHAP (`shap_categories_*.csv`)

| Kategori Fitur | Share `Without_Customers` (`RandomForest`) | Share `With_Customers` (`ExtraTrees`) |
|---|---:|---:|
| `Customer` | Tidak tersedia (`N/A`) | `41,24%` |
| `Promotional` | `39,39%` | `23,73%` |
| `Store` | `22,26%` | `19,80%` |
| `Competition` | `20,18%` | `8,42%` |
| `Calendar/Temporal` | `18,16%` | `6,81%` |

### B. Top-10 Fitur SHAP vs Impurity Feature Importance

**Skenario `Without_Customers` (`RandomForest`):**
- **Top-5 SHAP (`Mean |SHAP|`, Share%):** `Promo` (`1.065,73`, `23,46%`), `CompetitionDistance` (`510,93`, `11,24%`), `DayOfWeek` (`345,54`, `7,61%`), `Store` (`317,44`, `6,99%`), `Promo2` (`310,75`, `6,84%`).
- **Top-5 Impurity Importance:** `CompetitionDistance` (`0,185`), `Store` (`0,155`), `Promo` (`0,134`), `CompetitionOpenSinceYear` (`0,081`), `CompetitionOpenSinceMonth` (`0,070`).

**Skenario `With_Customers` (`ExtraTrees`):**
- **Top-5 SHAP (`Mean |SHAP|`, Share%):** `Customers` (`1.839,94`, `41,24%`), `Promo` (`754,60`, `16,91%`), `StoreType_d` (`531,75`, `11,92%`), `CompetitionDistance` (`258,80`, `5,80%`), `DayOfWeek` (`139,33`, `3,12%`).
- **Top-5 Impurity Importance:** `Customers` (`0,652`), `Promo` (`0,115`), `StoreType_d` (`0,033`), `CompetitionDistance` (`0,032`), `DayOfWeek` (`0,021`).

---

## 8. Rincian Total Runtime Komputasi

Total waktu komputasi efektif yang tercatat pada seluruh tahapan eksperimen adalah sekitar **10,9 jam** (tidak termasuk waktu jeda ketika laptop sempat sleep sebelum checkpoint dilanjutkan):

1. **Benchmark 35 Run `Without_Customers` (7 model x C1-C5, 5-fold CV):** `8.265,32 detik` (`2,30 jam`).
2. **Benchmark 35 Run `With_Customers` (7 model x C1-C5, 5-fold CV):** `10.089,79 detik` (`2,80 jam`).
3. **Tahap Akhir Lengkap (`task-299`):** `5 jam 42 menit 39 detik` (`5,71 jam`), terdiri atas:
   - Classical baselines (`table8`) dan Diebold-Mariano (`table10`): `~1 menit 26 detik`.
   - Sensitivity analysis (`table12`): `24 menit 24 detik` (`1.464,35 detik` / `0,41 jam`).
   - Refit C3 terbaik + `fig3a`/`fig5` + `SHAP Without_Customers` (`RandomForest`, 500 sampel): `~1 jam 58 menit`.
   - Refit C3 terbaik + `fig3b`/`fig6` + `SHAP With_Customers` (`ExtraTrees`, 500 sampel): `~3 jam 18 menit`.
4. **EDA & Split Comparison (70:30, 80:20, 90:10 pada data penuh):** `14 detik` (`eda.py`) + `5 menit 26 detik` (`compare_splits.py`) = `~0,09 jam`.
