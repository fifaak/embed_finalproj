#!/usr/bin/env python3
"""
Generates publication-grade 300-DPI Matplotlib visualizations directly from
real measured data in docs/metrics/benchmark_results.json and ml/benchmark_report.json.

Outputs (saved to docs/assets/charts/):
  1. mpl_latency_distribution.png     — Min / p50 / Mean / p95 / Max latency ranges
  2. mpl_reliability_and_resources.png — E4/AI success bars + ESP32-S3 memory donuts
  3. mpl_cost_comparison.png          — Cost & capability bar chart vs 4 commercial devices
  4. mpl_ai_performance.png           — ESC-50 Fold 5 Confusion Matrix + Per-Class P/R/F1 bars
"""
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BENCH_JSON = os.path.join(ROOT, "docs", "metrics", "benchmark_results.json")
ML_JSON = os.path.join(ROOT, "ml", "benchmark_report.json")
OUT_DIR = os.path.join(ROOT, "docs", "assets", "charts")
os.makedirs(OUT_DIR, exist_ok=True)

# Bundled fonts (docs/assets/fonts) so charts match the slide typography on any OS
FONT_DIR = os.path.join(ROOT, "docs", "assets", "fonts")
for _f in sorted(os.listdir(FONT_DIR)) if os.path.isdir(FONT_DIR) else []:
    if _f.endswith(".ttf"):
        fm.fontManager.addfont(os.path.join(FONT_DIR, _f))
FONT = ["IBM Plex Sans Thai", "SG Symbols", "DejaVu Sans"]

INK, MUTED, ACCENT, HAIR = "#18181b", "#71717a", "#2563eb", "#e4e4e7"
plt.rcParams.update({
    "font.family": FONT,
    "font.size": 9,
    "axes.edgecolor": "#d4d4d8",
    "axes.linewidth": 0.8,
    "axes.facecolor": "#ffffff",
    "figure.facecolor": "#ffffff",
    "xtick.color": MUTED,
    "ytick.color": INK,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 9,
    "axes.labelcolor": MUTED,
    "axes.labelsize": 8.5,
    "text.color": INK,
    "axes.unicode_minus": False,
    "legend.fontsize": 8.5,
})

bench = json.load(open(BENCH_JSON, encoding="utf-8"))
ml = json.load(open(ML_JSON, encoding="utf-8"))


def save_fig(fig, name):
    out = os.path.join(OUT_DIR, name)
    fig.savefig(out, dpi=300, facecolor="#ffffff")
    plt.close(fig)
    print(f"Saved {out} ({os.path.getsize(out)} bytes)")


