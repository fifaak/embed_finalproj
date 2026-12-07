import sys, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import date, timedelta

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
C = ["#2E86AB", "#F18F01", "#3BB273", "#C73E1D"]

def save(name):
    plt.tight_layout(); plt.savefig(f"{out}/{name}", dpi=150); plt.close()

# 1. per-class metrics
cls = ["ambient", "snore", "talking_alarm"]
p, r, f = [0.676, 0.714, 0.771], [0.625, 0.857, 0.692], [0.649, 0.779, 0.730]
x = range(3); w = 0.26
plt.figure(figsize=(8, 4.5))
for i, (v, lab) in enumerate([(p, "Precision"), (r, "Recall"), (f, "F1")]):
    b = plt.bar([j + (i - 1) * w for j in x], v, w, label=lab, color=C[i])
    plt.bar_label(b, fmt="%.2f", fontsize=9)
plt.axhline(0.70, ls="--", color="gray"); plt.text(2.45, 0.71, "target 0.70", color="gray", ha="right")
plt.xticks(list(x), cls); plt.ylim(0, 1); plt.legend(loc="lower right")
plt.title("Audio classifier — test set (ESC-50 Fold 5, n=114)")
save("ml_per_class.png")

# 2. confusion matrix
cm = [[25, 8, 7], [4, 30, 1], [8, 4, 27]]
plt.figure(figsize=(5.5, 4.8))
plt.imshow(cm, cmap="Blues")
for i in range(3):
    for j in range(3):
        plt.text(j, i, cm[i][j], ha="center", va="center", color="white" if cm[i][j] > 15 else "black", fontsize=14)
plt.xticks(range(3), cls); plt.yticks(range(3), cls)
plt.xlabel("Predicted"); plt.ylabel("Actual"); plt.title("Confusion matrix (Acc 71.9%)")
plt.colorbar(fraction=0.046); save("ml_confusion_matrix.png")

# 3. dataset split
plt.figure(figsize=(8, 4))
splits = ["Train\n(Fold 1-3 + synthetic)", "Validation\n(Fold 4)", "Test\n(Fold 5)"]
real, syn = [333, 116, 114], [333, 0, 0]
plt.barh(splits, real, color=C[0], label="Real ESC-50")
plt.barh(splits, syn, left=real, color=C[1], label="Synthetic bedroom")
for i, t in enumerate([666, 116, 114]): plt.text(t + 8, i, str(t), va="center")
plt.gca().invert_yaxis(); plt.xlabel("audio windows (1.0 s)"); plt.legend(); plt.title("Dataset split")
save("ml_dataset_split.png")

# 4. model size
plt.figure(figsize=(7, 3.5))
layers = ["Layer 1 (20→24)\n504 params", "Layer 2 (24→3)\n75 params"]
plt.pie([504, 75], labels=layers, colors=[C[0], C[1]], autopct="%1.0f%%", startangle=90, wedgeprops={"width": 0.45})
plt.title("MLP 579 params (~2.3 KB float32)"); save("ml_model_size.png")

# 5. latency
plt.figure(figsize=(6, 4))
b = plt.bar(["p50", "p95"], [3.45, 3.72], color=[C[0], C[1]], width=0.5)
plt.bar_label(b, fmt="%.2f ms"); plt.ylabel("ms"); plt.ylim(0, 5)
plt.title("Gateway Commit-to-ACK latency (n=71)"); save("eval_latency.png")

# 6. reliability
plt.figure(figsize=(7, 4))
names = ["Duplicates\ndropped", "Backlog\nreplayed", "3-node packets\ndelivered (%)"]
b = plt.bar(names, [100, 100, 100], color=C[2], width=0.5)
plt.bar_label(b, labels=["10/10", "20/20", "100% (0% loss)"])
plt.ylim(0, 115); plt.ylabel("% success"); plt.title("Reliability tests (E4 + 3 nodes @ 20 Hz)")
save("eval_reliability.png")

# 7. memory
plt.figure(figsize=(7, 3.2))
items, used = ["RAM", "Flash"], [14.3, 33.5]
plt.barh(items, used, color=C[3]); plt.barh(items, [100 - u for u in used], left=used, color="#ddd")
for i, u in enumerate(used): plt.text(u + 1, i, f"{u}% used", va="center")
plt.xlim(0, 100); plt.xlabel("%"); plt.title("Gateway ESP32-S3 N16R8 memory (PSRAM free 8,196 KB)")
save("eval_memory.png")

