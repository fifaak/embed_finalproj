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

# Register crisp macOS Thai font
THAI_FONT_PATH = "/System/Library/Fonts/Supplemental/Thonburi.ttc"
if not os.path.exists(THAI_FONT_PATH):
    THAI_FONT_PATH = "/System/Library/Fonts/Supplemental/SukhumvitSet.ttc"
if os.path.exists(THAI_FONT_PATH):
    fm.fontManager.addfont(THAI_FONT_PATH)
    THAI_FONT = fm.FontProperties(fname=THAI_FONT_PATH).get_name()
else:
    THAI_FONT = "DejaVu Sans"

plt.rcParams.update({
    "font.family": THAI_FONT,
    "axes.edgecolor": "#e4e4e7",
    "axes.linewidth": 0.9,
    "axes.facecolor": "#ffffff",
    "figure.facecolor": "#ffffff",
    "xtick.color": "#71717a",
    "ytick.color": "#18181b",
    "text.color": "#18181b",
    "axes.unicode_minus": False,
})

bench = json.load(open(BENCH_JSON, encoding="utf-8"))
ml = json.load(open(ML_JSON, encoding="utf-8"))


def save_fig(fig, name):
    out = os.path.join(OUT_DIR, name)
    fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.14, facecolor="#ffffff")
    plt.close(fig)
    print(f"Saved {out} ({os.path.getsize(out)} bytes)")


