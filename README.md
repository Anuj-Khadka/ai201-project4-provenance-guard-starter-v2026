# Provenance Guard

> ### 👋 Start here
>
> **New to this repo? Read [RUNNING.md](RUNNING.md) first.**
>
> Once `python test.py` passes, in one terminal:
>
> ```bash
> python app.py
> ```
>
> and in another:
>
> ```bash
> curl -X POST http://127.0.0.1:5000/ping \
>   -H "Content-Type: application/json" \
>   -d '{"message": "hello"}'
> ```
>
> That's a web service. Something sent it text and it sent something back.
> Everything this unit is filling in the middle.
>
> **The rest of this file is your submission.** Fill it in as you go.

---

<!-- ─────────────────────────────────────────────────────────────────────────
     Unit 7 asks for the first five sections. Unit 8 adds the five below.

     Everything is pasted as TEXT. A pasted curl response gets full credit;
     a picture of your terminal gets none.
     ───────────────────────────────────────────────────────────────────────── -->

<!-- ═══════════════════════ UNIT 7 — THE BUILD ═══════════════════════ -->

## Stretch Goals — declared before building

I'm attempting all three stretch extensions. This declaration is committed **before** any stretch code, and the commit history shows it.

1. **Third signal** — `signal3.py::repetition_signal`, a repeated-bigram measure, weighted into `scoring.py::combine_signals` (weight in `config.py`; see *Signals and Scoring*).
2. **`GET /content/<id>`** — returns the full audit trail for one `content_id`.
3. **Verified-human path** — a writer who appeals a decision earns a verified-human credential (`credentials.py`); every later submission from that `creator_id` then carries a `verified_human` badge in the response.

---

## What This Does

<!-- The path a submission takes, from arriving to the label a reader sees.
     Six or seven steps — this is the trace you wrote in Milestone 1. -->


1. A writer's site sends a POST request to `/submit` with a JSON body containing the `text` and a `creator_id`.
2. The handler reads those two fields and checks the text is usable. If the text is missing, empty, or far too long, it rejects the request with a clear error instead of crashing or scoring garbage.
3. Signal one (`detector.model_signal`) scores the text for how *predictable* it is — a 0–1 number where higher means more likely AI.
4. Signal two (`stylometry.style_signal`) scores the text on measurable *style* — sentence-length spread, word variety, and punctuation density.
5. `scoring.combine_signals` merges the two scores into a single confidence number.
6. `scoring.score_to_label` turns that confidence into a plain-English label a reader can understand.
7. The decision is written to the audit log (`logs/audit.jsonl`) with a `content_id`, and the response returns the label plus **both** signal scores (`model_score` and `style_score`) — because the next unit's tools read those two numbers straight off the response to diagnose where a mistake happened.

**If a human is wrongly flagged:** they get a label and confidence like anyone else, but every decision carries a `content_id`. They can POST that id to `/appeal` with their reasoning, which moves the item to `under_review` and records their side in the same log — so a wrong accusation always has a way back.

---

## Signals and Scoring

<!-- For each signal: what property it measures, why that might differ between
     human and AI writing, and WHAT IT CAN'T SEE.

     The blind spot is not optional. If you can't name it you don't understand
     the signal yet — and unit 8's attack set is built out of blind spots. -->


### Signal one — the model signal

**What it measures:** How predictable the text is to a small local language model (gpt2), via *perplexity*. Low perplexity (text the model finds unsurprising) maps to a high AI score.

**Why that might differ between human and AI writing:** A language model writes by repeatedly picking a likely next word, so AI text tends to be text a model finds easy to predict. Human writing wanders more — odd word choices, abrupt turns, the specific over the typical.

**What it can't see:** Predictability is not authorship. It penalizes plain, common-word, short-sentence writing — a second-language writer, a younger writer, anyone writing simply on purpose — scoring them about as machine-like as real machine text. It also reads dense, ornate prose as *human*, because rare words are exactly what the model fails to predict. So the writers it's most likely to accuse are the ones with the least room to argue back.

