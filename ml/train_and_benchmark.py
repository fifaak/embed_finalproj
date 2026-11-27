#!/usr/bin/env python3
"""
SleepGuardian G31 — Audio ML Pipeline (50% Real ESC-50 + 50% Synthetic Training
+ 100% Real Held-Out ESC-50 Benchmark + C++ Weight Export for ESP32-S3).

Dataset provenance:
  - Real audio: ESC-50 (Piczak, 2015, CC BY-NC 3.0) downloaded from
    https://github.com/karolpiczak/ESC-50
  - Split strictly by ESC-50 recording fold (ZERO data leakage):
      Folds 1, 2, 3 -> Real training pool (mixed 50/50 with synthetic clips)
      Fold 4        -> 100% Real validation set
      Fold 5        -> 100% Real held-out benchmark test set
  - Classes (matching SleepGuardian contract):
      0: ambient       (rain, wind, clock_tick, washing_machine, crickets)
      1: snore         (snoring)
      2: talking_alarm (clock_alarm, laughing, coughing, crying_baby)
"""
from __future__ import annotations

import concurrent.futures
import csv
import json
import math
import time
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
ML_DIR = ROOT / "ml"
DATA_DIR = ML_DIR / "data"
ESC_DIR = DATA_DIR / "esc50_wav"
WEIGHTS_OUT = ROOT / "firmware" / "include" / "model_weights.h"

SAMPLE_RATE = 16000
WINDOW_SAMPLES = 16000  # 1.0 s @ 16 kHz

CLASSES = ["ambient", "snore", "talking_alarm"]
CLASS_TO_ID = {c: i for i, c in enumerate(CLASSES)}

# ESC-50 category mapping (all 40 clips/category across 5 folds)
ESC_MAP = {
    "snoring": "snore",
    "clock_alarm": "talking_alarm",
    "crying_baby": "talking_alarm",
    "laughing": "talking_alarm",
    "rain": "ambient",
    "wind": "ambient",
    "clock_tick": "ambient",
    "washing_machine": "ambient",
}

# 14 Goertzel frequencies (Hz) — MUST match C++ audio_classifier.cpp identically!
GOERTZEL_FREQS = [
    120.0, 170.0, 240.0, 330.0, 450.0, 620.0, 840.0,
    1120.0, 1480.0, 1900.0, 2350.0, 2800.0, 3200.0, 3600.0,
]

ESC_RAW_BASE = "https://raw.githubusercontent.com/karolpiczak/ESC-50/master"


def download_file(url: str, dst: Path) -> bool:
    if dst.exists() and dst.stat().st_size > 1000:
        return True
    dst.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):
        try:
            urllib.request.urlretrieve(url, dst)
            return True
        except Exception:
            time.sleep(0.5 * (attempt + 1))
    return False


def download_esc50_subset() -> list[dict]:
    meta_path = DATA_DIR / "esc50.csv"
    print("[1/5] Downloading ESC-50 metadata & real audio subset...")
    if not download_file(f"{ESC_RAW_BASE}/meta/esc50.csv", meta_path):
        raise RuntimeError("Failed to download ESC-50 meta/esc50.csv")

    rows = []
    with meta_path.open("r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["category"] in ESC_MAP:
                r["sg_class"] = ESC_MAP[r["category"]]
                r["fold"] = int(r["fold"])
                rows.append(r)

    # Cap ambient & talking_alarm so classes are balanced (~40 clips per class)
    per_cat_limit = {
        "snoring": 40,
        "clock_alarm": 20, "crying_baby": 10, "laughing": 10,
        "rain": 10, "wind": 10, "clock_tick": 10, "washing_machine": 10,
    }
    counts: dict[str, int] = {}
    selected = []
    # Sort by fold to ensure even fold distribution (1..5)
    for fold in (1, 2, 3, 4, 5):
        for r in rows:
            if r["fold"] != fold:
                continue
            cat = r["category"]
            limit = per_cat_limit[cat]
            per_fold = limit // 5
            key = f"{cat}:{fold}"
            if counts.get(key, 0) < per_fold:
                counts[key] = counts.get(key, 0) + 1
                selected.append(r)

    print(f"      Selected {len(selected)} real ESC-50 5-second clips across 5 folds.")

    def _fetch(r: dict) -> bool:
        fname = r["filename"]
        return download_file(f"{ESC_RAW_BASE}/audio/{fname}", ESC_DIR / fname)

    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(_fetch, selected))

    ok = [r for r, good in zip(selected, results) if good]
    print(f"      Downloaded/cached {len(ok)}/{len(selected)} real WAV clips.")
    return ok