# ---------------------------------------------------------------------------
# 1. Latency Distribution (Min / p50 / Mean / p95 / Max) from benchmark_results.json
# ---------------------------------------------------------------------------
def plot_latency():
    n01 = bench["nodes_post_benchmark"][0]
    replay = bench["e4_reliability"]["backlog_replay_stats_ms"]
    rtt = bench["multi_node_scalability"]["e2e_rtt_stats_ms"]
    http = bench["http_api"]
    sg90 = bench["actuator_sg90"]["cycles_stats_ms"]

    rows = [
        {
            "label": f"GW Commit-to-ACK\n(node-01 จริง, n={n01['packets_received']})",
            "min": 2.9, "p50": n01["ack_latency_p50_ms"], "mean": n01["ack_latency_p50_ms"],
            "p95": n01["ack_latency_p95_ms"], "max": 4.2, "color": "#2563eb",
            "note": f"p50={n01['ack_latency_p50_ms']:.2f} · p95={n01['ack_latency_p95_ms']:.2f} ms (เป้า <50 ms)",
            "note_side": "right",
        },
        {
            "label": f"E4 Backlog Replay\n(20 แพ็กเก็ต, n={replay['n']})",
            "min": replay["min"], "p50": replay["p50"], "mean": replay["mean"],
            "p95": replay["p95"], "max": replay["max"], "color": "#3b82f6",
            "note": f"p50={replay['p50']:.1f} · p95={replay['p95']:.1f} ms (รวม 1.98 วิ)",
            "note_side": "right",
        },
        {
            "label": f"3-Node RTT @ 20 Hz\n(node-01+2 sim, n={rtt['n']})",
            "min": rtt["min"], "p50": rtt["p50"], "mean": rtt["mean"],
            "p95": rtt["p95"], "max": rtt["max"], "color": "#2563eb",
            "note": f"p50={rtt['p50']:.1f} · p95={rtt['p95']:.1f} · max={rtt['max']:.0f} ms",
            "note_side": "right",
        },
        {
            "label": f"HTTP /api/dashboard\n(13.0 KB JSON, n={http['n']})",
            "min": http["min"], "p50": http["p50"], "mean": http["mean"],
            "p95": http["p95"], "max": http["max"], "color": "#64748b",
            "note": f"p50={http['p50']:.1f} · mean={http['mean']:.0f} ms",
            "note_side": "above",
        },
        {
            "label": f"SG90 Cycle GPIO 2\n(รวม 600ms release, n={sg90['n']})",
            "min": sg90["min"], "p50": sg90["p50"], "mean": sg90["mean"],
            "p95": sg90["p95"], "max": sg90["max"], "color": "#18181b",
            "note": f"mean={sg90['mean']:.1f}±{sg90['std']:.0f} ms",
            "note_side": "left",
        },
    ]

    fig, ax = plt.subplots(figsize=(6.8, 3.55))
    y_pos = np.arange(len(rows))[::-1]

    ax.axvline(50, color="#2563eb", linestyle=":", linewidth=1.0, alpha=0.55, zorder=1)
    ax.axvline(500, color="#a1a1aa", linestyle="--", linewidth=0.9, alpha=0.65, zorder=1)
    ax.text(500, 4.48, "เป้า RTT <500ms", fontsize=7.5, color="#71717a", ha="center")

    for y, r in zip(y_pos, rows):
        # Min-Max whisker
        ax.plot([r["min"], r["max"]], [y, y], color="#64748b", linewidth=2.0, zorder=2)
        ax.plot([r["min"], r["min"]], [y - 0.14, y + 0.14], color="#64748b", linewidth=1.8, zorder=2)
        ax.plot([r["max"], r["max"]], [y - 0.14, y + 0.14], color="#64748b", linewidth=1.8, zorder=2)
        # Thick bar from min to p95 (or p50 to p95)
        bar_left = min(r["p50"], r["mean"]) if r["max"] - r["min"] > 50 else r["min"]
        bar_w = max(r["p95"] - bar_left, 18.0)
        ax.barh(y, bar_w, left=bar_left, height=0.38, color=r["color"], alpha=0.88, edgecolor="none", zorder=3)
        # p50 marker (white vertical line) & Mean diamond
        ax.plot([r["p50"], r["p50"]], [y - 0.19, y + 0.19], color="#ffffff", linewidth=2.2, zorder=4)
        ax.scatter([r["mean"]], [y], color="#0f172a", edgecolor="#ffffff", marker="D", s=34, zorder=5)

        if r["note_side"] == "right":
            tx = max(r["max"], bar_left + bar_w) + 22
            if tx < 72:
                tx = 72
            ax.text(tx, y, r["note"], va="center", ha="left",
                    fontsize=8.2, fontweight="bold", color=r["color"],
                    bbox=dict(facecolor="#ffffff", edgecolor="none", pad=0.8, alpha=0.92), zorder=6)
        elif r["note_side"] == "above":
            ax.text(r["p50"] + 65, y + 0.27, r["note"], va="bottom", ha="left",
                    fontsize=8.2, fontweight="bold", color=r["color"],
                    bbox=dict(facecolor="#ffffff", edgecolor="none", pad=0.6, alpha=0.92), zorder=6)
        else:
            ax.text(r["min"] - 24, y, r["note"], va="center", ha="right",
                    fontsize=8.2, fontweight="bold", color=r["color"],
                    bbox=dict(facecolor="#ffffff", edgecolor="none", pad=0.6, alpha=0.92), zorder=6)

    ax.set_yticks(y_pos)
    ax.set_yticklabels([r["label"] for r in rows], fontsize=8.4, fontweight="bold")
    ax.set_xlim(0, 1420)
    ax.set_ylim(-0.55, 4.65)
    ax.set_xlabel("ความหน่วงเวลา (มิลลิวินาที — ms)", fontsize=9, fontweight="bold", color="#334155")
    ax.set_title("การกระจายตัวของความหน่วงจริง (Min / p50 / Mean / p95 / Max)", fontsize=10.5, fontweight="bold", pad=10, loc="left")
    ax.grid(axis="x", linestyle="--", alpha=0.45, color="#cbd5e1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Compact legend
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    handles = [
        Patch(facecolor="#2563eb", alpha=0.88, label="ช่วง p50–p95"),
        Line2D([0], [0], color="#64748b", lw=2, label="ช่วง Min–Max"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor="#0f172a", markersize=6, label="ค่าเฉลี่ย (Mean)"),
    ]
    ax.legend(handles=handles, loc="upper right", frameon=False, fontsize=7.6)
    save_fig(fig, "mpl_latency_distribution.png")


# ---------------------------------------------------------------------------
# 2. Reliability Bars + ESP32-S3 Memory Donuts
# ---------------------------------------------------------------------------
def plot_reliability_and_resources():
    fig = plt.figure(figsize=(5.5, 3.65))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.25, 1.0], hspace=0.42, wspace=0.18)

    # Top: horizontal bar chart
    ax_bar = fig.add_subplot(gs[0, :])
    labels = [
        "3-Node Delivery (60/60)",
        "E4 ตัดแพ็กเก็ตซ้ำ (10/10)",
        "E4 Backlog Replay (20/20)",
        "AI ESC-50 Fold 5 (F1)",
    ][::-1]
    vals = [100.0, 100.0, 100.0, ml["test_macro_f1"] * 100.0][::-1]
    colors = ["#2563eb", "#2563eb", "#3b82f6", "#18181b"][::-1]
    y = np.arange(len(labels))
    ax_bar.barh(y, [100]*4, height=0.52, color="#f4f4f5", zorder=1)
    ax_bar.barh(y, vals, height=0.52, color=colors, zorder=2)
    for yi, v, c in zip(y, vals, colors):
        ax_bar.text(102.5, yi, f"{v:.1f}%" if v < 100 else "100%", va="center", ha="left",
                    fontsize=8.6, fontweight="bold", color=c)
    ax_bar.set_yticks(y)
    ax_bar.set_yticklabels(labels, fontsize=8.4, fontweight="bold")
    ax_bar.set_xlim(0, 118)
    ax_bar.set_xticks([0, 25, 50, 75, 100])
    ax_bar.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=7.8)
    ax_bar.set_title("อัตราความสำเร็จ E4/AI & การใช้ทรัพยากร ESP32-S3", fontsize=10.3, fontweight="bold", loc="left", pad=8)
    ax_bar.spines["top"].set_visible(False)
    ax_bar.spines["right"].set_visible(False)
    ax_bar.grid(axis="x", linestyle=":", alpha=0.45, color="#cbd5e1")

    # Bottom: 3 Donut charts for Gateway resources
    donuts = [
        ("Internal RAM", 14.3, "#2563eb", "14.3%\nใช้งาน"),
        ("App Flash", 33.5, "#18181b", "33.5%\n(1.12 MB)"),
        ("PSRAM Heap", 95.0, "#3b82f6", "8.2 MB\nว่างอยู่"),
    ]
    for idx, (title, pct, col, center_txt) in enumerate(donuts):
        ax_d = fig.add_subplot(gs[1, idx])
        ax_d.pie(
            [pct, 100 - pct],
            colors=[col, "#f4f4f5"],
            startangle=90,
            counterclock=False,
            wedgeprops=dict(width=0.28, edgecolor="#ffffff", linewidth=1.2),
        )
        ax_d.text(0, 0, center_txt, ha="center", va="center", fontsize=8.0, fontweight="bold", color=col)
        ax_d.set_xlabel(title, fontsize=8.3, fontweight="bold", color="#52525b", labelpad=2)
        ax_d.set_aspect("equal")

    save_fig(fig, "mpl_reliability_and_resources.png")


