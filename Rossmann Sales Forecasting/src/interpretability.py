"""Interpretability & visualization: Actual vs Predicted, Model Comparisons, Feature Importance, and SHAP."""

from pathlib import Path
from typing import Dict, List, Optional

import matplotlib
matplotlib.use("Agg")
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline

from .config import FIGURES_DIR, RANDOM_STATE, SHAP_SAMPLE_SIZE
from .plot_style import (
    CONFIG_COLORS,
    PALETTE,
    add_header_and_footer,
    apply_consulting_style,
    format_thousands,
    save_figure,
    style_axes,
)

try:
    import shap

    HAS_SHAP = True
except ImportError:
    HAS_SHAP = False


def get_pipeline_feature_names(pipe: Pipeline) -> List[str]:
    """Extract output feature names after ColumnTransformer and optional VarianceThreshold."""
    preproc = pipe.named_steps["preprocessor"]
    col_trans = preproc.named_steps["preprocess"]
    names = list(col_trans.get_feature_names_out())

    if "var_thresh" in preproc.named_steps:
        mask = preproc.named_steps["var_thresh"].get_support()
        names = [n for n, keep in zip(names, mask) if keep]

    return names


def map_rossmann_feature_category(feature_name: str) -> str:
    """Map individual (possibly one-hot encoded) Rossmann feature to paper's 5 categories."""
    name_low = feature_name.lower()
    if "customer" in name_low:
        return "Customer"
    if "promo" in name_low:
        return "Promotional"
    if "competition" in name_low:
        return "Competition"
    if any(k in name_low for k in ("date_", "dayofweek", "holiday")):
        return "Calendar/Temporal"
    return "Store"


def plot_actual_vs_predicted(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    title: str,
    save_path: Path,
    max_points: int = 20000,
    subtitle: str = "Holdout kronologis 80/20 (C3); garis putus-putus merah menunjukkan prediksi ideal (y = x)",
) -> None:
    """Plot Actual vs Predicted scatter plot with perfect prediction diagonal (Figure 3)."""
    apply_consulting_style()
    rng = np.random.default_rng(RANDOM_STATE)
    if len(y_true) > max_points:
        idx = rng.choice(len(y_true), size=max_points, replace=False)
        yt, yp = y_true[idx], y_pred[idx]
    else:
        yt, yp = y_true, y_pred

    max_val = float(max(np.max(yt), np.max(yp))) * 1.02

    fig, ax = plt.subplots(figsize=(7.6, 5.8))
    ax.scatter(yt, yp, alpha=0.20, s=9, color=PALETTE["blue"], edgecolors="none")
    ax.plot([0, max_val], [0, max_val], color=PALETTE["red"], linestyle="--", linewidth=1.6, label="Prediksi Sempurna (y = x)")
    ax.set_xlim(0, max_val)
    ax.set_ylim(0, max_val)
    ax.set_xlabel("Actual Sales")
    ax.set_ylabel("Predicted Sales")
    format_thousands(ax, "both")
    ax.legend(loc="upper left")
    style_axes(ax, "both")
    add_header_and_footer(fig, title, subtitle=subtitle, top_rect=0.87)
    save_figure(fig, save_path)