def _clean(ax, grid_axis="x"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(HAIR)
    ax.spines["bottom"].set_color(HAIR)
    ax.tick_params(length=0, pad=5)
    ax.grid(axis=grid_axis, linestyle="-", linewidth=0.6, color="#f4f4f5", zorder=0)


def plot_latency():
    """Slide 11 left slot (6.4 x 2.75 in). Only measured values are drawn:
    node-01 ACK reports p50/p95 only, so it gets no min/max whisker."""
    n01 = bench["nodes_post_benchmark"][0]
    replay = bench["e4_reliability"]["backlog_replay_stats_ms"]
    rtt = bench["multi_node_scalability"]["e2e_rtt_stats_ms"]
    http = bench["http_api"]
    sg90 = bench["actuator_sg90"]["cycles_stats_ms"]

    rows = [
        ("GW commit-to-ACK", f"node-01, n={n01['packets_received']}",
         None, n01["ack_latency_p50_ms"], None, n01["ack_latency_p95_ms"], None,
         f"p50 {n01['ack_latency_p50_ms']:.2f} · p95 {n01['ack_latency_p95_ms']:.2f} ms", ACCENT),
        ("E4 backlog replay", f"20 packets, n={replay['n']}",
         replay["min"], replay["p50"], replay["mean"], replay["p95"], replay["max"],
         f"p50 {replay['p50']:.1f} · p95 {replay['p95']:.1f} ms", ACCENT),
        ("3-node RTT @ 20 Hz", f"node-01 + 2 sim, n={rtt['n']}",
         rtt["min"], rtt["p50"], rtt["mean"], rtt["p95"], rtt["max"],
         f"p50 {rtt['p50']:.1f} · p95 {rtt['p95']:.1f} ms", ACCENT),
        ("HTTP /api/dashboard", f"13.0 KB JSON, n={http['n']}",
         http["min"], http["p50"], http["mean"], http["p95"], http["max"],
         f"p50 {http['p50']:.1f} · mean {http['mean']:.0f} ms", "#71717a"),
        ("SG90 flag cycle", f"incl. 600 ms release, n={sg90['n']}",
         sg90["min"], sg90["p50"], sg90["mean"], sg90["p95"], sg90["max"],
         f"mean {sg90['mean']:.0f} ± {sg90['std']:.0f} ms", INK),
    ]

    fig, ax = plt.subplots(figsize=(6.4, 2.75))
    fig.subplots_adjust(left=0.25, right=0.985, top=0.89, bottom=0.19)
    ys = np.arange(len(rows))[::-1]
    ax.axvline(50, color=ACCENT, linestyle=":", linewidth=1.0, alpha=0.6, zorder=1)
    ax.text(58, len(rows) - 0.42, "target < 50 ms", fontsize=8, color=ACCENT, va="bottom")

    for y, (name, sub, mn, p50, mean, p95, mx, note, col) in zip(ys, rows):
        if mn is not None:
            ax.plot([mn, mx], [y, y], color="#a1a1aa", linewidth=1.3, zorder=2)
            for v in (mn, mx):
                ax.plot([v, v], [y - 0.12, y + 0.12], color="#a1a1aa", linewidth=1.3, zorder=2)
        ax.barh(y, max(p95 - p50, 12), left=p50, height=0.36, color=col, edgecolor="none", zorder=3)
        if mean is not None:
            ax.scatter([mean], [y], color="#ffffff", edgecolor=INK, marker="D", s=22, linewidth=1.1, zorder=5)
        right = max(v for v in (mx, p95, p50 + 12) if v is not None)
        if right > 1000 and (mn or p50) > 500:
            ax.text((mn or p50) - 20, y, note, va="center", ha="right", fontsize=8.5, fontweight="bold", color=col)
        elif right > 1000:
            ax.text(p50, y + 0.24, note, va="bottom", ha="left", fontsize=8.5, fontweight="bold", color=col)
        else:
            ax.text(right + 22, y, note, va="center", ha="left", fontsize=8.5, fontweight="bold", color=col)

    ax.set_yticks(ys)
    ax.set_yticklabels([""] * len(rows))
    for y, r in zip(ys, rows):
        ax.text(-0.02, y + 0.13, r[0], transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=9, fontweight="bold", color=INK)
        ax.text(-0.02, y - 0.2, r[1], transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=8, color=MUTED)
    ax.set_xlim(0, 1400)
    ax.set_xticks([0, 200, 400, 600, 800, 1000, 1200])
    ax.set_ylim(-0.6, len(rows) - 0.2)
    ax.set_xlabel("latency (ms)")
    _clean(ax, "x")

    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    handles = [
        Patch(facecolor=ACCENT, label="p50 to p95"),
        Line2D([0], [0], color="#a1a1aa", lw=1.3, label="min to max"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor="#ffffff", markeredgecolor=INK, markersize=5, label="mean"),
    ]
    ax.legend(handles=handles, loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=3, frameon=False,
              fontsize=8, handlelength=1.4, columnspacing=1.2, borderaxespad=0.2)
    save_fig(fig, "mpl_latency_distribution.png")


def plot_reliability_and_resources():
    """Slide 11 right slot (5.1 x 2.75 in)."""
    fig = plt.figure(figsize=(5.1, 2.75))
    gs = fig.add_gridspec(1, 1, left=0.36, right=0.88, top=0.97, bottom=0.55)
    ax_bar = fig.add_subplot(gs[0, 0])
    labels = ["3-node delivery (60/60)", "E4 dedup (10/10)", "E4 backlog replay (20/20)", "AI Fold 5 macro-F1"][::-1]
    vals = [100.0, 100.0, 100.0, ml["test_macro_f1"] * 100.0][::-1]
    colors = [ACCENT, ACCENT, ACCENT, INK][::-1]
    y = np.arange(len(labels))
    ax_bar.barh(y, [100] * 4, height=0.5, color="#f4f4f5", zorder=1)
    ax_bar.barh(y, vals, height=0.5, color=colors, zorder=2)
    for yi, v, c in zip(y, vals, colors):
        ax_bar.text(103, yi, f"{v:.1f}%" if v < 100 else "100%", va="center", ha="left",
                    fontsize=8.5, fontweight="bold", color=c)
    ax_bar.set_yticks(y)
    ax_bar.set_yticklabels(labels, fontsize=8.5)
    ax_bar.set_xlim(0, 100)
    ax_bar.set_xticks([])
    for side in ("top", "right", "bottom", "left"):
        ax_bar.spines[side].set_visible(False)
    ax_bar.tick_params(length=0, pad=6)

    donuts = [
        ("Internal RAM", 14.3, ACCENT, "14.3%", "used"),
        ("App Flash", 33.5, INK, "33.5%", "1.12 MB"),
        ("PSRAM heap", 95.0, ACCENT, "8.2 MB", "free"),
    ]
    sub = fig.add_gridspec(1, 3, left=0.06, right=0.94, top=0.45, bottom=0.1, wspace=0.25)
    for idx, (title, pct, col, big, small) in enumerate(donuts):
        ax_d = fig.add_subplot(sub[0, idx])
        ax_d.pie([pct, 100 - pct], colors=[col, "#f4f4f5"], startangle=90, counterclock=False,
                 wedgeprops=dict(width=0.22, edgecolor="#ffffff", linewidth=1.0))
        ax_d.text(0, 0.12, big, ha="center", va="center", fontsize=9, fontweight="bold", color=col)
        ax_d.text(0, -0.22, small, ha="center", va="center", fontsize=7.5, color=MUTED)
        ax_d.text(0, -1.32, title, ha="center", va="center", fontsize=8.5, color=INK)
        ax_d.set_aspect("equal")
    save_fig(fig, "mpl_reliability_and_resources.png")


def plot_cost_comparison():
    """Slide 11 bottom slot (12.1 x 1.6 in). Prices are the team's estimates."""
    fig, ax = plt.subplots(figsize=(12.1, 1.6))
    fig.subplots_adjust(left=0.17, right=0.99, top=0.97, bottom=0.17)
    items = [
        ("SleepGuardian G31", 2400, ACCENT, "~฿2,400 · eCO2/TVOC + on-MCU audio AI + offline SG90 flag + privacy"),
        ("Qingping Air Monitor Lite", 2600, "#d4d4d8", "~฿2,600 · CO2/PM2.5/T/RH only, no audio AI or actuator"),
        ("Eve Room (HomeKit)", 3800, "#d4d4d8", "~฿3,800 · VOC/T/RH only, no audio AI or actuator"),
        ("Amazon Halo Rise", 5000, "#d4d4d8", "~฿5,000 · cloud-dependent, no CO2"),
        ("Withings Sleep Analyzer", 5500, "#d4d4d8", "~฿5,500 · closed system, no room air sensing"),
    ][::-1]
    y = np.arange(len(items))
    ax.barh(y, [x[1] for x in items], height=0.56, color=[x[2] for x in items], edgecolor="none", zorder=2)
    for yi, (name, price, col, desc) in zip(y, items):
        ours = name.startswith("SleepGuardian")
        ax.text(price + 80, yi, desc, va="center", ha="left", fontsize=8.5,
                fontweight="bold" if ours else "normal", color=ACCENT if ours else "#52525b")
    ax.set_yticks(y)
    ax.set_yticklabels([x[0] for x in items], fontsize=9)
    ax.get_yticklabels()[-1].set_color(ACCENT)
    ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.set_xlim(0, 10200)
    ax.set_xticks([0, 2000, 4000, 6000])
    ax.set_xticklabels(["฿0", "฿2,000", "฿4,000", "฿6,000"])
    _clean(ax, "x")
    save_fig(fig, "mpl_cost_comparison.png")


def plot_ai_performance():
    """Slide 7 right slot (7.4 x 2.3 in). Confusion matrix + per-class P/R/F1 on Fold 5."""
    cm = np.array(ml["confusion_matrix"])
    tp = np.diag(cm)
    precision = tp / cm.sum(axis=0)
    recall = tp / cm.sum(axis=1)
    f1 = 2 * precision * recall / (precision + recall)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 2.3), gridspec_kw={"width_ratios": [1.0, 1.55]})
    fig.subplots_adjust(left=0.13, right=0.99, top=0.86, bottom=0.21, wspace=0.28)

    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("sg", ["#ffffff", "#dbeafe", ACCENT])
    ax1.imshow(cm, cmap=cmap, vmin=0, vmax=32)
    names = ["ambient", "snore", "talk/alarm"]
    ax1.set_xticks(range(3)); ax1.set_yticks(range(3))
    ax1.set_xticklabels(names, fontsize=8.5); ax1.set_yticklabels(names, fontsize=8.5)
    ax1.set_xlabel("predicted"); ax1.set_ylabel("true (Fold 5)")
    ax1.tick_params(length=0)
    for sp in ax1.spines.values():
        sp.set_visible(False)
    for i in range(3):
        for j in range(3):
            v = cm[i, j]
            ax1.text(j, i, str(v), ha="center", va="center", fontsize=10.5, fontweight="bold",
                     color="#ffffff" if v >= 18 else INK)

    x = np.arange(3)
    w = 0.26
    series = [(precision, "precision", ACCENT), (recall, "recall", "#93c5fd"), (f1, "F1", INK)]
    for k, (vals, lab, col) in enumerate(series):
        bars = ax2.bar(x + (k - 1) * w, vals * 100, w * 0.92, label=lab, color=col, zorder=3)
        for b in bars:
            h = b.get_height()
            ax2.text(b.get_x() + b.get_width() / 2, h + 2, f"{h:.0f}", ha="center", va="bottom",
                     fontsize=7.5, color="#3f3f46")
    ax2.axhline(33.3, color="#a1a1aa", linestyle=":", linewidth=1.0, zorder=2, label="random 33.3%")
    ax2.set_xticks(x)
    ax2.set_xticklabels(["ambient (n=40)", "snore (n=35)", "talk/alarm (n=39)"], fontsize=8.5)
    ax2.set_ylim(0, 100)
    ax2.set_yticks([0, 25, 50, 75, 100])
    ax2.set_ylabel("score (%)")
    _clean(ax2, "y")
    ax2.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=4, frameon=False, fontsize=8,
               handlelength=1.0, columnspacing=1.0, borderaxespad=0.2)
    save_fig(fig, "mpl_ai_performance.png")


if __name__ == "__main__":
    plot_latency()
    plot_reliability_and_resources()
    plot_cost_comparison()
    plot_ai_performance()
    print("All 4 Matplotlib charts generated successfully!")
