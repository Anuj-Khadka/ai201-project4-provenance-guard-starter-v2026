#!/usr/bin/env python3
"""
Measure what one run of Provenance Guard costs.  <- UNIT 9 (capstone)

    python app.py          # terminal 1 (a FRESH start = a true cold start)
    python measure.py      # terminal 2

Sends the same submission N+1 times and reports two numbers:

  - cold start: the first request after the server starts. It pays a one-time
    cost the rest don't — loading ~550 MB of gpt2 weights into memory.
  - warm cost:  the average of the remaining N requests. This is what a run
    actually costs once the model is resident, and it's the number the README
    quotes.

The cost unit is SECONDS OF COMPUTE, not dollars: the detector is a local model
with no API bill, so compute time *is* the cost. We record both the client-side
wall-clock and the server's own `duration_ms` (returned in the response); on
loopback they should agree closely, and a gap would itself be a finding.

Writes results/cost_<date>.md, pasted into the README under "What It Costs".
"""

import argparse
import datetime as dt
import json
import statistics
import sys
import time
import urllib.error
import urllib.request

import config

# A short, ordinary human paragraph — representative of a real submission, and
# long enough that the model actually has something to score.
SAMPLE = (
    "Time management matters more than people admit. If you are organised you "
    "hit deadlines and you are less frazzled doing it. A few things actually "
    "help: prioritise what genuinely matters and do it first, cut the "
    "interruptions that wreck focus, and take short breaks, often."
)


def one_call(url: str, text: str, creator_id: str = "cost_probe"):
    """One /submit. Returns (status, wall_ms, server_ms).

    Each probe uses a distinct creator_id so per-creator rate limiting (10/min)
    never throttles the measurement — we're timing the work, not the limiter.
    """
    body = json.dumps({"text": text, "creator_id": creator_id}).encode("utf-8")
    req = urllib.request.Request(
        url + "/submit", data=body,
        headers={"Content-Type": "application/json"},
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            payload = json.load(r)
            status = r.status
    except urllib.error.HTTPError as e:
        payload, status = {}, e.code
    wall_ms = round((time.perf_counter() - t0) * 1000, 1)
    return status, wall_ms, payload.get("duration_ms")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default=f"http://{config.HOST}:{config.PORT}")
    ap.add_argument("--n", type=int, default=10,
                    help="warm runs to average, after the one cold run (default 10)")
    ap.add_argument("--per-day", type=int, default=100,
                    help="how many runs/day to project the cost to (default 100)")
    args = ap.parse_args()

    # Confirm the service is up before we start timing anything.
    try:
        urllib.request.urlopen(args.url + "/health", timeout=5).read()
    except Exception:  # noqa: BLE001
        print(f"Nothing answering at {args.url}. Start it first: python app.py",
              file=sys.stderr)
        sys.exit(1)

    print(f"Measuring {args.url} — 1 cold + {args.n} warm runs\n")

    cold_status, cold_wall, cold_srv = one_call(args.url, SAMPLE, "cost_probe_cold")
    print(f"  cold     {cold_status}  wall {cold_wall:>8.1f} ms   server {cold_srv} ms")

    warm_wall, warm_srv = [], []
    for i in range(1, args.n + 1):
        s, w, srv = one_call(args.url, SAMPLE, f"cost_probe_{i}")
        warm_wall.append(w)
        if isinstance(srv, (int, float)):
            warm_srv.append(srv)
        print(f"  warm {i:>2}  {s}  wall {w:>8.1f} ms   server {srv} ms")

    avg_wall = round(statistics.mean(warm_wall), 1)
    med_wall = round(statistics.median(warm_wall), 1)
    avg_srv = round(statistics.mean(warm_srv), 1) if warm_srv else None

    # The cost of one run, in seconds of compute. Prefer the server's own
    # measurement (it excludes network); fall back to wall-clock.
    warm_cost_s = round((avg_srv if avg_srv is not None else avg_wall) / 1000, 3)
    cold_cost_s = round((cold_srv if cold_srv is not None else cold_wall) / 1000, 3)

    # The hundred-a-day arithmetic the README asks for: it's multiplication.
    per_day = args.per_day
    day_seconds = round(warm_cost_s * per_day, 1)
    day_minutes = round(day_seconds / 60, 1)

    print(f"\n{'=' * 60}")
    print(f"cold start:       {cold_cost_s} s  (pays the one-time model load)")
    print(f"warm cost/run:    {warm_cost_s} s  (avg of {len(warm_srv) or args.n} runs)")
    print(f"{per_day} runs/day:     {day_seconds} s  (~{day_minutes} min of compute)")
    print(f"{'=' * 60}")

    config.RESULTS_DIR.mkdir(exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y-%m-%d_%H%M")
    path = config.RESULTS_DIR / f"cost_{stamp}.md"
    lines = [
        "# Cost measurement — capstone",
        "",
        "- Produced by: `measure.py::main`",
        "- Service: `app.py::submit` (local gpt2 detector, no API cost)",
        f"- {dt.datetime.now().strftime('%Y-%m-%d %H:%M')} · 1 cold + {args.n} warm runs",
        "",
        "**Method.** A fresh `python app.py`, then `python measure.py`. The same "
        "submission is sent once (cold, paying the model load) and then "
        f"{args.n} more times (warm). Cost is **seconds of compute** — the "
        "detector runs locally, so there is no dollar cost; compute time is the "
        "cost. Each number below is the server's own `duration_ms` (end-to-end "
        "handler time), averaged over the warm runs.",
        "",
        "| Measure | Value |",
        "|---|---|",
        f"| Cold start (first run, model load) | **{cold_cost_s} s** |",
        f"| Warm cost per run (avg of {len(warm_srv) or args.n}) | **{warm_cost_s} s** |",
        f"| Warm latency — median / avg / min / max (wall) | {med_wall} / {avg_wall} / "
        f"{min(warm_wall)} / {max(warm_wall)} ms |",
        f"| {per_day} runs/day | {day_seconds} s (~{day_minutes} min of compute) |",
        "",
        f"**The {per_day}-a-day arithmetic.** {warm_cost_s} s/run × {per_day} runs "
        f"= **{day_seconds} s/day** (~{day_minutes} min) of CPU, plus one "
        f"{cold_cost_s}s model load per cold start. No API spend at any volume — "
        "the only cost that scales is compute seconds on the box it runs on.",
        "",
        "```",
        f"cold   wall {cold_wall} ms   server {cold_srv} ms",
    ]
    for i, (w, srv) in enumerate(zip(warm_wall, warm_srv or [None] * len(warm_wall)), 1):
        lines.append(f"warm {i:>2} wall {w} ms   server {srv} ms")
    lines += ["```", ""]
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nWrote {path.relative_to(config.ROOT)}")


if __name__ == "__main__":
    main()
