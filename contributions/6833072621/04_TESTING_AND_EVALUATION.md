# 4. ทดสอบและประเมินผลระบบ

ที่มา: `docs/metrics/benchmark_results.json`, `scripts/run_benchmark.py`

## ขั้นตอนทดสอบ

```mermaid
flowchart LR
  A[Unit test ทีละโมดูล] --> B[ML test บน ESC-50 Fold 5]
  B --> C[Latency Node → Gateway]
  C --> D[3-node load test @ 20 Hz]
  D --> E[Fault injection: dup / out-of-order / backlog]
  E --> F[Servo timing]
  F --> G[Memory headroom]
```

## Latency (Commit-to-ACK, n=71)

![latency](images/eval_latency.png)

```mermaid
xychart-beta
  title "Gateway Commit-to-ACK latency (ms)"
  x-axis [p50, p95]
  y-axis "ms" 0 --> 5
  bar [3.45, 3.72]
```

## Fault tolerance (E4)

![reliability](images/eval_reliability.png)

```mermaid
xychart-beta
  title "E4 reliability — handled / injected"
  x-axis ["Duplicates dropped", "Backlog replayed"]
  y-axis "messages" 0 --> 20
  bar [10, 20]
```

## Gateway memory usage

![memory](images/eval_memory.png)

```mermaid
pie showData title Gateway RAM used (%)
  "Used" : 14.3
  "Free" : 85.7
```

```mermaid
pie showData title Gateway Flash used (%)
  "Used" : 33.5
  "Free" : 66.5
```

## สรุปผล

| การทดสอบ | ผล | สถานะ |
|---|---|---|
| Commit-to-ACK latency | 3.45 ms p50 · 3.72 ms p95 | ✅ |
| 3-node @ 20 Hz (n=60) | 100% delivered, 0% loss, RTT p50 68.23 ms | ✅ |
| Duplicates | 10/10 dropped | ✅ |
| Backlog | 20/20 replayed ใน 1.98 s | ✅ |
| SG90 cycle | 958.1 ± 269.1 ms (รวม 600 ms PWM release) | ✅ |
| ML on-device | 71.9% Acc / 0.719 Macro-F1 | ✅ |
| Memory | RAM 14.3% · Flash 33.5% · PSRAM ว่าง 8,196 KB | ✅ |