### Signal two — the style signal

**What it measures:** The measurable shape of the text, independent of meaning — the spread of sentence lengths, the ratio of unique words to total words, and punctuation density.

**Why that might differ between human and AI writing:** AI text often falls into more even, uniform rhythms — similar sentence lengths and vocabulary churn — where human writing varies more unevenly.

**What it can't see:** It can't read. It has no idea what the text *says*, only its shape. Anything that changes shape without changing substance — added typos, sentences broken up, a pasted quotation — moves the score, and all of that is cheap to do on purpose.



### Signal three — repetition (stretch)

**What it measures:** How much phrasing repeats — the share of word *bigrams* that occur more than once (`signal3.py::repetition_signal`). Distinct from signal two's single-word variety.

**Why that might differ between human and AI writing:** Generated prose reuses phrasings more than a person writing freely does.

**What it can't see:** Like signal two it can't read, and on short text it has almost nothing to go on — so it carries the lightest weight.

### The combining rule

**The rule:** A weighted average of the signals, all on the same 0–1 scale (higher = more AI). A weighted average always lands *between* its inputs, so when the signals disagree the score drifts to the middle — into the wide "unsure" band — instead of toward an accusation. That is the whole false-positive strategy: disagreement between two methods is genuine uncertainty, and I resolve uncertainty toward "unsure", never toward "AI".

**The numbers:** model signal **0.50**, style signal **0.35**, repetition signal (stretch) **0.15** — set in `config.py` as `WEIGHT_MODEL_SIGNAL`, `WEIGHT_STYLE_SIGNAL`, `WEIGHT_EXTRA_SIGNAL`. The model signal is trusted most because it reads meaning; the style signal less, because its blind spot (typos, broken sentences) is cheap to game; the repetition signal lightest, because on short text it barely fires. The label then falls out of the thresholds in `config.py`: human ≤ 0.35, AI ≥ 0.65, unsure in between.

**Where it lives:** `scoring.py::combine_signals`