def plot_model_comparison_bars(
    df_wo: pd.DataFrame,
    df_w: pd.DataFrame,
    df_base: Optional[pd.DataFrame],
    figures_dir: Path = FIGURES_DIR,
) -> None:
    """Generate consulting-style comparison bar charts (Figure 16 in outline)."""
    apply_consulting_style()
    figures_dir.mkdir(parents=True, exist_ok=True)

    # 1. C3 Comparison: Without vs With Customers + Classical Baselines
    if not df_wo.empty and not df_w.empty and "C3" in df_wo["Config"].values and "C3" in df_w["Config"].values:
        wo_c3 = df_wo[df_wo["Config"] == "C3"][["Model", "R2", "RMSE%"]].rename(
            columns={"R2": "Without Customers", "RMSE%": "RMSE%_wo"}
        )
        w_c3 = df_w[df_w["Config"] == "C3"][["Model", "R2", "RMSE%"]].rename(
            columns={"R2": "With Customers", "RMSE%": "RMSE%_w"}
        )
        merged = wo_c3.merge(w_c3, on="Model", how="left").sort_values("Without Customers", ascending=True)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.6), gridspec_kw={"width_ratios": [1.3, 1]})
        y = np.arange(len(merged))
        h = 0.36
        b1 = ax1.barh(y - h / 2, merged["Without Customers"], height=h, color=PALETTE["navy"], label="Without Customers (Realistis)")
        w_vals = merged["With Customers"].fillna(0.0)
        b2 = ax1.barh(y + h / 2, w_vals, height=h, color=PALETTE["amber"], label="With Customers (Batas Atas)")
        ax1.axvline(0, color=PALETTE["slate"], lw=1.0)
        for bar in b1:
            val = bar.get_width()
            offset = 0.015 if val >= 0 else -0.015
            ha = "left" if val >= 0 else "right"
            ax1.text(val + offset, bar.get_y() + bar.get_height() / 2, f"{val:.3f}", va="center", ha=ha, fontsize=8, fontweight="bold", color=PALETTE["navy"])
        for bar, raw_val in zip(b2, merged["With Customers"]):
            if pd.notna(raw_val):
                ax1.text(raw_val + 0.015, bar.get_y() + bar.get_height() / 2, f"{raw_val:.3f}", va="center", ha="left", fontsize=8, fontweight="bold", color=PALETTE["ink"])
            else:
                bar.set_alpha(0.0)

        min_r2 = min(-0.1, float(merged["Without Customers"].min()) - 0.18)
        ax1.set_xlim(min_r2, 1.15)
        ax1.set_yticks(y)
        ax1.set_yticklabels(merged["Model"], fontweight="bold")
        ax1.set_xlabel("Holdout R²")
        ax1.set_title("Perbandingan 7 Model Tree-Based (C3)", loc="left", fontsize=11)
        ax1.legend(loc="upper left")
        style_axes(ax1, "x")

        # Right panel: Best Tree vs Classical Baselines (RMSE%)
        if df_base is not None and not df_base.empty:
            best_row = df_wo[df_wo["Config"] == "C3"].sort_values("R2", ascending=False).iloc[0]
            base_only = df_base[df_base["Model"] != best_row["Model"]]
            comp_df = pd.concat(
                [
                    base_only[["Model", "RMSE%", "R2"]],
                    pd.DataFrame([{"Model": f"{best_row['Model']} (C3)", "RMSE%": best_row["RMSE%"], "R2": best_row["R2"]}]),
                ],
                ignore_index=True,
            ).sort_values("RMSE%", ascending=False)
            bar_colors = [PALETTE["navy"] if "(C3)" in m else PALETTE["slate"] for m in comp_df["Model"]]
            b_base = ax2.barh(comp_df["Model"], comp_df["RMSE%"], color=bar_colors, height=0.52)
            for bar, (_, r) in zip(b_base, comp_df.iterrows()):
                ax2.text(
                    bar.get_width() + 0.5,
                    bar.get_y() + bar.get_height() / 2,
                    f"{r['RMSE%']:.1f}% (R²={r['R2']:.3f})",
                    va="center",
                    fontsize=8.3,
                    fontweight="bold",
                )
            ax2.set_xlim(0, float(comp_df["RMSE%"].max()) * 1.32)
            ax2.set_xlabel("RMSE% (Lebih Rendah Lebih Baik)")
            ax2.set_title("Model Terbaik vs Baseline Klasik", loc="left", fontsize=11)
            style_axes(ax2, "x")
        else:
            ax2.axis("off")

        best_wo = merged.sort_values("Without Customers", ascending=False).iloc[0]
        add_header_and_footer(
            fig,
            f"{best_wo['Model']} Memimpin Skenario Realistis (R² = {best_wo['Without Customers']:.4f}) dan Mengungguli Baseline",
            "Penambahan fitur Customers mendongkrak R² seluruh model ke batas atas (>0,95 pada top-3 model)",
            source="Sumber: Hasil benchmark lokal pada data penuh (holdout kronologis 80/20, C3)",
            top_rect=0.86,
        )
        save_figure(fig, figures_dir / "fig4_model_comparison_r2.png")

    # 2. Preprocessing & Feature Ablation (C1 to C5) for Top Models
    if not df_wo.empty:
        top_models = ["RandomForest", "ExtraTrees", "XGBoost", "HistGradientBoosting"]
        sub = df_wo[df_wo["Model"].isin(top_models)].copy()
        if not sub.empty:
            piv = sub.pivot(index="Model", columns="Config", values="R2")
            present_cfgs = [c for c in ["C1", "C2", "C3", "C4", "C5"] if c in piv.columns]
            piv = piv[present_cfgs].reindex([m for m in top_models if m in piv.index])

            fig, ax = plt.subplots(figsize=(11.5, 5.2))
            x = np.arange(len(piv.index))
            n_cfg = len(present_cfgs)
            w = 0.78 / max(n_cfg, 1)
            for idx, cfg in enumerate(present_cfgs):
                offset = (idx - (n_cfg - 1) / 2.0) * w
                bars = ax.bar(
                    x + offset,
                    piv[cfg].values,
                    width=w * 0.92,
                    color=CONFIG_COLORS.get(cfg, PALETTE["blue"]),
                    label=cfg,
                )
                for bar in bars:
                    val = bar.get_height()
                    if np.isfinite(val):
                        ax.text(
                            bar.get_x() + bar.get_width() / 2,
                            val + 0.01,
                            f"{val:.2f}",
                            ha="center",
                            va="bottom",
                            fontsize=7.5,
                            fontweight="bold",
                        )

            ax.set_xticks(x)
            ax.set_xticklabels(piv.index, fontweight="bold")
            ax.set_ylim(0, min(1.08, float(piv.max().max()) * 1.14))
            ax.set_ylabel("Holdout R² (Without Customers)")
            ax.legend(title="Konfigurasi", ncol=len(present_cfgs), loc="upper right")
            style_axes(ax, "y")
            add_header_and_footer(
                fig,
                "Dampak Konfigurasi C1-C5: Penghapusan Fitur Promosi & Hari Libur (C4/C5) Menjatuhkan R²",
                "Transisi C1 ke C3 memberi perbaikan bertahap, sedangkan ablasi promosi/hari libur menurunkan akurasi tajam",
                source="Sumber: Hasil benchmark lokal skenario Without Customers (holdout kronologis 80/20)",
                top_rect=0.86,
            )
            save_figure(fig, figures_dir / "fig4b_c1_to_c5_ablation.png")


