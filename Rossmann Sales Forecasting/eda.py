"""Exploratory Data Analysis (EDA) & methodology diagrams for Rossmann Sales Forecasting.

Generates:
- 4 CSV summary tables in outputs/tables/ (for BAB IV Section 4.1)
- 2 methodology diagrams in outputs/figures/ (for BAB III Sections 3.1 & 3.7)
- 11 EDA figures in outputs/figures/ (for BAB IV Section 4.1)

Usage:
    python eda.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd
import seaborn as sns

from src.config import DATA_DIR, FIGURES_DIR, TABLES_DIR
from src.data_loader import load_rossmann_data
from src.plot_style import (
    PALETTE,
    SERIES_COLORS,
    add_header_and_footer,
    apply_consulting_style,
    format_thousands,
    save_figure,
    style_axes,
)


def _read_raw_merged(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """Read raw train.csv and store.csv without operational filtering."""
    def _read_csv(path: Path) -> pd.DataFrame:
        with path.open(encoding="utf-8-sig") as f:
            header = f.readline()
        sep = ";" if header.count(";") > header.count(",") else ","
        return pd.read_csv(path, sep=sep, low_memory=False)

    train_df = _read_csv(Path(data_dir) / "train.csv")
    store_df = _read_csv(Path(data_dir) / "store.csv")
    merged = train_df.merge(store_df, on="Store", how="left")
    if "StateHoliday" in merged.columns:
        merged["StateHoliday"] = merged["StateHoliday"].astype(str)
    sample = str(merged["Date"].iloc[0])
    fmt = "%d/%m/%Y" if "/" in sample else "%Y-%m-%d"
    merged["Date"] = pd.to_datetime(merged["Date"], format=fmt, errors="raise")
    return merged


def export_eda_tables(raw_df: pd.DataFrame, op_df: pd.DataFrame) -> None:
    """Compute and save Table 7 EDA summary CSVs."""
    TABLES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Dataset Profile
    n_raw = len(raw_df)
    n_op = len(op_df)
    n_closed_or_zero = n_raw - n_op
    n_open_zero_sales = int(((raw_df["Open"] == 1) & (raw_df["Sales"] <= 0)).sum())
    n_closed = int((raw_df["Open"] == 0).sum())

    profile_rows = [
        {"Metric": "Raw merged rows (train + store)", "Value": f"{n_raw:,}"},
        {"Metric": "Operational rows (Open == 1 & Sales > 0)", "Value": f"{n_op:,}"},
        {"Metric": "Filtered out rows (Closed or Sales == 0)", "Value": f"{n_closed_or_zero:,} ({100 * n_closed_or_zero / n_raw:.2f}%)"},
        {"Metric": "Closed store days (Open == 0)", "Value": f"{n_closed:,} ({100 * n_closed / n_raw:.2f}%)"},
        {"Metric": "Open days with zero sales (Open == 1 & Sales == 0)", "Value": f"{n_open_zero_sales:,}"},
        {"Metric": "Unique stores", "Value": f"{op_df['Store'].nunique():,}"},
        {"Metric": "Date range (operational)", "Value": f"{op_df['Date'].min().date()} to {op_df['Date'].max().date()}"},
        {"Metric": "Unique operational dates", "Value": f"{op_df['Date'].nunique():,}"},
    ]
    pd.DataFrame(profile_rows).to_csv(TABLES_DIR / "eda_dataset_profile.csv", index=False)

    # 2. Missing Values (Raw Merged vs Operational)
    missing_rows = []
    for col in raw_df.columns:
        miss_raw = int(raw_df[col].isna().sum())
        miss_op = int(op_df[col].isna().sum()) if col in op_df.columns else 0
        missing_rows.append({
            "Column": col,
            "Dtype": str(raw_df[col].dtype),
            "Missing_Raw": miss_raw,
            "Missing_Raw_Pct": round(100.0 * miss_raw / n_raw, 2),
            "Missing_Operational": miss_op,
            "Missing_Operational_Pct": round(100.0 * miss_op / n_op, 2),
        })
    pd.DataFrame(missing_rows).to_csv(TABLES_DIR / "eda_missing_values.csv", index=False)

    # 3. Descriptive Statistics
    num_cols = [
        ("Sales (Raw)", raw_df["Sales"]),
        ("Sales (Operational)", op_df["Sales"]),
        ("Customers (Operational)", op_df["Customers"]),
        ("CompetitionDistance", op_df["CompetitionDistance"]),
        ("CompetitionOpenSinceYear", op_df["CompetitionOpenSinceYear"]),
        ("Promo2SinceYear", op_df["Promo2SinceYear"]),
    ]
    desc_rows = []
    for label, s in num_cols:
        clean = s.dropna()
        desc_rows.append({
            "Variable": label,
            "Count": int(clean.count()),
            "Mean": round(float(clean.mean()), 2),
            "Std": round(float(clean.std()), 2),
            "Min": round(float(clean.min()), 2),
            "Q25": round(float(clean.quantile(0.25)), 2),
            "Median": round(float(clean.median()), 2),
            "Q75": round(float(clean.quantile(0.75)), 2),
            "Max": round(float(clean.max()), 2),
            "Skewness": round(float(clean.skew()), 3),
        })
    pd.DataFrame(desc_rows).to_csv(TABLES_DIR / "eda_descriptive_stats.csv", index=False)

    # 4. Group Summaries
    group_frames = []
    op_tmp = op_df.copy()
    op_tmp["PromoInterval_Clean"] = op_tmp["PromoInterval"].fillna("None").replace("", "None")
    for col in ["Promo", "Promo2", "PromoInterval_Clean", "StateHoliday", "SchoolHoliday", "StoreType", "Assortment", "DayOfWeek"]:
        g = (
            op_tmp.groupby(col, dropna=False)["Sales"]
            .agg(["count", "mean", "median", "std"])
            .reset_index()
            .rename(columns={col: "Category"})
        )
        g.insert(0, "Feature", col)
        g["Share_Pct"] = (g["count"] / len(op_tmp) * 100).round(2)
        g["mean"] = g["mean"].round(2)
        g["median"] = g["median"].round(2)
        g["std"] = g["std"].round(2)
        group_frames.append(g)
    pd.concat(group_frames, ignore_index=True).to_csv(TABLES_DIR / "eda_group_summaries.csv", index=False)


def generate_methodology_diagrams(op_df: pd.DataFrame) -> None:
    """Create Fig 1 (Research Flowchart) and Fig 2 (Chronological Split & CV Schema)."""
    # --- Fig 1: Research Flowchart (BAB III 3.1) ---
    fig, ax = plt.subplots(figsize=(13.5, 6.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56)
    ax.axis("off")

    boxes = [
        (3, 33, 21, 16, "1. Data Mentah", "train.csv (1.017.209)\n+ store.csv (1.115 toko)\nMerge on Store", PALETTE["slate"]),
        (28, 33, 21, 16, "2. Filter & Kalender", "Open == 1 & Sales > 0\n(844.338 baris)\nDate_Year/Month/Day", PALETTE["blue"]),
        (53, 33, 21, 16, "3. Validasi Temporal", "Holdout 80/20 batas\ntanggal utuh + 5-fold\nTimeSeriesSplit", PALETTE["navy"]),
        (78, 33, 19, 16, "4. Praproses C1-C5", "Fold-safe Pipeline\nImputasi, One-Hot,\nVarianceThreshold, Ablasi", PALETTE["teal"]),
        (78, 7, 19, 16, "5. Pelatihan Model", "7 Tree-Based Models\n(2 Skenario Customers)\n+ 3 Baseline Klasik", PALETTE["navy"]),
        (53, 7, 21, 16, "6. Evaluasi & Uji DM", "RMSE, RMSE%, MAE, R²\nDiebold-Mariano HAC\n& Holm-Bonferroni", PALETTE["blue"]),
        (28, 7, 21, 16, "7. Interpretasi & Uji", "Sensitivitas (depth/trees)\nFeature Importance\n& SHAP (500 sampel)", PALETTE["amber"]),
        (3, 7, 21, 16, "8. Replikasi & Ekstensi", "Perbandingan vs Paper\n& Split 70:30 / 80:20\n/ 90:10 (RF C3)", PALETTE["teal"]),
    ]

    for x, y, w, h, heading, body, color in boxes:
        card = mpatches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.6,rounding_size=1.4",
            facecolor=PALETTE["card_bg"],
            edgecolor=color,
            linewidth=2.0,
        )
        ax.add_patch(card)
        header_bar = mpatches.FancyBboxPatch(
            (x, y + h - 4.4), w, 4.4,
            boxstyle="round,pad=0.6,rounding_size=1.1",
            facecolor=color,
            edgecolor=color,
            linewidth=1.0,
        )
        ax.add_patch(header_bar)
        ax.text(x + w / 2, y + h - 2.1, heading, color="#FFFFFF", fontsize=9.5, fontweight="bold", ha="center", va="center")
        ax.text(x + w / 2, y + (h - 4.4) / 2, body, color=PALETTE["ink"], fontsize=8.5, ha="center", va="center", linespacing=1.35)

    arrow_kw = dict(arrowstyle="-|>,head_width=0.5,head_length=0.7", color=PALETTE["navy"], lw=1.8)
    for x1, y1, x2, y2 in [
        (24.8, 41, 27.2, 41),
        (49.8, 41, 52.2, 41),
        (74.8, 41, 77.2, 41),
        (87.5, 32.2, 87.5, 23.8),
        (77.2, 15, 74.8, 15),
        (52.2, 15, 49.8, 15),
        (27.2, 15, 24.8, 15),
    ]:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=arrow_kw)

    add_header_and_footer(
        fig,
        "Kerangka Alur Penelitian End-to-End (Replikasi + Ekstensi)",
        "Pipeline bebas kebocoran data (fold-safe) dari data mentah hingga evaluasi statistik dan interpretabilitas",
        source="Sumber: Rancangan metodologi proyek berdasarkan Albassam et al. (2026) dan ekstensi split kronologis",
        top_rect=0.89,
    )
    save_figure(fig, FIGURES_DIR / "fig1_research_flowchart.png")

    # --- Fig 2: Chronological Split & TimeSeriesSplit Schema (BAB III 3.7) ---
    unique_dates = np.sort(op_df["Date"].unique())
    n_days = len(unique_dates)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 6.2), gridspec_kw={"height_ratios": [1, 1.35]})

    # Top: Holdout splits 70:30, 80:20, 90:10
    ratios = [("70:30 (Ekstensi)", 0.70), ("80:20 (Utama / Paper)", 0.80), ("90:10 (Ekstensi)", 0.90)]
    for idx, (label, frac) in enumerate(ratios):
        split_idx = int(len(op_df) * frac)
        cutoff_date = op_df.iloc[split_idx]["Date"]
        cut_pos = int(op_df["Date"].searchsorted(cutoff_date, side="left"))
        train_pct = 100.0 * cut_pos / len(op_df)
        test_pct = 100.0 - train_pct
        ax1.barh(idx, train_pct, height=0.52, color=PALETTE["navy"], label="Training" if idx == 0 else "")
        ax1.barh(idx, test_pct, left=train_pct, height=0.52, color=PALETTE["amber"], label="Testing (Holdout)" if idx == 0 else "")
        ax1.text(train_pct / 2, idx, f"Train {train_pct:.1f}% (s.d. {pd.Timestamp(cutoff_date - pd.Timedelta(days=1)).date()})",
                 color="#FFFFFF", fontsize=8.5, fontweight="bold", ha="center", va="center")
        ax1.text(train_pct + test_pct / 2, idx, f"Test {test_pct:.1f}%",
                 color=PALETTE["ink"], fontsize=8.5, fontweight="bold", ha="center", va="center")

    ax1.set_yticks(range(len(ratios)))
    ax1.set_yticklabels([r[0] for r in ratios], fontweight="bold")
    ax1.set_xlim(0, 100)
    ax1.set_ylim(-0.55, 2.95)
    ax1.set_xlabel("Proporsi Baris Operasional (%)")
    ax1.set_title("A. Pembagian Holdout Kronologis pada Batas Tanggal Utuh", loc="left", fontsize=11, pad=8)
    ax1.legend(loc="upper right", ncol=2)
    style_axes(ax1, grid_axis="x")

    # Bottom: 5-fold TimeSeriesSplit expanding window on unique dates
    from sklearn.model_selection import TimeSeriesSplit
    tscv = TimeSeriesSplit(n_splits=5)
    for fold_idx, (tr_idx, te_idx) in enumerate(tscv.split(unique_dates)):
        tr_len = len(tr_idx)
        te_len = len(te_idx)
        tr_start = tr_idx[0]
        te_start = te_idx[0]
        ax2.barh(fold_idx, tr_len, left=tr_start, height=0.52, color=PALETTE["navy"], label="Train Fold" if fold_idx == 0 else "")
        ax2.barh(fold_idx, te_len, left=te_start, height=0.52, color=PALETTE["blue"], label="Validation Fold" if fold_idx == 0 else "")
        ax2.text(tr_start + tr_len / 2, fold_idx, f"{tr_len} hari", color="#FFFFFF", fontsize=8, ha="center", va="center")
        ax2.text(te_start + te_len / 2, fold_idx, f"{te_len} hari", color="#FFFFFF", fontsize=8, ha="center", va="center")

    ax2.set_yticks(range(5))
    ax2.set_yticklabels([f"Fold {i+1}" for i in range(5)], fontweight="bold")
    ax2.invert_yaxis()
    ax2.set_xlim(0, n_days)
    ax2.set_xlabel(f"Indeks Tanggal Unik Kronologis (Total = {n_days} hari: 2013-01-01 s.d. 2015-07-31)")
    ax2.set_title("B. Validasi Silang 5-Fold TimeSeriesSplit (Expanding Window pada Tanggal Unik)", loc="left", fontsize=11, pad=8)
    ax2.legend(loc="upper right", ncol=2)
    style_axes(ax2, grid_axis="x")

    add_header_and_footer(
        fig,
        "Strategi Validasi Temporal: Holdout Kronologis dan 5-Fold Expanding Window",
        "Semua toko pada tanggal yang sama selalu berada di sisi yang sama untuk mencegah kebocoran data waktu",
        top_rect=0.88,
    )
    save_figure(fig, FIGURES_DIR / "fig2_chronological_split_and_cv.png")


def generate_eda_figures(raw_df: pd.DataFrame, op_df: pd.DataFrame) -> None:
    """Generate the 11 consulting-styled EDA figures for BAB IV Section 4.1."""
    # 1. Sales Distribution + Open/Closed Share (4.1.2 & 4.1.3)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0))
    sales = op_df["Sales"].to_numpy()
    mean_s = float(np.mean(sales))
    med_s = float(np.median(sales))

    ax1.hist(sales, bins=55, color=PALETTE["blue"], alpha=0.85, edgecolor="#FFFFFF", linewidth=0.4)
    ax1.axvline(mean_s, color=PALETTE["amber"], lw=2.0, ls="--", label=f"Mean: {mean_s:,.0f}")
    ax1.axvline(med_s, color=PALETTE["teal"], lw=2.0, ls="-", label=f"Median: {med_s:,.0f}")
    ax1.set_xlabel("Penjualan Harian (Sales)")
    ax1.set_ylabel("Frekuensi Hari-Toko")
    ax1.set_title("Distribusi Penjualan Skala Asli (Skewed Kanan)", loc="left", fontsize=11)
    format_thousands(ax1, "both")
    ax1.legend(loc="upper right")
    style_axes(ax1, "y")

    log_sales = np.log1p(sales)
    ax2.hist(log_sales, bins=55, color=PALETTE["navy"], alpha=0.85, edgecolor="#FFFFFF", linewidth=0.4)
    ax2.set_xlabel("log1p(Sales)")
    ax2.set_ylabel("Frekuensi Hari-Toko")
    ax2.set_title("Distribusi log1p(Sales) Mendekati Normal", loc="left", fontsize=11)
    format_thousands(ax2, "y")
    style_axes(ax2, "y")

    n_raw = len(raw_df)
    n_op = len(op_df)
    pct_op = 100.0 * n_op / n_raw
    ax2.text(
        0.04, 0.93,
        f"Data Mentah: {n_raw:,} baris\nOperasional (Open=1, Sales>0): {n_op:,} ({pct_op:.1f}%)\nTutup / Sales=0: {n_raw - n_op:,} ({100 - pct_op:.1f}%)",
        transform=ax2.transAxes, fontsize=8.5, va="top",
        bbox=dict(boxstyle="round,pad=0.45", facecolor=PALETTE["card_bg"], edgecolor=PALETTE["light_slate"]),
    )

    add_header_and_footer(
        fig,
        f"Distribusi Sales Hari Operasional Condong Kanan (Mean {mean_s:,.0f} vs Median {med_s:,.0f})",
        "Penyaringan Open == 1 dan Sales > 0 mempertahankan 83,0% baris dan menghapus hari toko tutup",
        top_rect=0.86,
    )
    save_figure(fig, FIGURES_DIR / "eda_01_sales_distribution.png")

    # 2. Temporal Trend Daily & Monthly YoY (4.1.4)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.0), gridspec_kw={"width_ratios": [1.35, 1]})
    daily_mean = op_df.groupby("Date")["Sales"].mean()
    rolling_7 = daily_mean.rolling(7, min_periods=1).mean()
    rolling_30 = daily_mean.rolling(30, min_periods=1).mean()

    ax1.plot(daily_mean.index, daily_mean.values, color=PALETTE["soft_blue"], lw=0.8, label="Rata-rata Harian")
    ax1.plot(rolling_7.index, rolling_7.values, color=PALETTE["blue"], lw=1.3, label="Moving Avg 7 Hari")
    ax1.plot(rolling_30.index, rolling_30.values, color=PALETTE["navy"], lw=2.2, label="Moving Avg 30 Hari")
    ax1.set_xlabel("Tanggal")
    ax1.set_ylabel("Rata-rata Sales per Toko")
    ax1.set_title("Tren Penjualan Harian (Jan 2013 - Jul 2015)", loc="left", fontsize=11)
    format_thousands(ax1, "y")
    ax1.legend(loc="upper left")
    style_axes(ax1, "y")

    monthly_yoy = op_df.groupby(["Date_Year", "Date_Month"])["Sales"].mean().unstack(0)
    year_colors = {2013: PALETTE["slate"], 2014: PALETTE["blue"], 2015: PALETTE["amber"]}
    for yr in sorted(monthly_yoy.columns):
        ax2.plot(monthly_yoy.index, monthly_yoy[yr], marker="o", ms=4.5, lw=2.2, color=year_colors.get(yr, PALETTE["navy"]), label=str(yr))
    ax2.set_xticks(range(1, 13))
    ax2.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"], fontsize=8.5)
    ax2.set_xlabel("Bulan")
    ax2.set_ylabel("Rata-rata Sales")
    ax2.set_title("Perbandingan Pola Bulanan Antar Tahun", loc="left", fontsize=11)
    format_thousands(ax2, "y")
    ax2.legend(loc="upper left")
    style_axes(ax2, "y")

    add_header_and_footer(
        fig,
        "Tren Penjualan Relatif Stabil dengan Lonjakan Musiman Kuat di Bulan Desember",
        "Rata-rata penjualan 2015 (Jan-Jul) konsisten sedikit lebih tinggi dibanding 2013 dan 2014",
        top_rect=0.86,
    )
    save_figure(fig, FIGURES_DIR / "eda_02_sales_trend.png")

    # 3. Seasonality: DayOfWeek & Month (4.1.5)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0))
    dow_names = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
    dow_stats = op_df.groupby("DayOfWeek")["Sales"].agg(["mean", "count"]).reindex(range(1, 8))
    dow_colors = [PALETTE["navy"] if d == 1 else (PALETTE["amber"] if d == 7 else PALETTE["blue"]) for d in range(1, 8)]
    bars1 = ax1.bar(dow_names, dow_stats["mean"], color=dow_colors, width=0.62)
    for bar, val in zip(bars1, dow_stats["mean"]):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 120, f"{val:,.0f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    ax1.set_ylim(0, dow_stats["mean"].max() * 1.16)
    ax1.set_xlabel("Hari dalam Minggu (DayOfWeek)")
    ax1.set_ylabel("Rata-rata Sales")
    ax1.set_title("Rata-rata Sales per Hari dalam Minggu", loc="left", fontsize=11)
    format_thousands(ax1, "y")
    style_axes(ax1, "y")

    mon_names = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    mon_mean = op_df.groupby("Date_Month")["Sales"].mean().reindex(range(1, 13))
    mon_colors = [PALETTE["amber"] if m == 12 else PALETTE["navy"] for m in range(1, 13)]
    bars2 = ax2.bar(mon_names, mon_mean, color=mon_colors, width=0.65)
    for bar, val in zip(bars2, mon_mean):
        ax2.text(bar.get_x() + bar.get_width() / 2, val + 120, f"{val:,.0f}", ha="center", va="bottom", fontsize=8, fontweight="bold")
    ax2.set_ylim(0, mon_mean.max() * 1.16)
    ax2.set_xlabel("Bulan")
    ax2.set_ylabel("Rata-rata Sales")
    ax2.set_title("Rata-rata Sales per Bulan (Puncak di Desember)", loc="left", fontsize=11)
    format_thousands(ax2, "y")
    style_axes(ax2, "y")

    add_header_and_footer(
        fig,
        "Musiman Mingguan Memuncak di Hari Senin; Musiman Tahunan Memuncak di Desember",
        "Toko yang buka di hari Minggu (hanya sedikit toko khusus) mencatat rata-rata transaksi per toko paling tinggi",
        top_rect=0.86,
    )
    save_figure(fig, FIGURES_DIR / "eda_03_seasonality.png")

    # 4. Promo Effect (4.1.6)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0))
    promo_means = op_df.groupby("Promo")["Sales"].mean()
    uplift_pct = (promo_means[1] / promo_means[0] - 1.0) * 100.0

    bp = ax1.boxplot(
        [op_df.loc[op_df["Promo"] == 0, "Sales"].values, op_df.loc[op_df["Promo"] == 1, "Sales"].values],
        tick_labels=["Tanpa Promo (0)", "Promo Aktif (1)"],
        patch_artist=True,
        showfliers=False,
        medianprops=dict(color="#FFFFFF", lw=2.0),
        widths=0.45,
    )
    bp["boxes"][0].set_facecolor(PALETTE["slate"])
    bp["boxes"][1].set_facecolor(PALETTE["teal"])
    for i, val in enumerate([promo_means[0], promo_means[1]], start=1):
        ax1.scatter([i], [val], color=PALETTE["amber"], zorder=5, s=55, label="Mean" if i == 1 else "")
        ax1.text(i + 0.25, val, f"Mean:\n{val:,.0f}", fontsize=8.5, fontweight="bold", va="center", color=PALETTE["ink"])
    ax1.set_ylabel("Penjualan Harian (Sales)")
    ax1.set_title("Sebaran Sales Tanpa vs Dengan Promo", loc="left", fontsize=11)
    format_thousands(ax1, "y")
    style_axes(ax1, "y")

    promo_by_type = op_df.groupby(["StoreType", "Promo"])["Sales"].mean().unstack()
    x = np.arange(len(promo_by_type.index))
    w = 0.36
    b0 = ax2.bar(x - w / 2, promo_by_type[0], width=w, color=PALETTE["slate"], label="Tanpa Promo (0)")
    b1 = ax2.bar(x + w / 2, promo_by_type[1], width=w, color=PALETTE["teal"], label="Promo Aktif (1)")
    for bars in (b0, b1):
        for bar in bars:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + 130, f"{h:,.0f}", ha="center", va="bottom", fontsize=8)
    ax2.set_xticks(x)
    ax2.set_xticklabels([f"Tipe {t.upper()}" for t in promo_by_type.index], fontweight="bold")
    ax2.set_ylim(0, promo_by_type.max().max() * 1.16)
    ax2.set_ylabel("Rata-rata Sales")
    ax2.set_title("Efek Promo Berdasarkan Tipe Toko", loc="left", fontsize=11)
    format_thousands(ax2, "y")
    ax2.legend(loc="upper right")
    style_axes(ax2, "y")

    add_header_and_footer(
        fig,
        f"Promo Meningkatkan Rata-rata Penjualan Secara Signifikan (+{uplift_pct:.1f}%)",
        f"Tanpa promo rata-rata {promo_means[0]:,.0f} vs saat promo {promo_means[1]:,.0f}; konsisten di seluruh tipe toko",
        top_rect=0.86,
    )
    save_figure(fig, FIGURES_DIR / "eda_04_promo_effect.png")

    # 5. Promo2 & PromoInterval (4.1.7)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0))
    p2_means = op_df.groupby("Promo2")["Sales"].mean()
    bp2 = ax1.boxplot(
        [op_df.loc[op_df["Promo2"] == 0, "Sales"].values, op_df.loc[op_df["Promo2"] == 1, "Sales"].values],
        tick_labels=["Tidak Ikut Promo2 (0)", "Ikut Promo2 (1)"],
        patch_artist=True,
        showfliers=False,
        medianprops=dict(color="#FFFFFF", lw=2.0),
        widths=0.45,
    )
    bp2["boxes"][0].set_facecolor(PALETTE["navy"])
    bp2["boxes"][1].set_facecolor(PALETTE["blue"])
    for i, val in enumerate([p2_means[0], p2_means[1]], start=1):
        ax1.text(i + 0.25, val, f"Mean:\n{val:,.0f}", fontsize=8.5, fontweight="bold", va="center")
    ax1.set_ylabel("Penjualan Harian (Sales)")
    ax1.set_title("Distribusi Sales Menurut Partisipasi Promo2", loc="left", fontsize=11)
    format_thousands(ax1, "y")
    style_axes(ax1, "y")

    op_tmp = op_df.copy()
    op_tmp["PromoInterval_Clean"] = op_tmp["PromoInterval"].fillna("Tidak Ada").replace("", "Tidak Ada")
    pi_means = op_tmp.groupby("PromoInterval_Clean")["Sales"].mean().sort_values(ascending=True)
    pi_colors = [PALETTE["navy"] if k == "Tidak Ada" else PALETTE["blue"] for k in pi_means.index]
    bars_pi = ax2.barh(pi_means.index, pi_means.values, color=pi_colors, height=0.52)
    for bar, val in zip(bars_pi, pi_means.values):
        ax2.text(val + 120, bar.get_y() + bar.get_height() / 2, f"{val:,.0f}", va="center", fontsize=8.5, fontweight="bold")
    ax2.set_xlim(0, pi_means.max() * 1.18)
    ax2.set_xlabel("Rata-rata Sales")
    ax2.set_title("Rata-rata Sales Berdasarkan PromoInterval", loc="left", fontsize=11)
    format_thousands(ax2, "x")
    style_axes(ax2, "x")

    add_header_and_footer(
        fig,
        f"Toko Tanpa Promo2 Justru Memiliki Rata-rata Penjualan Lebih Tinggi ({p2_means[0]:,.0f} vs {p2_means[1]:,.0f})",
        "Program Promo2 berkelanjutan lebih banyak diikuti oleh toko dengan volume dasar lebih rendah",
        top_rect=0.86,
    )
    save_figure(fig, FIGURES_DIR / "eda_05_promo2_effect.png")

    # 6. Holidays: StateHoliday & SchoolHoliday (4.1.8)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0))
    sh_labels = {"0": "Normal (0)", "a": "Public (a)", "b": "Easter (b)", "c": "Christmas (c)"}
    sh_stats = op_df.groupby("StateHoliday")["Sales"].agg(["mean", "count"]).reindex(["0", "a", "b", "c"]).dropna()
    sh_colors = [PALETTE["navy"] if k == "0" else PALETTE["amber"] for k in sh_stats.index]
    bars_sh = ax1.bar([sh_labels[k] for k in sh_stats.index], sh_stats["mean"], color=sh_colors, width=0.55)
    for bar, (val, cnt) in zip(bars_sh, zip(sh_stats["mean"], sh_stats["count"])):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 140, f"{val:,.0f}\n(n={cnt:,})", ha="center", va="bottom", fontsize=8, fontweight="bold")
    ax1.set_ylim(0, sh_stats["mean"].max() * 1.22)
    ax1.set_ylabel("Rata-rata Sales (Saat Toko Buka)")
    ax1.set_title("Rata-rata Sales Menurut StateHoliday", loc="left", fontsize=11)
    format_thousands(ax1, "y")
    style_axes(ax1, "y")

    sch_stats = op_df.groupby("SchoolHoliday")["Sales"].agg(["mean", "count"]).reindex([0, 1])
    bars_sch = ax2.bar(["Bukan Libur Sekolah (0)", "Libur Sekolah (1)"], sch_stats["mean"], color=[PALETTE["slate"], PALETTE["blue"]], width=0.48)
    for bar, (val, cnt) in zip(bars_sch, zip(sch_stats["mean"], sch_stats["count"])):
        ax2.text(bar.get_x() + bar.get_width() / 2, val + 120, f"{val:,.0f}\n(n={cnt:,})", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    ax2.set_ylim(0, sch_stats["mean"].max() * 1.20)
    ax2.set_ylabel("Rata-rata Sales")
    ax2.set_title("Rata-rata Sales Saat Libur Sekolah", loc="left", fontsize=11)
    format_thousands(ax2, "y")
    style_axes(ax2, "y")

    add_header_and_footer(
        fig,
        "Hari Libur Nasional Jarang Buka Namun Toko yang Buka Mencatat Penjualan Tinggi",
        "Hanya sebagian kecil toko tetap beroperasi saat libur nasional (n sangat kecil dibanding hari normal)",
        top_rect=0.86,
    )
    save_figure(fig, FIGURES_DIR / "eda_06_holidays.png")

    # 7. StoreType x Assortment (4.1.9)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0))
    piv = op_df.groupby(["StoreType", "Assortment"])["Sales"].mean().unstack()
    cmap_blue = LinearSegmentedColormap.from_list("consulting_blue", ["#F8FAFC", PALETTE["soft_blue"], PALETTE["blue"], PALETTE["navy"]])
    sns.heatmap(
        piv, annot=True, fmt=",.0f", cmap=cmap_blue, linewidths=1.2, linecolor="#FFFFFF",
        cbar_kws={"label": "Rata-rata Sales"}, ax=ax1,
    )
    ax1.set_xlabel("Assortment (a=Basic, b=Extra, c=Extended)")
    ax1.set_ylabel("StoreType")
    ax1.set_title("Heatmap Rata-rata Sales: StoreType x Assortment", loc="left", fontsize=11)

    types_order = sorted(op_df["StoreType"].unique())
    bp_st = ax2.boxplot(
        [op_df.loc[op_df["StoreType"] == t, "Sales"].values for t in types_order],
        tick_labels=[f"Tipe {t.upper()}" for t in types_order],
        patch_artist=True,
        showfliers=False,
        medianprops=dict(color="#FFFFFF", lw=2.0),
        widths=0.5,
    )
    for box, col in zip(bp_st["boxes"], [PALETTE["blue"], PALETTE["amber"], PALETTE["teal"], PALETTE["navy"]]):
        box.set_facecolor(col)
    ax2.set_ylabel("Penjualan Harian (Sales)")
    ax2.set_title("Sebaran Sales per StoreType", loc="left", fontsize=11)
    format_thousands(ax2, "y")
    style_axes(ax2, "y")

    add_header_and_footer(
        fig,
        "Karakteristik StoreType dan Assortment Membedakan Level Penjualan Toko",
        "Tipe toko b memiliki rata-rata penjualan harian tertinggi; beberapa kombinasi StoreType-Assortment tidak tersedia",
        top_rect=0.86,
    )
    save_figure(fig, FIGURES_DIR / "eda_07_storetype_assortment.png")

    # 8. CompetitionDistance vs Sales (4.1.10)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0))
    comp_tmp = op_df[["Store", "Sales", "CompetitionDistance"]].copy()
    bins = [-1, 500, 1000, 3000, 10000, 100000]
    bin_labels = ["< 500 m", "500 m - 1 km", "1 - 3 km", "3 - 10 km", "> 10 km"]
    comp_tmp["Dist_Bin"] = pd.cut(comp_tmp["CompetitionDistance"], bins=bins, labels=bin_labels).astype(object).fillna("Missing")
    order_bins = bin_labels + ["Missing"]
    comp_means = comp_tmp.groupby("Dist_Bin")["Sales"].mean().reindex(order_bins).dropna()
    comp_colors = [PALETTE["slate"] if k == "Missing" else PALETTE["blue"] for k in comp_means.index]
    bars_c = ax1.bar(comp_means.index, comp_means.values, color=comp_colors, width=0.58)
    for bar, val in zip(bars_c, comp_means.values):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 120, f"{val:,.0f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    ax1.set_ylim(0, comp_means.max() * 1.16)
    ax1.tick_params(axis="x", rotation=18)
    ax1.set_ylabel("Rata-rata Sales")
    ax1.set_title("Rata-rata Sales Menurut Jarak Kompetitor", loc="left", fontsize=11)
    format_thousands(ax1, "y")
    style_axes(ax1, "y")

    store_comp = op_df.groupby("Store", as_index=False).agg(
        Mean_Sales=("Sales", "mean"),
        CompetitionDistance=("CompetitionDistance", "first"),
    ).dropna()
    ax2.scatter(np.log10(store_comp["CompetitionDistance"].clip(lower=10)), store_comp["Mean_Sales"],
                s=18, alpha=0.45, color=PALETTE["navy"], edgecolors="none")
    ax2.set_xlabel("log10(CompetitionDistance dalam meter)")
    ax2.set_ylabel("Rata-rata Sales per Toko")
    ax2.set_title("Sebaran Tingkat Toko: Jarak Kompetitor vs Rata-rata Sales", loc="left", fontsize=11)
    format_thousands(ax2, "y")
    style_axes(ax2, "both")

    add_header_and_footer(
        fig,
        "Hubungan Jarak Kompetitor dan Penjualan Bersifat Nonlinier antar Toko",
        "Kompetitor terdekat (<500 m) sering berada di area komersial padat sehingga rata-rata penjualan tetap tinggi",
        top_rect=0.86,
    )
    save_figure(fig, FIGURES_DIR / "eda_08_competition_distance.png")

    # 9. Customers vs Sales (4.1.11)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0))
    rng = np.random.default_rng(42)
    idx = rng.choice(len(op_df), size=min(25000, len(op_df)), replace=False)
    sample_cs = op_df.iloc[idx]
    corr_cs = float(op_df["Customers"].corr(op_df["Sales"]))

    ax1.scatter(sample_cs["Customers"], sample_cs["Sales"], s=7, alpha=0.18, color=PALETTE["blue"], edgecolors="none")
    slope, intercept = np.polyfit(op_df["Customers"], op_df["Sales"], 1)
    x_line = np.linspace(0, sample_cs["Customers"].max(), 100)
    ax1.plot(x_line, slope * x_line + intercept, color=PALETTE["red"], lw=2.0, ls="--", label=f"Tren Linear (r = {corr_cs:.3f})")
    ax1.set_xlabel("Jumlah Pelanggan (Customers)")
    ax1.set_ylabel("Penjualan Harian (Sales)")
    ax1.set_title("Korelasi Kuat Customers vs Sales (Sampel 25.000 Baris)", loc="left", fontsize=11)
    format_thousands(ax1, "both")
    ax1.legend(loc="upper left")
    style_axes(ax1, "both")

    op_basket = op_df.assign(Basket=op_df["Sales"] / op_df["Customers"])
    basket_type = op_basket.groupby("StoreType")["Basket"].mean().sort_index()
    bars_bk = ax2.bar([f"Tipe {t.upper()}" for t in basket_type.index], basket_type.values, color=PALETTE["teal"], width=0.52)
    for bar, val in zip(bars_bk, basket_type.values):
        ax2.text(bar.get_x() + bar.get_width() / 2, val + 0.25, f"{val:.2f}", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax2.set_ylim(0, basket_type.max() * 1.18)
    ax2.set_ylabel("Rata-rata Sales per Pelanggan")
    ax2.set_title("Rata-rata Nilai Belanja per Pelanggan per StoreType", loc="left", fontsize=11)
    style_axes(ax2, "y")

    add_header_and_footer(
        fig,
        f"Customers Berkorelasi Sangat Kuat dengan Sales (Pearson r = {corr_cs:.3f})",
        "Menjelaskan lonjakan akurasi skenario With Customers, meski tidak tersedia saat prediksi operasional",
        top_rect=0.86,
    )
    save_figure(fig, FIGURES_DIR / "eda_09_customers_vs_sales.png")

    # 10. Correlation Heatmap (4.1.12)
    corr_cols = ["Sales", "Customers", "Promo", "DayOfWeek", "SchoolHoliday", "CompetitionDistance", "Promo2", "Date_Year", "Date_Month", "Date_Day"]
    corr_mat = op_df[corr_cols].corr()
    fig, ax = plt.subplots(figsize=(10.5, 7.2))
    cmap_div = LinearSegmentedColormap.from_list("consulting_div", [PALETTE["red"], "#FFFFFF", PALETTE["navy"]])
    sns.heatmap(
        corr_mat, annot=True, fmt=".2f", cmap=cmap_div, center=0, vmin=-1, vmax=1,
        square=True, linewidths=0.8, linecolor="#FFFFFF", annot_kws={"size": 8.5}, ax=ax,
    )
    ax.set_xticklabels(ax.get_xticklabels(), rotation=32, ha="right")
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
    add_header_and_footer(
        fig,
        "Matriks Korelasi Fitur Numerik Menunjukkan Dominasi Customers dan Promo",
        "Korelasi linear fitur statis toko (CompetitionDistance, Promo2) dengan Sales relatif kecil secara global",
        top_rect=0.88,
    )
    save_figure(fig, FIGURES_DIR / "eda_10_correlation_heatmap.png")

    # 11. Store Heterogeneity (4.1.13)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0))
    store_means = op_df.groupby("Store")["Sales"].mean().sort_values()
    ax1.hist(store_means.values, bins=40, color=PALETTE["navy"], alpha=0.88, edgecolor="#FFFFFF", linewidth=0.5)
    ax1.axvline(store_means.median(), color=PALETTE["amber"], lw=2.0, ls="--", label=f"Median Toko: {store_means.median():,.0f}")
    ax1.set_xlabel("Rata-rata Sales per Toko")
    ax1.set_ylabel("Jumlah Toko")
    ax1.set_title("Distribusi Rata-rata Sales di 1.115 Toko", loc="left", fontsize=11)
    format_thousands(ax1, "x")
    ax1.legend(loc="upper right")
    style_axes(ax1, "y")

    store_stats = op_df.groupby("Store").agg(
        Mean_Sales=("Sales", "mean"),
        Months_Active=("Date", lambda s: s.dt.to_period("M").nunique()),
    ).sort_values("Mean_Sales")
    full_stores = store_stats[store_stats["Months_Active"] == store_stats["Months_Active"].max()]
    top_store = int(full_stores.index[-1])
    med_store = int(full_stores.index[len(full_stores) // 2])
    low_store = int(full_stores.index[0])
    for sid, label, col in [
        (top_store, f"Toko Tertinggi (#{top_store})", PALETTE["navy"]),
        (med_store, f"Toko Median (#{med_store})", PALETTE["teal"]),
        (low_store, f"Toko Terendah (#{low_store})", PALETTE["slate"]),
    ]:
        s_monthly = op_df[op_df["Store"] == sid].set_index("Date")["Sales"].resample("ME").mean()
        ax2.plot(s_monthly.index, s_monthly.values, lw=2.0, color=col, label=label)
    ax2.set_xlabel("Bulan")
    ax2.set_ylabel("Rata-rata Sales Bulanan")
    ax2.set_title("Contoh Lintasan Bulanan: Toko Tinggi, Median, dan Rendah", loc="left", fontsize=11)
    ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    format_thousands(ax2, "y")
    ax2.legend(loc="center right", bbox_to_anchor=(0.98, 0.56), fontsize=8.5)
    style_axes(ax2, "y")

    add_header_and_footer(
        fig,
        f"Heterogenitas Antar Toko Sangat Lebar ({store_means.iloc[0]:,.0f} hingga {store_means.iloc[-1]:,.0f})",
        "Menjadi dasar pentingnya identitas toko (Store) dan atribut toko dalam model prediksi",
        top_rect=0.86,
    )
    save_figure(fig, FIGURES_DIR / "eda_11_store_heterogeneity.png")


def main() -> None:
    apply_consulting_style()
    print("Loading raw and operational Rossmann datasets...", flush=True)
    raw_df = _read_raw_merged(DATA_DIR)
    op_df = load_rossmann_data(DATA_DIR, filter_open_positive=True)

    print("Exporting EDA summary tables (Table 7)...", flush=True)
    export_eda_tables(raw_df, op_df)

    print("Generating BAB III methodology diagrams (Fig 1 & Fig 2)...", flush=True)
    generate_methodology_diagrams(op_df)

    print("Generating 11 EDA consulting figures (Fig 3 to Fig 13)...", flush=True)
    generate_eda_figures(raw_df, op_df)

    print(f"Done! EDA tables in {TABLES_DIR} and figures in {FIGURES_DIR}.", flush=True)


if __name__ == "__main__":
    main()
