"""Unified consulting-style visualization theme for Rossmann Sales Forecasting."""

from pathlib import Path
from typing import Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker


PALETTE = {
    "navy": "#12427C",
    "blue": "#256CAE",
    "sky": "#60A5FA",
    "soft_blue": "#DBEAFE",
    "teal": "#0F766E",
    "soft_teal": "#CCFBF1",
    "amber": "#F59E0B",
    "soft_amber": "#FEF3C7",
    "red": "#DC2626",
    "soft_red": "#FEE2E2",
    "slate": "#64748B",
    "light_slate": "#CBD5E1",
    "grid": "#E2E8F0",
    "ink": "#0F172A",
    "muted": "#475569",
    "bg": "#FFFFFF",
    "card_bg": "#F8FAFC",
}

SERIES_COLORS = [
    PALETTE["navy"],
    PALETTE["blue"],
    PALETTE["teal"],
    PALETTE["amber"],
    PALETTE["slate"],
    PALETTE["sky"],
    PALETTE["red"],
]

CONFIG_COLORS = {
    "C1": PALETTE["slate"],
    "C2": PALETTE["blue"],
    "C3": PALETTE["navy"],
    "C4": PALETTE["amber"],
    "C5": PALETTE["red"],
}

SAVE_DPI = 300


def apply_consulting_style() -> None:
    """Configure Matplotlib rcParams for crisp consulting-style charts."""
    plt.rcParams.update({
        "figure.facecolor": PALETTE["bg"],
        "axes.facecolor": PALETTE["bg"],
        "savefig.facecolor": PALETTE["bg"],
        "savefig.dpi": SAVE_DPI,
        "figure.dpi": 150,
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"],
        "text.color": PALETTE["ink"],
        "axes.labelcolor": PALETTE["ink"],
        "axes.titlecolor": PALETTE["ink"],
        "xtick.color": PALETTE["muted"],
        "ytick.color": PALETTE["muted"],
        "axes.edgecolor": PALETTE["light_slate"],
        "axes.linewidth": 0.9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": PALETTE["grid"],
        "grid.linestyle": "-",
        "grid.linewidth": 0.7,
        "axes.axisbelow": True,
        "axes.titlesize": 12.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5,
        "axes.labelweight": "medium",
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        "legend.frameon": False,
        "legend.fontsize": 9.5,
    })


def style_axes(ax: plt.Axes, grid_axis: str = "y") -> plt.Axes:
    """Apply clean spine and grid styling to an Axes object."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(PALETTE["light_slate"])
    ax.spines["bottom"].set_color(PALETTE["light_slate"])
    ax.set_axisbelow(True)
    if grid_axis in ("x", "y", "both"):
        ax.grid(True, axis=grid_axis, color=PALETTE["grid"], linewidth=0.7)
    else:
        ax.grid(False)
    return ax


def format_thousands(ax: plt.Axes, axis: str = "y", prefix: str = "") -> None:
    """Format axis ticks with compact thousand separators."""
    fmt = mticker.FuncFormatter(lambda x, _: f"{prefix}{x:,.0f}")
    if axis in ("y", "both"):
        ax.yaxis.set_major_formatter(fmt)
    if axis in ("x", "both"):
        ax.xaxis.set_major_formatter(fmt)


def add_header_and_footer(
    fig: plt.Figure,
    title: str,
    subtitle: Optional[str] = None,
    source: str = "Sumber: Dataset Rossmann Store Sales (Kaggle) | Olahan proyek (n = 844.338 hari operasional)",
    top_rect: float = 0.88,
) -> None:
    """Add left-aligned consulting action title, subtitle, and muted source footer."""
    fig.text(
        0.04,
        0.965,
        title,
        fontsize=13.5,
        fontweight="bold",
        color=PALETTE["ink"],
        ha="left",
        va="top",
    )
    if subtitle:
        fig.text(
            0.04,
            0.922,
            subtitle,
            fontsize=10,
            color=PALETTE["muted"],
            ha="left",
            va="top",
        )
    if source:
        fig.text(
            0.04,
            0.015,
            source,
            fontsize=8.2,
            color=PALETTE["slate"],
            ha="left",
            va="bottom",
        )
    fig.tight_layout(rect=[0.02, 0.04, 0.98, top_rect])


def save_figure(fig: plt.Figure, save_path: Path, dpi: int = SAVE_DPI) -> None:
    """Ensure parent directory exists, save crisp PNG, and close figure."""
    save_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(save_path, dpi=dpi, bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)
