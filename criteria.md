# Acceptance criteria — Provenance Guard

Five criteria that say what "working" means for this service, written in unit 7
**before** you built it.

**All five are yours.** None are given.

An acceptance criterion names a number or something plainly observable. *"The
detector is accurate"* is an opinion — and perfect AI detection isn't possible
anyway, so it's an opinion about something nobody can deliver. *"Of 10 pieces I
wrote myself, at most 1 is labelled high-confidence AI"* is a criterion.

Under each, write a sentence or two on **why that target**. *"I allow at most 1
false positive in 10 because on a writing site a wrong accusation costs more
than a missed detection"* is a real answer.

> Missing your own targets next unit costs you nothing. Setting a target so
> easy you can't miss it does.

---

## Pick numbers you can defend

**Cover at least three of these five areas.** They're prompts, not a form.

| Area | A question it could answer |
|---|---|
| False positives | How often may a human's writing get called AI? |
| Score spread | How far apart should clearly-AI and clearly-human text score? |
| Label coverage | Is every one of your three labels actually reachable? |
| The appeal path | Does an appeal always change status and always get recorded? |
| Bad input | What happens when `text` is missing, empty, or enormous? |

Two things worth knowing before you pick numbers:

- **The expensive mistake is one-sided.** Missing some AI text costs the site a
  little. Accusing a real writer costs that person a lot. A criterion that
  treats both errors as equally bad is describing a system nobody would ship.
- **Unit 8 tests across three trials, and the target has to hold across all
  three.** Your first signal runs a model, so identical input can score
  differently twice. A target of "at most 1 in 10" against trials of 2, 1, 2 is
  a **miss**.

---
## 1. False positives

Of 10 pieces I wrote entirely myself, at most **1** is labelled `high-confidence AI`.

**Why this target:**

On a writing site the expensive mistake is one-sided: wrongly accusing a real author costs that person far more than letting some AI text slip through. Signal one scores on predictability, not authorship, so it is structurally biased against plain, common-word, second-language, or younger writers — the people least able to argue back. Capping false positives at 1 in 10 forces my thresholds to protect those writers first.



---

## 2. Score spread

Across my calibration inputs, clearly-AI text scores at least **0.3** higher on the combined 0–1 confidence than clearly-human text.

**Why this target:**

If the two ends don't separate, the "unsure" middle is meaningless and the whole score is theatre. I set the gap at 0.3 rather than something wider because signal one runs a stochastic model and, by its own blind spot, plain human writing can score deceptively high — promising a gap I can't hold across three trials would be dishonest.



---

## 3. Label coverage

Across my calibration inputs, each of the three labels (`high-confidence human`, `unsure`, `high-confidence AI`) is produced at least **once**.

**Why this target:**

A label that never fires is a gap in my score ranges masquerading as working code. Proving all three are reachable shows my `score_to_label` ranges actually cover 0–1 with no dead band — exactly the hole `scoring.label_ranges()` exists to catch.



---

## 4. The appeal path

Every appeal submitted against a valid `content_id` flips that item's status to `under_review` and writes an appeal entry to the audit log — in **5 of 5** attempts.

**Why this target:**

The appeal is the only recourse a wrongly-flagged human has, so it must be reliable, not best-effort. It touches no model, so there is no excuse for flakiness — 5 of 5 is the honest bar. A single silent failure (a typo'd id that looks like a dead endpoint) is exactly the failure mode the brief warns eats an hour.



---

## 5. Bad input

Submitting missing, empty, or oversized `text` returns a clear 4xx error with a message — never a 500 or an unhandled crash — for all **3** bad-input cases.

**Why this target:**

A crash on malformed input is one of the most common real failures there is, and Unit 8's attack set pokes exactly here. Failing with a clear 4xx keeps a bad request from looking like a broken service, and forces me to decide the route's input contract now rather than discovering it mid-attack.



---

<!-- ─────────────────────────────────────────────────────────────────────────
     UNIT 8 — read this before you change anything above.

     If a criterion turns out to be BROKEN rather than merely unmet, you can
     revise it, and that earns credit. But never delete or edit the original
     line. Add the revision underneath, like this:

         ## 2. Uncertain cases land in the unsure band

         The system handles uncertain cases well.

         **Why this target:** ...

         > **Revised in unit 8:** Text I judged borderline scores between
         > 0.4 and 0.6 in at least 4 of 5 cases.
         >
         > **Why revised:** "well" gave me nothing to check. I couldn't
         > reach a verdict from it at all.

     That's a revision because the criterion couldn't be MEASURED.

     Lowering a target because you missed it is not a revision, and it costs
     you the point:

         ✗ "At most 1 of 10 of my own pieces flagged as AI" → "at most 3
            of 10", because 1 of 10 turned out to be hard.

     A number you missed stays where it is, gets diagnosed, and gets a fix
     attempted. That's where the points are.
     ───────────────────────────────────────────────────────────────────────── -->

---

# Capstone criteria (Unit 9)

Five criteria for the capstone extension — the **operational layer** (run path,
structured instrumentation, and the cost/latency numbers) added to Provenance
Guard. Written before any capstone results were produced. All five are about the
extension, not the detector that already worked; criterion 4 is about the bad
path.

## 1. Cold-start response time

Every `/submit` returns within **5 seconds**, including the first request after
the service starts — **10 of 10** requests in a fresh-start session.

**Why this target:** A writer who waits more than about five seconds for a
verdict assumes the thing is broken. I count *any* request, not just warm ones,
because the person who hits a just-started service is a real user and a
ten-second wait is a real failure to them — not an excuse I get to wave away.
Measuring warm-only would hide exactly the cost this criterion exists to catch.

## 2. Warm latency

Once the model is resident, `/submit` returns in under **100 ms** end-to-end
(the server's own `duration_ms`) in at least **9 of 10** warm requests.

**Why this target:** This isolates the steady-state cost from the one-time
load. 100 ms is the ceiling for a verdict that feels instant to a person; I
allow 1 in 10 over it because the detector runs a model and timing wobbles, and
promising 10 of 10 on a stochastic path would be dishonest.

## 3. Logging completeness

Every run writes exactly one record to `logs/audit.jsonl` carrying all the
fields it is supposed to — timestamp, input fingerprint, output, and
`duration_ms` — for **10 of 10** submissions, and every failed request leaves a
`rejected` record too.

**Why this target:** Observability is the whole point of this extension — a run
that isn't logged is one I can't diagnose later, and the test half of this unit
depends on the log being complete. 10 of 10 is the honest bar because logging
touches no model and has no excuse to be flaky.

## 4. Bad input never crashes (the bad path)

Every malformed request returns a **4xx** and leaves a logged `rejected` record
— never a 500, never a silent drop — for **5 of 5** bad inputs: empty text, a
non-object body, oversized text, null text, and a missing text field.

**Why this target:** A crash on malformed input is the most common real failure
there is, and it's where an attacker looks first. Pairing the 4xx with a logged
rejection tests the extension specifically — the capstone added failure
logging, and a rejection that leaves no trace is an attack I'd never find. 5 of
5, because there's no model in this path to blame for a miss.

## 5. Cost per run

Warm cost per run stays under **0.1 seconds of compute**, averaged over **10**
runs.

**Why this target:** The cost unit is compute seconds — the model is local, so
there's no API bill and "cheap" means "fast." Under 0.1 s keeps a hundred runs
a day to well under ten seconds of CPU, the headroom that makes Path B viable on
one machine. I average rather than cap each run because one scheduling hiccup
shouldn't fail a cost criterion that's really about the typical run.