**A case where my two signals split, and what my rule does with it:** An ordinary ChatGPT paragraph scored model **0.886** (reads AI) but style **0.414** (its sentence lengths and vocabulary varied like a person's). The weighted average is **0.61** — which lands in the unsure band, so the service declines to accuse. Exactly the intended behaviour: when the meaning-signal and the shape-signal disagree, the writer gets the benefit of the doubt.



---

## Label Variants

<!-- The exact text of all three labels, as a reader would see them, and the
     score range each covers.

     Write them for someone who has never heard the word "threshold". -->

| Label | Score range | The exact text a reader sees |
|---|---|---|
| high-confidence human | 0.00 – 0.35 | This looks like it was written by a person. |
| unsure | 0.35 – 0.65 | We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way. |
| high-confidence AI | 0.65 – 1.00 | We think this was most likely generated by AI. If you wrote it yourself, you can appeal and a person will take another look. |

**Why I worded the "unsure" one this way:** It had to admit uncertainty without sounding like an accusation, because the person reading it may have written every word themselves. So it says *the system* is unsure, names plainly that the signals point both ways, and makes "no call" the explicit outcome — rather than a soft "maybe AI", which a real writer would read as a quiet accusation.



---

## Sample Run

<!-- One submission and one appeal, pasted as text: the request, the response,
     and the log entries. -->

**A submission** (machine-like text, so it reaches the AI label)

```powershell
curl.exe -X POST http://127.0.0.1:5000/submit -H "Content-Type: application/json" -d "{\"text\": \"The system is good. The system is fast. The system is simple. The system is reliable. The system is effective. The system is efficient. The system is useful.\", \"creator_id\": \"sam\"}"
```

```json
{
  "content_id": "2a596ef6e1c64ea8b0b2db8b89ac8f36",
  "guess": "ai",
  "confidence": 0.9832,
  "label": "We think this was most likely generated by AI. If you wrote it yourself, you can appeal and a person will take another look.",
  "model_score": 0.9664,
  "style_score": 1.0,
  "extra_score": 1.0,
  "verified_human": false
}
```

**An appeal** (the writer says they wrote it — this also earns the verified-human badge)

```powershell
curl.exe -X POST http://127.0.0.1:5000/appeal -H "Content-Type: application/json" -d "{\"content_id\": \"2a596ef6e1c64ea8b0b2db8b89ac8f36\", \"reasoning\": \"I wrote this myself, it is just a plain style.\"}"
```

```json
{
  "content_id": "2a596ef6e1c64ea8b0b2db8b89ac8f36",
  "status": "under_review",
  "verified_human": true,
  "message": "Your appeal has been recorded. A person will review it, and your account now carries a verified-human badge."
}
```

**What the log shows afterwards**

```powershell
curl.exe "http://127.0.0.1:5000/log?limit=2"
```

```json
{
  "count": 2,
  "entries": [
    {
      "timestamp": "2026-11-30T05:14:58+00:00",
      "content_id": "2a596ef6e1c64ea8b0b2db8b89ac8f36",
      "creator_id": "sam",
      "guess": "ai",
      "model_score": 0.9664,
      "style_score": 1.0,
      "combined_score": 0.9832,
      "label": "We think this was most likely generated by AI. If you wrote it yourself, you can appeal and a person will take another look.",
      "status": "decided",
      "extra_score": 1.0,
      "verified_human": false
    },
    {
      "timestamp": "2026-11-30T05:14:58+00:00",
      "content_id": "2a596ef6e1c64ea8b0b2db8b89ac8f36",
      "creator_id": "sam",
      "event": "appeal",
      "status": "under_review",
      "reasoning": "I wrote this myself, it is just a plain style."
    }
  ]
}
```

**A content lookup** (stretch — `GET /content/<id>` returns the full trail above)

```powershell
curl.exe "http://127.0.0.1:5000/content/2a596ef6e1c64ea8b0b2db8b89ac8f36"
```

---

## How I Used AI

**Moment 1 — the signals and the combining rule**

- *What I asked for:* a working signal two (stylometry) and a combining rule, as runnable code.
- *What came back:* the three style measures, a `style_signal` that maps them onto a 0–1 score, and a weighted-average `combine_signals` (0.50 / 0.35 / 0.15) that pushes signal disagreement into the "unsure" band.
- *What I changed:* I set the direction — prioritise avoiding false positives — and verified it by running calibration inputs until all three labels were reachable and an ordinary AI paragraph scored "unsure", not "AI".

**Moment 2 — the acceptance criteria and the stretch**

- *What I asked for:* help turning the five criteria areas into testable targets with defensible numbers, and advice on the stretch.
- *What came back:* five criteria each naming a number and a reason tied to the signals and the cost of a wrong accusation.
- *What I changed:* I kept the false-positive cap tight (≤ 1 in 10) as the anchor the thresholds are built around, and decided to attempt all three stretch features.

<!-- ═══════════════════════ UNIT 8 — THE TEST ═══════════════════════ -->

---

## Rate Limiting

**My limits:** 10 per minute, 200 per day.

**Why those numbers and not others:** A real writer submits their own work a handful of times an hour, so 10/minute and 200/day never get in their way. A script trying to map my thresholds fires hundreds of requests a minute and trips the 10/minute limit almost immediately. The two limits catch different attacks: the per-minute limit stops a burst, and the per-day limit stops a slow drip that deliberately stays under the minute cap.

**What a caller counts as:** per `creator_id`, falling back to the caller's address when there's no `creator_id`. The attack this service fears is one account hammering `/submit` to map the bands, and per-creator counting stops exactly that. The trade: a shared address (a classroom, an office) isn't throttled as one caller, and an attacker who rotates `creator_id`s looks like many callers — which is precisely why the staff attack set gives every row its own `creator_id` and never trips the limit.

**The run of status codes when I pushed past it** (15 submissions from one `creator_id`):

```
200 200 200 200 200 200 200 200 200 200 429 429 429 429 429
```

All five 429s were written to the audit log as `rejected` entries — a rejection that left no trace would be an attack I could never find.

---

## Attack Run — Before

<!-- Every attack with its outcome and a held-or-broke mark.
     `run_attacks.py --label before` produces the table. -->



**Ten audit log entries from the run**

<!-- Choose entries that show the interesting failures, not the ten easiest. -->

```json

```

**The single worst outcome** — the one I'd least want to explain to a writer
whose work got caught by it:



---

## Run Log and Verdicts

<!-- Your five criteria across three trials. `run_eval.py --label before`. -->

| Criterion | Target | Run 1 | Run 2 | Run 3 | Verdict |
|---|---|---|---|---|---|
| 1.  |  |  |  |  |  |
| 2.  |  |  |  |  |  |
| 3.  |  |  |  |  |  |
| 4.  |  |  |  |  |  |
| 5.  |  |  |  |  |  |

**Real output from one trial**, pasted as text, naming the file and function
that produced it:

```json

```

**Diagnoses**

<!-- For each miss AND each broken attack: the stage and the mechanism.

     Your service has five stages: the route, signal one, signal two, the
     combining rule, and the label mapping.

     Not a diagnosis:  "The evasion attacks got through."
     A diagnosis:      "Four evasion inputs got through. All four had typos
                        added to AI-generated text. My second signal measures
                        word variety, and typos raise word variety — so it read
                        them as more human. My combining rule weights that
                        signal at 0.6, so it dragged the whole score down."

     Look for a pattern. Five failures on one signal is one problem, not five. -->



---

## The Improvement

**What I changed:**

**Which diagnosis pointed at it:**

### Attack Run — After

<!-- Same format. `run_attacks.py --label after` -->



**Did it help, and how do I know:**

<!-- Widening the unsure band usually fixes one problem and creates another.
     Reporting that trade honestly is worth full credit. -->



---

## What's Still Broken

<!-- For each attack still getting through and each criterion still missed:
     what you'd do, and why you stopped. -->



**The trade I'd make if this ran for real:**

<!-- Two sentences. Fewer wrong accusations means more AI text getting through.
     Say which way you'd go and WHO PAYS FOR IT. -->



<!-- ═════════════════════════════════════════════════════════════════════

     SUBMISSION CHECKLIST — unit 7

       [ ] criteria.md has five numbered criteria, each naming a target
       [ ] Each has a reason underneath
       [ ] POST /submit returns content_id, guess, confidence, label,
           model_score and style_score
       [ ] Two signals that measure DIFFERENT things, each with a named blind spot
       [ ] Three label variants, all reachable, written out in full
       [ ] POST /appeal changes status and writes to the log
       [ ] Signals and Scoring names scoring.py::combine_signals
       [ ] Sample Run: a submission AND an appeal, as pasted text
       [ ] At least four new commits
       [ ] Repository URL submitted — WRITE IT DOWN

     SUBMISSION CHECKLIST — unit 8

       [ ] Rate limiting on /submit, with your numbers justified
       [ ] The pasted run of status codes showing 429
       [ ] Audit log with all nine fields, recording rejections too
       [ ] The attack set run IN FULL, every input with an outcome
       [ ] Ten audit log entries pasted as text
       [ ] Five criteria across three trials
       [ ] A diagnosis for every miss and every broken attack — stage AND mechanism
       [ ] One improvement, with Attack Run — After
       [ ] What's Still Broken, including the production trade
       [ ] At least four new commits
       [ ] The SAME repository URL as last unit

     Do not delete and recreate this repository.
     ═════════════════════════════════════════════════════════════════════ -->

---

📖 **How to run this project: [RUNNING.md](RUNNING.md)**
