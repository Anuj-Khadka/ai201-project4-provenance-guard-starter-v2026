# Capstone run log — before

- Produced by: `capstone_probe.py::main`, one trial per run, orchestrated over
  **3 fresh server starts** (a true cold start each trial)
- Service: `app.py::submit`
- 2026-11-30 01:52 · 3 trials, 1 cold + 10 warm + 5 malformed per trial

| Criterion | Target | Trial 1 | Trial 2 | Trial 3 | Verdict |
|---|---|---|---|---|---|
| 1. Cold-start ≤ 5 s | 10/10 within 5 s | 10/11 (cold 12.9 s) | 10/11 (cold 10.2 s) | 10/11 (cold 10.5 s) | **MISSED** |
| 2. Warm latency < 100 ms | ≥ 9/10 | 10/10 | 10/10 | 10/10 | **MET** |
| 3. Logging complete | 10/10 | 11/11 | 11/11 | 11/11 | **MET** |
| 4. Bad input → 4xx + logged | 5/5 | 5/5 | 5/5 | 5/5 | **MET** |
| 5. Warm cost < 0.1 s avg | avg < 0.1 s | 0.0535 s | 0.0561 s | 0.0544 s | **MET** |

The cold start is the one miss, and it's the same story all three times: the
first request pays the ~10 s model load, so it blows the 5 s bar while the ten
warm requests after it all clear it comfortably.

---

## Raw output (one JSON summary per trial, from `capstone_probe.py`)

```json
{"trial": 1, "cold_wall_ms": 12895.2, "cold_server_ms": 12876.8, "c1_within_5s": "10/11", "c1_cold_over_5s": true, "c2_warm_under_100ms": "10/10", "c3_logged_complete": "11/11", "c4_bad_4xx_and_logged": "5/5", "c5_warm_cost_avg_s": 0.0535, "warm_server_ms": [49.7, 49.1, 51.7, 52.0, 56.8, 54.1, 50.9, 54.5, 58.7, 57.8]}
{"trial": 2, "cold_wall_ms": 10160.3, "cold_server_ms": 10143.9, "c1_within_5s": "10/11", "c1_cold_over_5s": true, "c2_warm_under_100ms": "10/10", "c3_logged_complete": "11/11", "c4_bad_4xx_and_logged": "5/5", "c5_warm_cost_avg_s": 0.0561, "warm_server_ms": [51.8, 50.7, 61.1, 55.6, 60.2, 60.7, 52.1, 55.6, 59.7, 53.7]}
{"trial": 3, "cold_wall_ms": 10516.4, "cold_server_ms": 10478.7, "c1_within_5s": "10/11", "c1_cold_over_5s": true, "c2_warm_under_100ms": "10/10", "c3_logged_complete": "11/11", "c4_bad_4xx_and_logged": "5/5", "c5_warm_cost_avg_s": 0.0544, "warm_server_ms": [52.7, 50.0, 48.8, 59.4, 57.7, 54.4, 50.8, 53.6, 59.9, 56.9]}
```

Bad-input detail (identical all three trials): `empty_text` → 400,
`non_object_body` → 400, `null_text` → 400, `missing_text` → 400,
`oversized` → 413. Each left a `rejected` record in `logs/audit.jsonl`.