def plot_feature_importances(
    pipe: Pipeline,
    title: str,
    save_path: Path,
    top_n: int = 10,
) -> pd.DataFrame:
    """Plot top-N conventional tree-based feature importances (Figures 5 & 6)."""
    apply_consulting_style()
    save_path.parent.mkdir(parents=True, exist_ok=True)
    model = pipe.named_steps["model"]
    if not hasattr(model, "feature_importances_"):
        return pd.DataFrame()

    feature_names = get_pipeline_feature_names(pipe)
    importances = model.feature_importances_

    imp_df = (
        pd.DataFrame({"Feature": feature_names, "Importance": importances})
        .sort_values("Importance", ascending=False)
        .reset_index(drop=True)
    )
    top_df = imp_df.head(top_n).iloc[::-1]
    colors = [PALETTE["navy"] if i == len(top_df) - 1 else PALETTE["blue"] for i in range(len(top_df))]

    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    bars = ax.barh(top_df["Feature"], top_df["Importance"], color=colors, height=0.62)
    for bar, val in zip(bars, top_df["Importance"]):
        ax.text(val + float(top_df["Importance"].max()) * 0.015, bar.get_y() + bar.get_height() / 2, f"{val:.3f}", va="center", fontsize=8.5, fontweight="bold")
    ax.set_xlim(0, float(top_df["Importance"].max()) * 1.15)
    ax.set_xlabel("Mean Decrease in Impurity (Feature Importance)")
    style_axes(ax, "x")
    add_header_and_footer(
        fig,
        title,
        f"Top {top_n} fitur paling berpengaruh berdasarkan pemisahan pohon keputusan (C3)",
        source="Sumber: Impurity-based feature importance dari pipeline model terbaik lokal",
        top_rect=0.87,
    )
    save_figure(fig, save_path)

    return imp_df


