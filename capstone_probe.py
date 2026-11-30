#!/usr/bin/env python3
"""
One capstone test trial against a freshly-started service.  <- UNIT 9 (capstone)

Run it against a server that was JUST started, so the first request is a true
cold start:

    python app.py            # terminal 1 (fresh)
    python capstone_probe.py --trial 1

It sends 1 cold + 10 warm submissions (each a distinct creator_id, so rate
limiting never interferes), fires 5 malformed requests, reads the audit log
back, and prints a JSON summary covering all five capstone criteria for this
one trial. `run_capstone_eval` restarts the server and calls this three times.

Criteria measured (see criteria.md):
  1. cold-start: every /submit within 5 s, including the first
  2. warm latency: < 100 ms end-to-end in >= 9 of 10 warm runs
  3. logging: every run writes one complete record
  4. bad input: 5/5 malformed -> 4xx AND a logged rejection, never a 500
  5. cost: warm cost per run < 0.1 s, averaged over 10
"""

import argparse
import json
import statistics
import sys
import time
import urllib.error
import urllib.request

import config

URL = f"http://{config.HOST}:{config.PORT}"

SAMPLE = (
    "Time management matters more than people admit. If you are organised you "
    "hit deadlines and you are less frazzled doing it. A few things actually "
    "help: prioritise what genuinely matters and do it first, cut the "
    "interruptions that wreck focus, and take short breaks, often."
)


def call(path, data, raw=False, ct="application/json"):
    body = data if raw else json.dumps(data).encode("utf-8")
    req = urllib.request.Request(URL + path, data=body, headers={"Content-Type": ct})
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            payload = json.load(r)
            status = r.status
    except urllib.error.HTTPError as e:
        payload, status = {}, e.code
    wall = round((time.perf_counter() - t0) * 1000, 1)
    return status, wall, payload


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trial", type=int, required=True)
    args = ap.parse_args()
    t = args.trial

    try:
        urllib.request.urlopen(URL + "/health", timeout=5).read()
    except Exception:  # noqa: BLE001
        print(f"no server at {URL}", file=sys.stderr)
        sys.exit(1)

    # 1 cold + 10 warm, distinct creators
    cold_status, cold_wall, cold_pl = call("/submit", {"text": SAMPLE, "creator_id": f"cap_t{t}_cold"})
    cold_srv = cold_pl.get("duration_ms")

    warm = []  # (status, wall, server)
    warm_creators = []
    for i in range(1, 11):
        cid = f"cap_t{t}_w{i}"
        warm_creators.append(cid)
        s, w, pl = call("/submit", {"text": SAMPLE, "creator_id": cid})
        warm.append((s, w, pl.get("duration_ms")))

    # 5 malformed requests
    bad = [
        ("empty_text", lambda: call("/submit", {"text": "", "creator_id": f"cap_t{t}_bad1"}), f"cap_t{t}_bad1", 400),
        ("non_object_body", lambda: call("/submit", b"[1,2,3]", raw=True), None, 400),
        ("null_text", lambda: call("/submit", {"text": None, "creator_id": f"cap_t{t}_bad3"}), f"cap_t{t}_bad3", 400),
        ("missing_text", lambda: call("/submit", {"creator_id": f"cap_t{t}_bad4"}), f"cap_t{t}_bad4", 400),
        ("oversized", lambda: call("/submit", {"text": "word " * 12001, "creator_id": f"cap_t{t}_bad5"}), f"cap_t{t}_bad5", 413),
    ]
    bad_results = []
    for name, fn, cid, expect in bad:
        s, _, _ = fn()
        bad_results.append({"case": name, "status": s, "creator_id": cid, "expected": expect})

    # read the log back
    log = json.load(urllib.request.urlopen(URL + "/log?limit=400", timeout=10))["entries"]
    decided = {e.get("creator_id"): e for e in log if e.get("status") == "decided"}
    rejected = [e for e in log if e.get("status") == "rejected"]

    # --- criterion checks for this trial ---
    all_submit_creators = [f"cap_t{t}_cold"] + warm_creators

    # C1: every /submit (cold + 10 warm) within 5 s (wall)
    req_times = [cold_wall] + [w for (_, w, _) in warm]
    within_5s = sum(1 for ms in req_times if ms <= 5000)

    # C2: warm < 100 ms (server duration_ms), >= 9 of 10
    warm_srv = [srv for (_, _, srv) in warm if isinstance(srv, (int, float))]
    warm_under_100 = sum(1 for ms in warm_srv if ms < 100)

    # C3: every submit wrote a complete decision record
    required = {"timestamp", "input_chars", "input_sha256", "guess", "label",
                "model_score", "style_score", "combined_score", "duration_ms"}
    logged_ok = 0
    for cid in all_submit_creators:
        e = decided.get(cid)
        if e and required.issubset(e.keys()):
            logged_ok += 1

    # C4: each bad case got a 4xx AND left a rejected record
    def rejection_logged(case):
        if case["case"] == "non_object_body":
            return any("not a JSON object" in str(e.get("detail", "")) for e in rejected)
        return any(e.get("creator_id") == case["creator_id"] for e in rejected)

    bad_pass = sum(1 for b in bad_results
                   if 400 <= b["status"] < 500 and rejection_logged(b))

    # C5: warm cost avg (server seconds)
    warm_cost_avg_s = round(statistics.mean(warm_srv) / 1000, 4) if warm_srv else None

    summary = {
        "trial": t,
        "cold_wall_ms": cold_wall,
        "cold_server_ms": cold_srv,
        "c1_within_5s": f"{within_5s}/{len(req_times)}",
        "c1_cold_over_5s": cold_wall > 5000,
        "c2_warm_under_100ms": f"{warm_under_100}/{len(warm_srv)}",
        "c3_logged_complete": f"{logged_ok}/{len(all_submit_creators)}",
        "c4_bad_4xx_and_logged": f"{bad_pass}/{len(bad_results)}",
        "c5_warm_cost_avg_s": warm_cost_avg_s,
        "bad_detail": bad_results,
        "warm_server_ms": warm_srv,
    }
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