# 8. gantt
tasks = [("Blueprint & architecture", "2026-11-03", 5, "Plan"),
         ("Parts + pin map", "2026-11-08", 3, "Plan"),
         ("Wire Sensor Node", "2026-11-10", 5, "HW"),
         ("Wire Gateway", "2026-11-12", 5, "HW"),
         ("Feature design + dataset", "2026-11-10", 5, "ML"),
         ("Train MLP + export header", "2026-11-15", 5, "ML"),
         ("MQTT + gateway cloud", "2026-11-21", 7, "INT"),
         ("Benchmark + evaluation", "2026-11-28", 7, "TEST"),
         ("Report / slides / video", "2026-12-03", 4, "TEST")]
col = {"Plan": C[0], "HW": C[1], "ML": C[2], "INT": "#8E6C8A", "TEST": C[3]}
fig, ax = plt.subplots(figsize=(10, 5))
for i, (n, s, d, g) in enumerate(tasks):
    st = date.fromisoformat(s)
    ax.barh(i, d, left=mdates.date2num(st), color=col[g])
for m, lab in [("2026-11-20", "Checkpoint"), ("2026-12-07", "Final")]:
    ax.axvline(mdates.date2num(date.fromisoformat(m)), color="black", ls="--")
    ax.text(mdates.date2num(date.fromisoformat(m)), len(tasks) - 0.2, " " + lab, ha="left", va="top")
ax.set_yticks(range(len(tasks))); ax.set_yticklabels([t[0] for t in tasks]); ax.invert_yaxis()
ax.xaxis_date(); ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=0)); ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
ax.set_title("Work plan (milestones real, phase ranges approximate)")
save("plan_gantt.png")

# 9. block diagram
fig, ax = plt.subplots(figsize=(11, 4)); ax.axis("off")
def box(x, y, t, c):
    ax.text(x, y, t, ha="center", va="center", fontsize=10,
            bbox=dict(boxstyle="round,pad=0.6", fc=c, ec="black"))
box(0.08, 0.5, "Sensors\nINMP441\nmmWave / IMU", "#e8f1f8")
box(0.32, 0.5, "Sensor Node\nESP32-S3 #1\nOn-MCU AI\nmemset raw PCM", "#cfe3f1")
box(0.58, 0.5, "Gateway\nESP32-S3 #2\nENS160/AHT21\nSG90 flag", "#fde2c4")
box(0.86, 0.8, "Web + 3D twin /3d", "#d7f0de")
box(0.86, 0.5, "ThingSpeak :8883", "#d7f0de")
box(0.86, 0.2, "Discord :443", "#d7f0de")
for a, b in [((0.15, 0.5), (0.24, 0.5)), ((0.40, 0.5), (0.50, 0.5)),
             ((0.66, 0.55), (0.77, 0.8)), ((0.66, 0.5), (0.77, 0.5)), ((0.66, 0.45), (0.78, 0.2))]:
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", lw=1.5))
ax.text(0.45, 0.6, "MQTT\nCommit-before-ACK", ha="center", fontsize=8)
ax.text(0.72, 0.05, "TLS", ha="center", fontsize=8)
ax.set_title("SleepGuardian system blueprint"); save("blueprint.png")

# 10. pin map
fig, ax = plt.subplots(figsize=(10, 5)); ax.axis("off")
rows = [["Node", "INMP441 mic", "I2S", "BCLK 6, WS 4, SD 5"],
        ["Node", "I2C bus / MPU-6050", "I2C 100 kHz", "SDA 2, SCL 1"],
        ["Node", "LD2410C mmWave", "UART + DIO", "RX 18, TX 21, OUT 10"],
        ["Node", "KY-004 mute key", "ISR", "15"],
        ["Node", "KY-016 RGB LED", "LEDC 5 kHz", "11 / 12 / 13"],
        ["Gateway", "ENS160 + AHT21", "I2C", "SDA 8, SCL 9"],
        ["Gateway", "SG90 servo", "LEDC 50 Hz", "2"],
        ["Gateway", "RGB LED", "GPIO", "4 / 5 / 6"],
        ["Gateway", "Buzzer", "GPIO", "1"]]
t = ax.table(cellText=rows, colLabels=["Board", "Device", "Interface", "Pins"], loc="center", cellLoc="left")
t.auto_set_font_size(False); t.set_fontsize(10); t.scale(1, 1.6)
for (i, j), c in t.get_celld().items():
    if i == 0: c.set_facecolor("#2E86AB"); c.get_text().set_color("white")
    elif rows[i - 1][0] == "Gateway": c.set_facecolor("#fde2c4")
    else: c.set_facecolor("#e8f1f8")
ax.set_title("Pin map — both ESP32-S3 boards"); save("wiring_pinmap.png")
print("done")