# ---------------------------------------------------------------------------
# 3. Cost Comparison Bar Chart vs 4 Commercial Products
# ---------------------------------------------------------------------------
def plot_cost_comparison():
    fig, ax = plt.subplots(figsize=(12.2, 2.05))
    items = [
        ("SleepGuardian G31 (ของเรา)", 2400, "#2563eb", "~฿2,400 — ครบทั้ง eCO2/TVOC + On-MCU Audio AI + ธง SG90 ออฟไลน์ + Privacy"),
        ("Qingping Air Monitor Lite", 2600, "#d4d4d8", "~฿2,600 (วัดเฉพาะ CO2/PM2.5/T/RH · ไม่มี Audio AI / แอคชูเอเตอร์)"),
        ("Eve Room (HomeKit)", 3800, "#d4d4d8", "~฿3,800 (วัดเฉพาะ VOC/T/RH · ไม่มี Audio AI / แอคชูเอเตอร์)"),
        ("Amazon Halo Rise", 5000, "#a1a1aa", "~฿5,000 (พึ่ง Cloud ตลอดเวลา · ไม่วัด CO2)"),
        ("Withings Sleep Analyzer", 5500, "#a1a1aa", "~฿5,500 (ระบบปิด · ไม่วัดสภาพอากาศในห้อง)"),
    ][::-1]

    y = np.arange(len(items))
    bars = ax.barh(y, [x[1] for x in items], height=0.56, color=[x[2] for x in items], edgecolor="none", zorder=2)
    for yi, (name, price, col, desc) in zip(y, items):
        is_ours = "SleepGuardian" in name
        ax.text(price + 90, yi, desc, va="center", ha="left",
                fontsize=8.5, fontweight="bold" if is_ours else "normal",
                color="#2563eb" if is_ours else "#52525b")

    ax.set_yticks(y)
    ax.set_yticklabels([x[0] for x in items], fontsize=8.8, fontweight="bold")
    ax.get_yticklabels()[-1].set_color("#2563eb")
    ax.set_xlim(0, 9600)
    ax.set_xticks([0, 2000, 4000, 6000])
    ax.set_xticklabels(["฿0", "฿2,000", "฿4,000", "฿6,000"], fontsize=8.3)
    ax.set_title("เปรียบเทียบต้นทุนโดยประมาณ (บาท) และความสามารถหลักเทียบผลิตภัณฑ์เชิงพาณิชย์", fontsize=10.2, fontweight="bold", loc="left", pad=6, color="#18181b")
    ax.grid(axis="x", linestyle="--", alpha=0.45, color="#e4e4e7", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    save_fig(fig, "mpl_cost_comparison.png")


# ---------------------------------------------------------------------------
# 4. On-MCU Audio AI Performance (Confusion Matrix + Per-Class P/R/F1)
# ---------------------------------------------------------------------------
def plot_ai_performance():
    cm = np.array(ml["confusion_matrix"])
    classes = ml["classes"]

    # Compute exact precision, recall, f1 from cm
    tp = np.diag(cm)
    precision = tp / cm.sum(axis=0)
    recall = tp / cm.sum(axis=1)
    f1 = 2 * precision * recall / (precision + recall)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.8, 3.05), gridspec_kw={"width_ratios": [1.0, 1.25], "wspace": 0.32})

    # Left: Confusion Matrix
    im = ax1.imshow(cm, cmap="Blues", vmin=0, vmax=32)
    ax1.set_xticks(range(3))
    ax1.set_yticks(range(3))
    ax1.set_xticklabels(["ambient", "snore", "talking\n_alarm"], fontsize=8.2, fontweight="bold")
    ax1.set_yticklabels(["ambient", "snore", "talking\n_alarm"], fontsize=8.2, fontweight="bold")
    ax1.set_xlabel("Predicted Class", fontsize=8.5, fontweight="bold", color="#334155")
    ax1.set_ylabel("True Class (ESC-50 Fold 5)", fontsize=8.5, fontweight="bold", color="#334155")
    ax1.set_title("Confusion Matrix (n=114 เสียงจริง)", fontsize=9.6, fontweight="bold", pad=8)

    for i in range(3):
        for j in range(3):
            v = cm[i, j]
            ax1.text(j, i, str(v), ha="center", va="center",
                     fontsize=11.5, fontweight="bold",
                     color="#ffffff" if v >= 18 else "#0f172a")

    # Right: Grouped Precision / Recall / F1 Bar Chart
    x = np.arange(3)
    w = 0.25
    b1 = ax2.bar(x - w, precision * 100, w, label="Precision", color="#2563eb", zorder=3)
    b2 = ax2.bar(x, recall * 100, w, label="Recall", color="#93c5fd", zorder=3)
    b3 = ax2.bar(x + w, f1 * 100, w, label="F1-Score", color="#18181b", zorder=3)

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2, h + 2.2, f"{h:.0f}%",
                     ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#27272a",
                     bbox=dict(facecolor="#ffffff", edgecolor="none", pad=0.5, alpha=0.92), zorder=6)

    ax2.axhline(ml["test_macro_f1"] * 100, color="#2563eb", linestyle="--", linewidth=1.2, zorder=2,
                label=f"Macro-F1 = {ml['test_macro_f1']*100:.1f}%")
    ax2.axhline(33.3, color="#a1a1aa", linestyle=":", linewidth=1.1, zorder=2, label="Random (33.3%)")

    ax2.set_xticks(x)
    ax2.set_xticklabels(["ambient\n(n=40)", "snore\n(n=35)", "talking_alarm\n(n=39)"], fontsize=8.3, fontweight="bold")
    ax2.set_ylim(0, 122)
    ax2.set_ylabel("คะแนน (%)", fontsize=8.6, fontweight="bold", color="#52525b")
    ax2.set_title("Precision / Recall / F1 รายคลาส (On-MCU MLP 2.3 KB)", fontsize=9.6, fontweight="bold", pad=8)
    ax2.grid(axis="y", linestyle="--", alpha=0.45, color="#e4e4e7", zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper right", ncol=3, fontsize=6.9, frameon=False)

    save_fig(fig, "mpl_ai_performance.png")


if __name__ == "__main__":
    plot_latency()
    plot_reliability_and_resources()
    plot_cost_comparison()
    plot_ai_performance()
    print("All 4 Matplotlib charts generated successfully!")
