"""
figures.py
Static report figures (PNG, 200 dpi). Colours follow a fixed categorical order:
blue, orange, aqua. Text is always dark grey, never the series colour.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
import numpy as np

import crash_stats, crossing_sim, speed_risk

OUT = Path(__file__).resolve().parents[1] / "outputs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
})


def _grid(ax, axis="y"):
    ax.grid(axis=axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig_crossing_schematic():
    """Plan view of one 6-lane crosswalk: baseline vs kerb extensions + refuge."""
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9))
    for ax, title, ext, refuge in [(axes[0], "Baseline: 21.0 m in one go", 0, False),
                                   (axes[1], "Kerb extensions + refuge: two 9.0 m stages", 1.5, True)]:
        ax.add_patch(Rectangle((0, 0), 21, 10, color="#d9d9d9"))  # carriageway
        for i in range(1, 6):
            if refuge and i == 3:
                continue
            ax.plot([i * 3.5, i * 3.5], [0, 10], color="white", lw=1, ls=(0, (4, 4)))
        ax.add_patch(Rectangle((-2.5, 0), 2.5, 10, color="#f2efe6"))   # footpaths
        ax.add_patch(Rectangle((21, 0), 2.5, 10, color="#f2efe6"))
        if ext:
            ax.add_patch(Rectangle((0, 3), ext, 4, color="#f2efe6"))
            ax.add_patch(Rectangle((21 - ext, 3), ext, 4, color="#f2efe6"))
        if refuge:
            ax.add_patch(Rectangle((9.75, 2.5), 1.5, 5, color=AQUA, alpha=0.85))
            ax.text(10.5, 8.2, "refuge", ha="center", color=INK, fontsize=8)
        for y in np.arange(3.4, 6.8, 0.6):                    # zebra bars
            ax.add_patch(Rectangle((ext, y), 21 - 2 * ext, 0.3, color="white"))
        x0, x1 = ext, 21 - ext
        if refuge:
            for a, b in [(x0, 9.75), (11.25, x1)]:
                ax.add_patch(FancyArrowPatch((a, 1.6), (b, 1.6), arrowstyle="<->",
                                             color=INK, mutation_scale=8))
        else:
            ax.add_patch(FancyArrowPatch((x0, 1.6), (x1, 1.6), arrowstyle="<->",
                                         color=INK, mutation_scale=8))
        ax.set_xlim(-2.5, 23.5); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(title, fontsize=9, color=INK)
    fig.tight_layout()
    fig.savefig(OUT / "fig1_crossing_schematic.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def fig_severity():
    s = crash_stats.summary()
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8), sharex=True)
    for ax, df, col, title in [(axes[0], s["traffic_control"], "traffic_control", "By traffic control"),
                               (axes[1], s["junction_type"], "junction_type", "By junction type")]:
        d = df.sort_values("severity_killed_per_100")
        bars = ax.barh(d[col], d["severity_killed_per_100"], color=BLUE, height=0.6)
        for b, v in zip(bars, d["severity_killed_per_100"]):
            ax.text(v + 0.6, b.get_y() + b.get_height() / 2, f"{v:.1f}", va="center", color=INK, fontsize=8)
        ax.set_title(title, fontsize=9, color=INK, loc="left")
        _grid(ax, "x")
    axes[0].set_xlim(0, 45)
    fig.supxlabel("Persons killed per 100 junction crashes (2024)", fontsize=9, color=INK)
    fig.tight_layout()
    fig.savefig(OUT / "fig2_junction_severity.png", dpi=200)
    plt.close(fig)


def fig_width_sweep():
    d = crossing_sim.width_sweep()
    d95 = crossing_sim.width_sweep(v_design=0.95)
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.plot(d.lanes, d.stranded_older_pct, color=ORANGE, lw=2, marker="o", ms=5, label="Older adults, 1.2 m/s timing")
    ax.plot(d.lanes, d.stranded_all_pct, color=BLUE, lw=2, marker="o", ms=5, label="All pedestrians, 1.2 m/s timing")
    ax.plot(d95.lanes, d95.stranded_all_pct, color=AQUA, lw=2, marker="o", ms=5, label="All pedestrians, 0.95 m/s timing")
    for x, y in [(6, d.set_index("lanes").stranded_older_pct[6]), (6, d.set_index("lanes").stranded_all_pct[6])]:
        ax.annotate(f"{y:.1f}%", (x, y), textcoords="offset points", xytext=(6, -12), color=INK, fontsize=8)
    ax.set_xlabel("Lanes crossed (3.5 m each)")
    ax.set_ylabel("Still in a live lane at end of green (%)")
    ax.set_ylim(0, 55); _grid(ax)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "fig3_stranded_vs_width.png", dpi=200)
    plt.close(fig)


def fig_run_log(lines):
    fig = plt.figure(figsize=(7.2, 0.24 * len(lines) + 0.3))
    fig.patch.set_facecolor("#1e1e1e")
    for i, ln in enumerate(lines):
        fig.text(0.02, 1 - (i + 0.9) / (len(lines) + 0.6), ln, family="DejaVu Sans Mono",
                 fontsize=7.6, color="#9cdcfe" if ln.startswith("$") else "#e6e6e6")
    fig.savefig(OUT / "fig4_python_run.png", dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)


def fig_speed_risk():
    a, b = speed_risk.fit()
    v = np.linspace(10, 100, 200)
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ax.plot(v, 100 * speed_risk.risk(v, a, b), color=BLUE, lw=2, label="Fitted logistic curve")
    ax.scatter(speed_risk.POINTS_MPH * speed_risk.MPH, 100 * speed_risk.POINTS_P, s=36, color=ORANGE,
               edgecolor="white", linewidth=1.5, zorder=3, label="Tefft (2011) points")
    for s in (25, 40):
        r = 100 * speed_risk.risk(s, a, b)
        ax.plot([s, s], [0, r], color=INK2, lw=0.8, ls="--")
        ax.annotate(f"{s} km/h: {r:.1f}%", (s, r), textcoords="offset points", xytext=(-70, 8), color=INK, fontsize=8)
    ax.set_xlabel("Vehicle impact speed (km/h)"); ax.set_ylabel("Pedestrian fatality risk (%)")
    ax.set_ylim(0, 100); _grid(ax); ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "fig5_speed_risk.png", dpi=200)
    plt.close(fig)