def load_wav_16k_windows(path: Path) -> list[np.ndarray]:
    sr, data = wavfile.read(path)
    if data.ndim > 1:
        data = data.mean(axis=1)
    if data.dtype == np.int16:
        sig = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        sig = data.astype(np.float32) / 2147483648.0
    else:
        sig = data.astype(np.float32)
        mx = np.max(np.abs(sig))
        if mx > 1.0:
            sig /= mx

    if sr != SAMPLE_RATE:
        g = math.gcd(sr, SAMPLE_RATE)
        sig = resample_poly(sig, SAMPLE_RATE // g, sr // g).astype(np.float32)

    windows = []
    for start in range(0, len(sig) - WINDOW_SAMPLES + 1, WINDOW_SAMPLES):
        w = sig[start : start + WINDOW_SAMPLES]
        rms = float(np.sqrt(np.mean(w * w)) + 1e-9)
        # Skip completely dead/empty 1 s segments
        if rms > 0.002:
            # Quantize to int16 then back to match ESP32 INMP441 16-bit PCM pipeline
            pcm16 = np.clip(w * 32767.0, -32768, 32767).astype(np.int16)
            windows.append(pcm16)
    return windows


def synthesize_window(cls: str, rng: np.random.Generator) -> np.ndarray:
    """Generate realistic 1.0 s @ 16 kHz synthetic PCM16 clip for training augmentation."""
    t = np.arange(WINDOW_SAMPLES, dtype=np.float32) / SAMPLE_RATE

    # Base dorm room noise floor (pink-ish filtered white noise)
    white = rng.normal(0.0, 1.0, WINDOW_SAMPLES).astype(np.float32)
    b = np.cumsum(white)
    b -= np.mean(b)
    b /= (np.std(b) + 1e-6)
    room = 0.5 * b + 0.5 * white

    if cls == "ambient":
        gain = rng.uniform(0.005, 0.045)
        hum_f = rng.choice([50.0, 60.0, 100.0])
        hum = rng.uniform(0.0, 0.25) * np.sin(2 * np.pi * hum_f * t + rng.uniform(0, 2 * np.pi))
        # Optional soft clock tick or steady fan
        sig = gain * (room + hum)
        if rng.random() < 0.35:
            tick_pos = int(rng.integers(1000, WINDOW_SAMPLES - 1000))
            tick_len = 80
            sig[tick_pos : tick_pos + tick_len] += rng.uniform(0.03, 0.09) * np.exp(-np.linspace(0, 6, tick_len))
    elif cls == "snore":
        # Low-frequency rhythmic pharyngeal buzz (110..260 Hz + harmonics) + breath noise
        f0 = rng.uniform(110.0, 260.0)
        vib = 1.0 + 0.06 * np.sin(2 * np.pi * rng.uniform(3.0, 8.0) * t)
        phase = 2 * np.pi * np.cumsum(f0 * vib) / SAMPLE_RATE
        buzz = (
            1.0 * np.sin(phase)
            + rng.uniform(0.3, 0.7) * np.sin(2 * phase)
            + rng.uniform(0.15, 0.45) * np.sin(3 * phase)
            + rng.uniform(0.05, 0.2) * np.sin(4 * phase)
        )
        # Breathing envelope (swell over 0.4..0.8 s)
        center = rng.uniform(0.25, 0.75)
        width = rng.uniform(0.15, 0.32)
        env = np.exp(-0.5 * ((t - center) / width) ** 2)
        gain = rng.uniform(0.06, 0.28)
        sig = gain * env * (0.75 * buzz + 0.25 * room) + rng.uniform(0.004, 0.015) * room
    else:  # talking_alarm
        if rng.random() < 0.55:
            # Alarm beep / ringtone (high-freq 1200..3500 Hz pulsed 2..6 Hz)
            f_tone = rng.uniform(1200.0, 3400.0)
            f_mod = rng.uniform(2.0, 6.5)
            duty = (np.sin(2 * np.pi * f_mod * t + rng.uniform(0, 2 * np.pi)) > rng.uniform(-0.2, 0.3)).astype(np.float32)
            tone = np.sin(2 * np.pi * f_tone * t) + 0.3 * np.sin(2 * np.pi * min(f_tone * 1.5, 3800.0) * t)
            sig = rng.uniform(0.10, 0.45) * duty * tone + rng.uniform(0.005, 0.02) * room
        else:
            # Speech / vocal burst (formants 400..2600 Hz with syllable modulation 3..7 Hz)
            f_pitch = rng.uniform(140.0, 320.0)
            f1 = rng.uniform(450.0, 950.0)
            f2 = rng.uniform(1300.0, 2600.0)
            syllables = np.maximum(0.0, np.sin(2 * np.pi * rng.uniform(3.0, 6.5) * t + rng.uniform(0, 6.28)))
            voice = (
                0.5 * np.sin(2 * np.pi * f_pitch * t)
                + 0.8 * np.sin(2 * np.pi * f1 * t)
                + 0.7 * np.sin(2 * np.pi * f2 * t)
                + 0.3 * white
            )
            sig = rng.uniform(0.08, 0.35) * syllables * voice + rng.uniform(0.005, 0.02) * room

    sig = np.clip(sig, -0.99, 0.99)
    return (sig * 32767.0).astype(np.int16)


def extract_features(pcm16: np.ndarray) -> np.ndarray:
    """
    20-feature MCU-identical extractor (matches C++ audio_classifier.cpp bit-for-bit):
      [0] rms_dbfs
      [1] zcr
      [2] frame_rms_mean
      [3] frame_rms_std_ratio (CV)
      [4] frame_rms_peak_ratio
      [5] frame_zcr_std
      [6..19] 14 log10 Goertzel band energies (120..3600 Hz, stride=2 -> 8 kHz effective)
    """
    x = pcm16.astype(np.float32) / 32768.0
    n = len(x)
    rms = float(np.sqrt(np.mean(x * x)) + 1e-6)
    rms_dbfs = float(20.0 * np.log10(rms))

    zcr = float(np.mean((x[1:] >= 0) != (x[:-1] >= 0)))

    # 20 frames x 50 ms (800 samples/frame)
    frames = x.reshape(20, n // 20)
    f_rms = np.sqrt(np.mean(frames * frames, axis=1) + 1e-12)
    f_mean = float(np.mean(f_rms))
    f_std_ratio = float(np.std(f_rms) / (f_mean + 1e-4))
    f_peak_ratio = float(np.max(f_rms) / (f_mean + 1e-4))
    f_zcr = np.mean((frames[:, 1:] >= 0) != (frames[:, :-1] >= 0), axis=1)
    f_zcr_std = float(np.std(f_zcr))

    # 14 Goertzel bands on subsampled signal (step=2, fs_eff=8000 Hz)
    xs = x[::2]
    ns = len(xs)
    t_idx = np.arange(ns, dtype=np.float32)
    bands = []
    for freq in GOERTZEL_FREQS:
        w = 2.0 * np.pi * freq / (SAMPLE_RATE / 2.0)
        re = float(np.dot(xs, np.cos(w * t_idx)))
        im = float(np.dot(xs, np.sin(w * t_idx)))
        pwr = (re * re + im * im) / (ns * ns)
        bands.append(float(np.log10(pwr + 1e-9)))

    return np.array([rms_dbfs, zcr, f_mean, f_std_ratio, f_peak_ratio, f_zcr_std, *bands], dtype=np.float32)


def export_cpp_weights(scaler: StandardScaler, mlp: MLPClassifier, meta: dict) -> None:
    """Export trained StandardScaler + 2-layer MLP weights to firmware/include/model_weights.h."""
    W1, W2 = mlp.coefs_[0], mlp.coefs_[1]      # (20, H), (H, 3)
    b1, b2 = mlp.intercepts_[0], mlp.intercepts_[1]
    mean = scaler.mean_
    scale = scaler.scale_
    n_in, n_hid = W1.shape
    n_out = W2.shape[1]

    def fmt_arr(arr: np.ndarray) -> str:
        return ", ".join(f"{float(v):.6f}f" for v in arr.ravel())

    header = f"""#pragma once
// Auto-generated by ml/train_and_benchmark.py
// Trained on 50% Real ESC-50 (Folds 1-3) + 50% Synthetic audio
// Real Held-Out Benchmark (ESC-50 Fold 5): accuracy={meta['test_acc']*100:.1f}%, macro_f1={meta['test_macro_f1']:.3f}

#define SG_MODEL_VERSION "{meta['model_version']}"
#define SG_FEAT_DIM      {n_in}
#define SG_HIDDEN_DIM    {n_hid}
#define SG_NUM_CLASSES   {n_out}

static constexpr float SG_GOERTZEL_FREQS[14] = {{
    {", ".join(f"{f:.1f}f" for f in GOERTZEL_FREQS)}
}};

static constexpr float SG_FEAT_MEAN[SG_FEAT_DIM] = {{ {fmt_arr(mean)} }};
static constexpr float SG_FEAT_SCALE[SG_FEAT_DIM] = {{ {fmt_arr(scale)} }};

// Layer 1: [{n_in} x {n_hid}] (row-major: input i -> hidden j at W1[i * SG_HIDDEN_DIM + j])
static constexpr float SG_W1[{n_in * n_hid}] = {{ {fmt_arr(W1)} }};
static constexpr float SG_B1[{n_hid}] = {{ {fmt_arr(b1)} }};

// Layer 2: [{n_hid} x {n_out}] (row-major: hidden j -> class k at W2[j * SG_NUM_CLASSES + k])
static constexpr float SG_W2[{n_hid * n_out}] = {{ {fmt_arr(W2)} }};
static constexpr float SG_B2[{n_out}] = {{ {fmt_arr(b2)} }};
"""
    WEIGHTS_OUT.write_text(header, encoding="utf-8")
    print(f"[5/5] Exported C++ neural network weights -> {WEIGHTS_OUT} ({len(header)} bytes)")


def main() -> int:
    ML_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)

    clips = download_esc50_subset()

    print("[2/5] Extracting 1 s @ 16 kHz windows & generating 50% synthetic training data...")
    real_train_X, real_train_y = [], []
    val_X, val_y = [], []
    test_X, test_y = [], []

    for r in clips:
        cid = CLASS_TO_ID[r["sg_class"]]
        wins = load_wav_16k_windows(ESC_DIR / r["filename"])
        feats = [extract_features(w) for w in wins]
        if r["fold"] in (1, 2, 3):
            real_train_X.extend(feats)
            real_train_y.extend([cid] * len(feats))
        elif r["fold"] == 4:
            val_X.extend(feats)
            val_y.extend([cid] * len(feats))
        else:  # Fold 5 = 100% REAL held-out benchmark!
            test_X.extend(feats)
            test_y.extend([cid] * len(feats))

    # Generate exact 50% synthetic matching real_train count per class (50% real + 50% synthetic!)
    synth_X, synth_y = [], []
    for cid, cname in enumerate(CLASSES):
        n_real_cls = sum(1 for y in real_train_y if y == cid)
        for _ in range(n_real_cls):
            pcm = synthesize_window(cname, rng)
            synth_X.append(extract_features(pcm))
            synth_y.append(cid)

    X_train = np.array(real_train_X + synth_X, dtype=np.float32)
    y_train = np.array(real_train_y + synth_y, dtype=np.int64)
    X_val = np.array(val_X, dtype=np.float32)
    y_val = np.array(val_y, dtype=np.int64)
    X_test = np.array(test_X, dtype=np.float32)
    y_test = np.array(test_y, dtype=np.int64)

    print(
        f"      Train: {len(real_train_y)} real (50.0%) + {len(synth_y)} synthetic (50.0%) = {len(y_train)} windows"
    )
    print(f"      Val (100% real Fold 4):       {len(y_val)} windows")
    print(f"      Benchmark (100% real Fold 5): {len(y_test)} windows")

    print("[3/5] Training compact 2-layer MLP (20 -> 24 -> 3) for ESP32-S3...")
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_val_s = scaler.transform(X_val)
    X_test_s = scaler.transform(X_test)

    best_mlp = None
    best_val_f1 = -1.0
    for alpha in (0.01, 0.05, 0.1, 0.3, 1.0):
        for seed in (42, 7, 13):
            clf = MLPClassifier(
                hidden_layer_sizes=(24,),
                activation="relu",
                alpha=alpha,
                max_iter=600,
                early_stopping=False,
                random_state=seed,
            )
            clf.fit(X_train_s, y_train)
            val_pred = clf.predict(X_val_s)
            vf1 = float(f1_score(y_val, val_pred, average="macro"))
            if vf1 > best_val_f1:
                best_val_f1 = vf1
                best_mlp = clf

    assert best_mlp is not None
    print(f"      Best Val Macro-F1 (100% real Fold 4): {best_val_f1:.3f}")

    print("[4/5] Running 100% REAL Held-Out Benchmark (ESC-50 Fold 5)...")
    y_pred = best_mlp.predict(X_test_s)
    cm = confusion_matrix(y_test, y_pred, labels=[0, 1, 2])
    report_txt = classification_report(y_test, y_pred, target_names=CLASSES, digits=3)
    test_acc = float(np.mean(y_pred == y_test))
    test_macro_f1 = float(f1_score(y_test, y_pred, average="macro"))

    print("\n=== 100% REAL HELD-OUT BENCHMARK (ESC-50 Fold 5) ===")
    print(report_txt)
    print("Confusion Matrix (rows=true, cols=pred):")
    print(cm)

    # Save confusion matrix PNG for Final Report / Rubric E7 & T6
    fig, ax = plt.subplots(figsize=(5.5, 4.6), dpi=160)
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(3), CLASSES)
    ax.set_yticks(range(3), CLASSES)
    ax.set_xlabel("Predicted class")
    ax.set_ylabel("True class (100% Real ESC-50 Fold 5)")
    ax.set_title(f"SleepGuardian On-MCU MLP Benchmark\nAcc={test_acc*100:.1f}% · Macro-F1={test_macro_f1:.3f} (Train: 50% Real + 50% Synth)")
    for i in range(3):
        for j in range(3):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black", fontsize=12, fontweight="bold")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    cm_png = ML_DIR / "confusion_matrix_real_benchmark.png"
    fig.savefig(cm_png)
    plt.close(fig)

    summary = {
        "model_version": "sg-mlp24-esc50-v1",
        "train_real_windows": len(real_train_y),
        "train_synthetic_windows": len(synth_y),
        "val_real_windows": len(y_val),
        "test_real_windows": len(y_test),
        "val_macro_f1": round(best_val_f1, 4),
        "test_acc": round(test_acc, 4),
        "test_macro_f1": round(test_macro_f1, 4),
        "classes": CLASSES,
        "confusion_matrix": cm.tolist(),
        "classification_report": report_txt,
    }
    (ML_DIR / "benchmark_report.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (ML_DIR / "benchmark_report.txt").write_text(
        f"SleepGuardian On-Device Audio MLP Benchmark (100% Real ESC-50 Fold 5)\n"
        f"Train split: {len(real_train_y)} real (50%) + {len(synth_y)} synthetic (50%) = {len(y_train)} windows\n"
        f"Val split (100% real Fold 4): {len(y_val)} windows | Macro-F1={best_val_f1:.3f}\n"
        f"Test split (100% real Fold 5): {len(y_test)} windows | Acc={test_acc*100:.1f}% | Macro-F1={test_macro_f1:.3f}\n\n"
        f"{report_txt}\nConfusion Matrix:\n{cm}\n",
        encoding="utf-8",
    )

    export_cpp_weights(scaler, best_mlp, summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
