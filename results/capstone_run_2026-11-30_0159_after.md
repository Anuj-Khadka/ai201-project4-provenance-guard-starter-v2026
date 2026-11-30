# Capstone run log — after

- Produced by: `capstone_probe.py::main`, one trial per run, orchestrated over
  **3 fresh server starts** (so "cold" is the first request each time)
- Service: `app.py::submit`, with the Milestone 6 fix (model preloaded at startup)
- 2026-11-30 01:59 · 3 trials, 1 cold + 10 warm + 5 malformed per trial

| Criterion | Target | Trial 1 | Trial 2 | Trial 3 | Verdict |
|---|---|---|---|---|---|
| 1. Cold-start ≤ 5 s | 10/10 within 5 s | 11/11 (first 0.34 s) | 11/11 (first 0.33 s) | 11/11 (first 0.35 s) | **MET** (was MISSED) |
| 2. Warm latency < 100 ms | ≥ 9/10 | 10/10 | 9/10 | 10/10 | **MET** |
| 3. Logging complete | 10/10 | 11/11 | 11/11 | 11/11 | **MET** |
| 4. Bad input → 4xx + logged | 5/5 | 5/5 | 5/5 | 5/5 | **MET** |
| 5. Warm cost < 0.1 s avg | avg < 0.1 s | 0.0554 s | 0.0689 s | 0.0554 s | **MET** |

The first request is now ~0.33 s, not ~10 s — the model is already resident
when the service starts accepting requests. (Trial 2's warm latency was 9/10:
one run hit 135 ms, still inside the 9/10 allowance.)

---

## Raw output (one JSON summary per trial, from `capstone_probe.py`)

```json
{"trial": 1, "cold_wall_ms": 335.6, "cold_server_ms": 311.1, "c1_within_5s": "11/11", "c1_cold_over_5s": false, "c2_warm_under_100ms": "10/10", "c3_logged_complete": "11/11", "c4_bad_4xx_and_logged": "5/5", "c5_warm_cost_avg_s": 0.0554, "warm_server_ms": [51.5, 52.1, 51.5, 55.8, 60.2, 54.3, 52.9, 55.5, 59.8, 60.8]}
{"trial": 2, "cold_wall_ms": 329.9, "cold_server_ms": 320.5, "c1_within_5s": "11/11", "c1_cold_over_5s": false, "c2_warm_under_100ms": "9/10", "c3_logged_complete": "11/11", "c4_bad_4xx_and_logged": "5/5", "c5_warm_cost_avg_s": 0.0689, "warm_server_ms": [55.2, 59.0, 57.3, 65.0, 67.5, 61.6, 59.1, 66.6, 62.5, 135.3]}
{"trial": 3, "cold_wall_ms": 349.8, "cold_server_ms": 314.4, "c1_within_5s": "11/11", "c1_cold_over_5s": false, "c2_warm_under_100ms": "10/10", "c3_logged_complete": "11/11", "c4_bad_4xx_and_logged": "5/5", "c5_warm_cost_avg_s": 0.0554, "warm_server_ms": [50.4, 50.2, 51.7, 54.5, 57.5, 54.2, 58.9, 58.8, 63.5, 54.5]}
```
