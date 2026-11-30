# Demo Day (Unit 10) — prep

Nothing is submitted or graded this unit. It's a live four-beat demo (~3 min)
plus peer testing. This is my script and my checklist.

## Before the session — have these open and tested

- [ ] **The system running.** `python app.py` (give it ~10 s — it preloads the
      model at startup now), then a `curl.exe` `/submit` returns JSON.
- [ ] **`criteria.md`** open, so I can *read* beat 2 rather than recall it.
- [ ] **A run log** open — `results/capstone_run_2026-11-30_0152_before.md` and
      the `_0159_after.md` — so beat 3 has the real numbers.
- [ ] **`RUNNING.md`** ready to hand to whoever peer-tests my system.

## The four beats

**1. What I built (~45 s).** Provenance Guard scores a piece of writing
human-vs-AI with three signals, gives a plain-English label, logs every
decision, and lets a writer appeal. For the capstone I added the *operational
layer* around it — structured per-request logging with latency, a measured cost
in seconds of compute, and a reproducible local run path.
*Show it:* `python app.py`, then a `/submit` returning the JSON verdict, then
the matching line in `logs/audit.jsonl`.

**2. What standard I set (~30 s).** I wrote five acceptance criteria before I
ran anything. Two of them:
- *Criterion 1:* every `/submit` returns within **5 seconds**, including the
  first request after startup — **10 of 10**.
- *Criterion 4:* every malformed request returns a **4xx** and a logged
  rejection, never a 500 — **5 of 5**.

**3. What the test found (~60 s) — the miss.** Criterion 1 missed. Across three
fresh starts the first request took about **10 seconds** (10 of 11 within the
bar), while the ten after it averaged ~53 ms. Diagnosis: `detector.py` loaded
the 550 MB model **lazily, inside the first request**, so the first user paid
the whole load. The stage was the model signal; the mechanism was *when* the
one-time load happened — not scoring, not the route.

**4. What I changed (~45 s).** I preloaded the model at **startup** instead.
The first request dropped from **~10,000 ms to ~330 ms** and criterion 1 went to
11/11 — met, with no regression in the other four. The honest trade: the load
didn't vanish, it moved to boot — `python app.py` now takes ~10 s to be ready.
On one long-running local process that's right: the operator waits once, the
writer never does. Still broken: a *restart* now costs that 10 s, so the real
next step is moving the model into a separate always-warm worker.

## Peer testing — when I test someone else's system

Start it from their `RUNNING.md` alone, no asking. If it won't start in five
minutes, *that's the finding* — note where it stopped. Use it ~4 min: the
ordinary thing first, then the thing nobody would do (empty input, something
huge, a question outside what it's for). Write down three things: one that
worked, one that surprised me, one I couldn't figure out. Be specific — "I
pasted 4,000 words and it hung then returned empty" beats "it broke."

## When they test mine

Write down what they say and ask one question. Don't explain why it does that,
don't say I already know. I get the outside view once — take it.