def run_shap_analysis(
    pipe: Pipeline,
    X_val: pd.DataFrame,
    scenario_tag: str,
    figures_dir: Path = FIGURES_DIR,
    sample_size: int = SHAP_SAMPLE_SIZE,
) -> Optional[Dict[str, pd.DataFrame]]:
    """Compute TreeExplainer SHAP values on 500 validation samples (Section 3.9 & 4.6)."""
    if not HAS_SHAP:
        print(
            f"[WARN] shap not installed; skipping SHAP analysis for {scenario_tag}. "
            "Install with: pip install shap"
        )
        return None

    apply_consulting_style()
    figures_dir.mkdir(parents=True, exist_ok=True)
    preproc = pipe.named_steps["preprocessor"]
    model = pipe.named_steps["model"]
    feature_names = get_pipeline_feature_names(pipe)

    n = min(sample_size, len(X_val))
    X_sample_raw = X_val.sample(n=n, random_state=RANDOM_STATE)
    X_sample_trans = preproc.transform(X_sample_raw)
    X_sample_df = pd.DataFrame(X_sample_trans, columns=feature_names)

    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_sample_df, check_additivity=False)

    mean_abs_shap = np.mean(np.abs(shap_values), axis=0)
    total_shap = float(np.sum(mean_abs_shap)) or 1.0

    feature_shap_df = (
        pd.DataFrame(
            {
                "Feature": feature_names,
                "Mean_Abs_SHAP": mean_abs_shap,
                "Share_Pct": (mean_abs_shap / total_shap) * 100.0,
                "Category": [map_rossmann_feature_category(f) for f in feature_names],
            }
        )
        .sort_values("Mean_Abs_SHAP", ascending=False)
        .reset_index(drop=True)
    )

    category_shap_df = (
        feature_shap_df.groupby("Category", as_index=False)[["Mean_Abs_SHAP", "Share_Pct"]]
        .sum()
        .sort_values("Share_Pct", ascending=False)
        .reset_index(drop=True)
    )

    label_pretty = "Without Customers" if "without" in scenario_tag else "With Customers"
    cmap_shap = LinearSegmentedColormap.from_list("consulting_shap", [PALETTE["navy"], PALETTE["slate"], PALETTE["amber"]])

    # SHAP Summary Plot (Figure 19)
    plt.figure(figsize=(9.2, 5.6))
    shap.summary_plot(shap_values, X_sample_df, max_display=10, show=False, cmap=cmap_shap)
    fig = plt.gcf()
    ax = plt.gca()
    style_axes(ax, "x")
    fig.text(0.04, 0.97, f"SHAP Summary Plot: Kontribusi Fitur ({label_pretty})", fontsize=13, fontweight="bold", color=PALETTE["ink"], va="top")
    fig.text(0.04, 0.92, f"TreeExplainer pada {n} sampel validasi kronologis (C3); nilai positif mendorong prediksi Sales lebih tinggi", fontsize=9.5, color=PALETTE["muted"], va="top")
    fig.subplots_adjust(top=0.84, bottom=0.14)
    save_figure(fig, figures_dir / f"shap_summary_{scenario_tag}.png")

    # SHAP Dependence Plot for top feature
    top_feature = feature_shap_df.iloc[0]["Feature"]
    plt.figure(figsize=(8.2, 5.2))
    shap.dependence_plot(top_feature, shap_values, X_sample_df, show=False, color=PALETTE["navy"], cmap=cmap_shap)
    fig = plt.gcf()
    ax = plt.gca()
    style_axes(ax, "both")
    fig.text(0.04, 0.97, f"SHAP Dependence: {top_feature} ({label_pretty})", fontsize=13, fontweight="bold", color=PALETTE["ink"], va="top")
    fig.text(0.04, 0.92, f"Hubungan nilai {top_feature} terhadap dampak SHAP pada prediksi Sales", fontsize=9.5, color=PALETTE["muted"], va="top")
    fig.subplots_adjust(top=0.84, bottom=0.14)
    save_figure(fig, figures_dir / f"shap_dependence_{scenario_tag}.png")

    # Consulting Category Aggregation Horizontal Bar Chart
    cat_sorted = category_shap_df.sort_values("Share_Pct", ascending=True)
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    cat_colors = [PALETTE["navy"] if i == len(cat_sorted) - 1 else PALETTE["blue"] for i in range(len(cat_sorted))]
    bars = ax.barh(cat_sorted["Category"], cat_sorted["Share_Pct"], color=cat_colors, height=0.52)
    for bar, val in zip(bars, cat_sorted["Share_Pct"]):
        ax.text(val + 0.8, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%", va="center", fontsize=9, fontweight="bold")
    ax.set_xlim(0, float(cat_sorted["Share_Pct"].max()) * 1.18)
    ax.set_xlabel("Proporsi Mean |SHAP| (%)")
    style_axes(ax, "x")
    add_header_and_footer(
        fig,
        f"Agregasi Atribusi SHAP per Kategori Fitur ({label_pretty})",
        f"Kategori {category_shap_df.iloc[0]['Category']} mendominasi sebesar {category_shap_df.iloc[0]['Share_Pct']:.1f}% dari total kontribusi",
        source="Sumber: Agregasi TreeExplainer SHAP pada 500 sampel validasi",
        top_rect=0.85,
    )
    save_figure(fig, figures_dir / f"shap_category_{scenario_tag}.png")

    return {
        "feature_shap": feature_shap_df,
        "category_shap": category_shap_df,
    }
