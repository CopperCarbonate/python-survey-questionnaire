"""
chart_generator.py
──────────────────
Creates and returns matplotlib Figure objects.
No tkinter calls here — figures are embedded by results_window.py.
"""

import matplotlib
matplotlib.use("Agg")          # non-interactive backend (safe for embedding)
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib import font_manager
from config import COLORS


# ── CJK font auto-detection ───────────────────────────────────────────────────

def _get_cjk_font() -> str:
    """
    Return the first available CJK-capable font installed on the system.
    Falls back to 'sans-serif' if none found.
    """
    # Priority-ordered lists of CJK fonts by platform
    _FONT_CANDIDATES = [
        # Windows
        "Microsoft YaHei",     # 微软雅黑 (ships with Windows Vista+)
        "SimHei",              # 黑体
        "SimSun",              # 宋体
        "KaiTi",               # 楷体
        "FangSong",            # 仿宋
        # Linux
        "Noto Sans CJK SC",
        "WenQuanYi Micro Hei",
        "WenQuanYi Zen Hei",
        "Noto Sans SC",
        # macOS
        "PingFang SC",
        "Heiti SC",
        "STHeiti",
        "Songti SC",
    ]
    available = {f.name for f in font_manager.fontManager.ttflist}
    for font_name in _FONT_CANDIDATES:
        if font_name in available:
            return font_name
    return "sans-serif"


# Global style tweaks
plt.rcParams.update({
    "font.family":            _get_cjk_font(),
    "font.size":              10,
    "axes.unicode_minus":     False,  # prevent minus sign from rendering as box
    "axes.spines.top":        False,
    "axes.spines.right":      False,
    "figure.facecolor":       COLORS["bg"],
    "axes.facecolor":         COLORS["bg"],
})

_PIE_PALETTE = [
    "#4A90D9", "#E07B54", "#5BAD72", "#E8C84A",
    "#9B59B6", "#1ABC9C", "#E74C3C", "#F39C12",
]


def make_pie_chart(title: str, counts: dict[str, int]) -> plt.Figure:
    """
    Pie chart for single-choice questions.
    Returns a Figure (180 dpi, 5×4 inches).
    """
    if not counts:
        return _empty_figure(title)

    labels = list(counts.keys())
    values = list(counts.values())
    total  = sum(values)

    # Keep the native canvas smaller than the results window so it remains
    # fully visible on common laptop displays and in report screenshots.
    fig, ax = plt.subplots(figsize=(3.6, 3.0), dpi=100)
    wedges, texts, autotexts = ax.pie(
        values,
        labels=None,            # legend handles labels
        colors=_PIE_PALETTE[:len(labels)],
        autopct=lambda p: f"{p:.1f}%\n({int(round(p*total/100))})",
        startangle=140,
        pctdistance=0.75,
        wedgeprops={"linewidth": 0.8, "edgecolor": "white"},
    )
    for at in autotexts:
        at.set_fontsize(9)

    ax.legend(
        wedges, labels,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.16),
        ncol=min(4, len(labels)),
        fontsize=9,
        frameon=False,
    )
    ax.set_title(title, fontsize=11, fontweight="bold",
                 color=COLORS["text"], pad=10)
    fig.tight_layout()
    return fig


def make_bar_chart(title: str, counts: dict[str, int]) -> plt.Figure:
    """
    Horizontal bar chart for multiple-choice questions.
    Returns a Figure (180 dpi).
    """
    if not counts:
        return _empty_figure(title)

    # Sort by count descending
    sorted_items = sorted(counts.items(), key=lambda x: x[1], reverse=True)
    labels = [item[0] for item in sorted_items]
    values = [item[1] for item in sorted_items]

    fig_h = max(2.8, len(labels) * 0.36)
    fig, ax = plt.subplots(figsize=(3.8, fig_h), dpi=100)

    bars = ax.barh(labels, values,
                   color=_PIE_PALETTE[:len(labels)],
                   edgecolor="white", height=0.6)

    # Value labels on bars
    for bar, val in zip(bars, values):
        ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height() / 2,
                str(val), va="center", ha="left", fontsize=9,
                color=COLORS["text"])

    ax.xaxis.set_major_locator(ticker.MaxNLocator(integer=True))
    ax.set_xlabel("Number of Responses", fontsize=9)
    ax.set_title(title, fontsize=11, fontweight="bold",
                 color=COLORS["text"], pad=10)
    ax.invert_yaxis()            # highest bar on top
    ax.tick_params(labelsize=9)
    fig.tight_layout()
    return fig


def _empty_figure(title: str) -> plt.Figure:
    """Placeholder shown when no data exists yet."""
    fig, ax = plt.subplots(figsize=(5, 3), dpi=180)
    ax.text(0.5, 0.5, "No data yet\n暂无数据",
            ha="center", va="center", fontsize=11,
            color=COLORS["border"], transform=ax.transAxes)
    ax.set_title(title, fontsize=9, fontweight="bold", color=COLORS["text"])
    ax.axis("off")
    fig.tight_layout()
    return fig
