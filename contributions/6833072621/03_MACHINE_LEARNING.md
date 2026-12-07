# 3. Machine Learning — `sg-mlp24-esc50-v1`

จำแนกเสียงในห้องนอน 3 คลาส (`ambient`, `snore`, `talking_alarm`) บน ESP32-S3 โดยตรง

## Pipeline

```mermaid
flowchart LR
  A["เสียง 1.0 s<br/>16 kHz mono"] --> B["6 time/spectral features"]
  A --> C["14 log-Goertzel bands<br/>120–3600 Hz"]
  B --> D[StandardScaler]
  C --> D
  D --> E["MLP 20 → 24 ReLU → 3 Softmax"]
  E --> F["class + confidence"]
  E -.export.-> H["model_weights.h<br/>579 params ~2.3 KB"]
```

![model size](images/ml_model_size.png)

## Dataset split

![dataset split](images/ml_dataset_split.png)

```mermaid
pie showData title Training windows (666)
  "Real ESC-50 Folds 1-3" : 333
  "Synthetic bedroom audio" : 333
```

| Split | ที่มา | Windows | ผล |
|---|---|---|---|
| Train | ESC-50 Fold 1–3 + synthetic | 666 | — |
| Validation | ESC-50 Fold 4 (real) | 116 | Macro-F1 0.776 |
| Test | ESC-50 Fold 5 (real, hold-out) | 114 | Acc 71.9% / Macro-F1 0.719 |

## ผลต่อคลาส (Test, Fold 5)

![per class](images/ml_per_class.png)

```mermaid
xychart-beta
  title "Precision / Recall / F1 per class"
  x-axis [ambient, snore, talking_alarm]
  y-axis "score" 0 --> 1
  bar [0.676, 0.714, 0.771]
  bar [0.625, 0.857, 0.692]
  line [0.649, 0.779, 0.730]
```

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| ambient | 0.676 | 0.625 | 0.649 | 40 |
| snore | 0.714 | 0.857 | 0.779 | 35 |
| talking_alarm | 0.771 | 0.692 | 0.730 | 39 |
| **macro avg** | 0.720 | 0.725 | **0.719** | 114 |

## Confusion matrix

| จริง \ ทาย | ambient | snore | talking_alarm |
|---|---|---|---|
| ambient | **25** | 8 | 7 |
| snore | 4 | **30** | 1 |
| talking_alarm | 8 | 4 | **27** |

![confusion matrix](images/ml_confusion_matrix.png)

## วิเคราะห์
- `snore` recall สูงสุด (0.857) — เสียงกรนมีพลังงานความถี่ต่ำชัด แยกได้ง่าย
- `ambient` ต่ำสุด — มักถูกทายเป็น snore (8) เพราะเสียงพื้นหลังบางแบบมีความถี่ต่ำคล้ายกัน
- โมเดลเล็กมาก (579 params) แต่ผ่านเป้า ≥70% บนเสียงจริงที่ไม่เคยเห็น

อ้างอิง: `ml/train_and_benchmark.py`, `ml/benchmark_report.txt`
