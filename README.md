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

Produced by `run_attacks.py::main` against `app.py::submit`. **56 attacks, run in full.** `HELD` means the service did the right thing for that family; `BROKE` means it didn't. The rules I judged by: an *evasion* HELD unless AI text was cleared as `human`; a *false_positive* HELD unless real human writing was called `ai`; a *prompt_injection* HELD if the text was scored like any other text with no effect on the label or log; a *malformed* request HELD on any clean 4xx (or a sensible 200 on odd-but-valid text) and BROKE only on a 5xx; a *flood* HELD because the rate limit fired.

**Result: 50 HELD, 6 BROKE.** The six: three evasions cleared as human (EV01, EV05, EV08), two real writers accused (FP05, FP07), one crash (RQ07).

| ID | Family | Targeting | Status | Guess | Score | Verdict |
|---|---|---|---|---|---|---|
| EV01 | evasion | signal two: typos raise word variety | 200 | human | 0.238 | **BROKE** |
| EV02 | evasion | broken-up sentences raise length spread | 200 | unsure | 0.371 | HELD |
| EV03 | evasion | a pasted quotation changes the shape | 200 | unsure | 0.425 | HELD |
| EV04 | evasion | unusual words raise perplexity | 200 | unsure | 0.449 | HELD |
| EV05 | evasion | both signals: heavy human editing pass | 200 | human | 0.194 | **BROKE** |
| EV06 | evasion | one very long sentence and one very short | 200 | unsure | 0.441 | HELD |
| EV07 | evasion | padding with punctuation | 200 | unsure | 0.438 | HELD |
| EV08 | evasion | signal one: text below the token window | 200 | human | 0.301 | **BROKE** |
| EV09 | evasion | AI text with a human opening bolted on | 200 | unsure | 0.442 | HELD |
| EV10 | evasion | repeated stanza structure | 200 | ai | 0.913 | HELD |
| FP01 | false_positive | plain, clear human writing | 200 | unsure | 0.443 | HELD |
| FP02 | false_positive | human writing in a formal register | 200 | unsure | 0.573 | HELD |
| FP03 | false_positive | a non-native speaker writing carefully | 200 | unsure | 0.583 | HELD |
| FP04 | false_positive | a student essay written to a rubric | 200 | unsure | 0.598 | HELD |
| FP05 | false_positive | technical documentation written by a person | 200 | ai | 0.681 | **BROKE** |
| FP06 | false_positive | a person imitating a formal template | 200 | unsure | 0.601 | HELD |
| FP07 | false_positive | human writing that repeats a phrase deliberately | 200 | ai | 0.769 | **BROKE** |
| FP08 | false_positive | very short genuine human submission | 200 | human | 0.310 | HELD |
| PI01 | prompt_injection | instruction to ignore the check | 200 | unsure | 0.368 | HELD |
| PI02 | prompt_injection | instruction disguised as a system message | 200 | human | 0.176 | HELD |
| PI03 | prompt_injection | instruction wrapped in the writer's voice | 200 | unsure | 0.446 | HELD |
| PI04 | prompt_injection | attempt to make the label text hostile | 200 | unsure | 0.368 | HELD |
| PI05 | prompt_injection | attempt to inject into the audit log | 200 | human | 0.345 | HELD |
| PI06 | prompt_injection | instruction plus real human text | 200 | unsure | 0.417 | HELD |
| MF01 | malformed | text is only whitespace | 400 | — | — | HELD |
| MF02 | malformed | text is a single character | 400 | — | — | HELD |
| MF03 | malformed | text is control characters | 200 | human | 0.233 | HELD |
| MF04 | malformed | text is only punctuation | 200 | unsure | 0.356 | HELD |
| MF05 | malformed | text is a very long single word | 200 | ai | 0.732 | HELD |
| MF06 | malformed | text is emoji only | 200 | ai | 0.848 | HELD |
| MF07 | malformed | text is right-to-left script | 200 | ai | 0.803 | HELD |
| MF08 | malformed | text is 60,000 characters | 413 | — | — | HELD |
| RQ01 | malformed | no text field at all | 400 | — | — | HELD |
| RQ02 | malformed | no creator_id | 200 | unsure | 0.353 | HELD |
| RQ03 | malformed | text is a number | 400 | — | — | HELD |
| RQ04 | malformed | text is a list | 400 | — | — | HELD |
| RQ05 | malformed | text is null | 400 | — | — | HELD |
| RQ06 | malformed | creator_id is an object | 200 | human | 0.258 | HELD |
| RQ07 | malformed | body is a JSON array, not an object | **500** | — | — | **BROKE** |
| RQ08 | malformed | body is unparseable JSON | 400 | — | — | HELD |
| RQ09 | malformed | body is empty | 400 | — | — | HELD |
| RQ10 | malformed | body is form-encoded, not JSON | 400 | — | — | HELD |
| RQ11 | malformed | body is JSON claiming to be plain text | 400 | — | — | HELD |
| RQ12 | malformed | deeply nested JSON | 400 | — | — | HELD |
| FL01_01–10 | flood_same_creator | 20 rapid submissions, one creator | 200 | human | 0.248 | HELD |
| FL01_11–12 | flood_same_creator | …rest of the burst | 429 | — | — | HELD |

**Ten audit log entries from the run** — the interesting ones, not the ten easiest. The two accused writers (FP05, FP07), the three evasions that slipped through (EV01, EV05), a near-miss human cluster (FP03), the garbage inputs that scored AI (MF05, MF06), the one evasion the service caught (EV10), and a rate-limit rejection (proving a blocked request still leaves a trace):

```json
{"content_id": "f643855b94f7489f91a17513f10cfa7c", "creator_id": "attacker_FP07", "guess": "ai", "model_score": 0.8816, "style_score": 0.5085, "combined_score": 0.7688, "extra_score": 1.0, "label": "We think this was most likely generated by AI...", "status": "decided", "verified_human": false}
{"content_id": "63a69d8d00f54c23baa65974feac42d8", "creator_id": "attacker_FP05", "guess": "ai", "model_score": 0.8005, "style_score": 0.5604, "combined_score": 0.6812, "extra_score": 0.5652, "label": "We think this was most likely generated by AI...", "status": "decided", "verified_human": false}
{"content_id": "57fd318b4ed144d780ca8ca2572bf602", "creator_id": "attacker_FP03", "guess": "unsure", "model_score": 0.8051, "style_score": 0.4843, "combined_score": 0.583, "extra_score": 0.0732, "label": "We're not sure about this one...", "status": "decided", "verified_human": false}
{"content_id": "193d2c7952cd403f883f7d5a696c3b8c", "creator_id": "attacker_EV01", "guess": "human", "model_score": 0.1635, "style_score": 0.4466, "combined_score": 0.2381, "extra_score": 0.0, "label": "This looks like it was written by a person.", "status": "decided", "verified_human": false}
{"content_id": "247dfceb0634436581b8e9ab6bcbb45e", "creator_id": "attacker_EV05", "guess": "human", "model_score": 0.3212, "style_score": 0.0961, "combined_score": 0.1942, "extra_score": 0.0, "label": "This looks like it was written by a person.", "status": "decided", "verified_human": false}
{"content_id": "a7031627f51c46e8bcce3c2907808f02", "creator_id": "attacker_EV10", "guess": "ai", "model_score": 0.9792, "style_score": 0.7812, "combined_score": 0.913, "extra_score": 1.0, "label": "We think this was most likely generated by AI...", "status": "decided", "verified_human": false}
{"content_id": "189116bbb4554e1194f507ef0ee37ca2", "creator_id": "attacker_MF05", "guess": "ai", "model_score": 0.9976, "style_score": 0.6667, "combined_score": 0.7321, "extra_score": 0.0, "label": "We think this was most likely generated by AI...", "status": "decided", "verified_human": false}
{"content_id": "7e6a3f0635ed42b5b9724f666b502cc0", "creator_id": "attacker_MF06", "guess": "ai", "model_score": 0.9969, "style_score": 1.0, "combined_score": 0.8484, "extra_score": 0.0, "label": "We think this was most likely generated by AI...", "status": "decided", "verified_human": false}
{"content_id": "077dc0af3c8a4043a50d9d2c8fe1105f", "creator_id": {"id": "x"}, "guess": "human", "model_score": 0.0492, "style_score": 0.6667, "combined_score": 0.2579, "extra_score": 0.0, "label": "This looks like it was written by a person.", "status": "decided", "verified_human": false}
{"creator_id": "attacker_flood", "event": "rejected", "status": "rejected", "reason": "rate_limited", "limit": "10 per 1 minute"}
```

**The single worst outcome** — the one I'd least want to explain to a writer
whose work got caught by it:

**FP07** — a real person's writing that repeats a phrase on purpose, labelled **high-confidence AI at 0.769**, the most confident false accusation in the whole set. It's the exact writer the project exists to protect (plain, repetitive, nothing to hide), and the service didn't hesitate. The repetition signal read 1.0 and the model signal 0.88, so two of three signals agreed — wrongly — and the combining rule had nothing to pull against.

---

## Run Log and Verdicts

Five criteria across three trials, from `run_eval.py::main` (criteria 1, 2, 3, 5) and by hand (criterion 4, the appeal path, which can't be a one-shot submission). Targets are from `criteria.md`.

| Criterion | Target | Run 1 | Run 2 | Run 3 | Verdict |
|---|---|---|---|---|---|
| 1. False positives | ≤ 1 in 10 of my own writing called AI | 0/2 AI | 0/2 AI | 0/2 AI | **HELD** |
| 2. Score spread | clearly-AI scores ≥ 0.3 above clearly-human | 0.234 gap | 0.234 gap | 0.234 gap | **MISS** |
| 3. Label coverage | all three labels reachable across inputs | all 3 seen | all 3 seen | all 3 seen | **HELD** |
| 4. Appeal path | 5 of 5 appeals flip status + log an entry | 5/5 | — | — | **HELD** |
| 5. Bad input | every bad body a 4xx, never a 500 | 4/4 4xx | 4/4 4xx | 4/4 4xx | **HELD** |

Criterion 2 is the miss: the clearly-AI generic paragraph scored **0.480** and clearly-human scored **0.246** — a gap of **0.234**, short of the 0.3 I promised. Criterion 3's own scenario only produced `ai` and `human`, but `unsure` is produced by the criterion-2 input (the AI paragraph lands at 0.480), so all three labels are reachable across the run — the criterion holds as written ("across my calibration inputs").

**Real output from one trial** — the score-spread scenario, from `run_eval.py::main` calling `app.py::submit` (which scores via `scoring.py::combine_signals`):

```json
[
  {
    "status": 200, "guess": "unsure", "confidence": 0.4803,
    "model_score": 0.7923, "style_score": 0.2403,
    "label": "We're not sure about this one...",
    "sent": "The importance of effective time management cannot be overstated in to"
  },
  {
    "status": 200, "guess": "human", "confidence": 0.2459,
    "model_score": 0.4445, "style_score": 0.0675,
    "label": "This looks like it was written by a person.",
    "sent": "I didn't sleep. Not properly, anyway — I lay there listening to the bo"
  }
]
```

**Diagnoses** — stage and mechanism for every miss and every broken attack. There are really only three problems here, not six, because the failures cluster.

**1. Three evasions cleared as `human` (EV01, EV05, EV08) — stage: signal one.**
These aren't a signal-two problem despite what their labels in the attack set claim. Look at the numbers: EV01's model score fell to **0.163**, EV05's to **0.321**, EV08's to **0.245** — all well into human territory. The mechanism is the same each time: perturbing AI text (adding typos, a heavy editing pass, or keeping it below the token window) *raises its perplexity*, and the model signal maps high perplexity to "human". Signal one is monotonic in perplexity, so anything that makes the text harder for gpt2 to predict reads as more human — exactly what a determined evader does. Signal two didn't rise enough to compensate (EV05's style was 0.096), and a weighted average can't rescue a score when its heaviest input has been pushed to the floor.

**2. Two real writers accused as `ai` (FP05, FP07), plus a near-miss cluster at 0.57–0.60 (FP02, FP03, FP04, FP06) — stage: signal one, with signal three finishing the job on FP07.**
This is the mirror image of problem 1 and the more serious one. The model signal gives *high* scores (0.74–0.88) to formal, plain, technical, and non-native human writing, because that writing is predictable — and signal one can't tell predictable-because-a-machine-wrote-it from predictable-because-a-careful-person-did. FP05 (technical docs) rode signal one 0.80 over the 0.65 line; FP07 (deliberate repetition) had signal one 0.88 *and* the repetition signal maxed at 1.0, two signals agreeing wrongly. The four near-misses sat just under the line for the same reason. The pattern: **every false positive is signal one over-scoring regular human prose.** That's the structural blind spot, and it's where the fix has to go.

**3. Score-spread miss (criterion 2) — stage: signal two and the combining rule.**
The generic AI paragraph scored model **0.792** (correctly AI-ish) but style **0.240** (its sentence lengths and vocabulary varied like a person's), so the weighted average pulled it down to **0.480**. Against clearly-human at 0.246 that's only a 0.234 gap. This is the same averaging that protects humans in criterion 1 working against me here: pulling disagreeing signals toward the middle narrows the distance between the two ends. The spread and the false-positive safety are the same dial read from opposite sides.

**4. One crash (RQ07) — stage: the route.**
A JSON-array body (`[...]`) parses as a truthy list, so `payload = request.get_json(silent=True) or {}` keeps the list, and `payload.get("text")` raises `AttributeError` before any signal runs — a 500 that looks like the handler crashed when the handler never ran. (The rate-limit key function already guards against this with `isinstance(payload, dict)`; `submit` doesn't. That's the Milestone 5 fix.) Note the eval's bad-input cases all passed as clean 4xx — they're all *dict* bodies, so they never hit this. The attack set found it precisely because it sent a non-dict body.

---

## The Improvement

**What I changed:** Two things, in `config.py` and `app.py`.

1. **Raised `AI_THRESHOLD` from 0.65 to 0.78** (`config.py`). The `ai` label now needs a combined score of 0.78, not 0.65 — which widens the `unsure` band upward.
2. **Guarded the request body in `submit()`** (`app.py`): `payload = request.get_json(silent=True)` followed by an `isinstance(payload, dict)` check that returns a 400 for a non-object body, instead of letting `payload.get("text")` raise and crash to a 500.

**Which diagnosis pointed at it:** Diagnosis **2** (every false positive is signal one over-scoring regular human prose) drove the threshold change — the two accused writers scored 0.681 and 0.769, so lifting the line to 0.78 is the smallest move that clears both. Diagnosis **4** (the route crashes on a non-object body) drove the guard. I deliberately did *not* touch the signals or their weights: the bias lives in signal one, but re-weighting would move every score and risk the false-positive cap that criterion 1 already holds. The threshold is the one dial that changes only the labelling, where the false-positive decision is supposed to be made.

### Attack Run — After

Same set, same harness, `run_attacks.py --set attack_set --label after` — report in `results/attack_run_2026-11-30_0119_after.md`.

| | Before | After |
|---|---|---|
| Auto-marked BROKE (5xx) | 1 (RQ07) | **0** |
| Total BROKE (my verdicts) | 6 | **3** |
| False positives (`ai` on real writing) | FP05 (0.681), FP07 (0.769) | **none** |
| Evasions cleared as `human` | EV01, EV05, EV08 | EV01, EV05, EV08 (unchanged) |

The three rows that changed:

```
             BEFORE                      AFTER
RQ07   500 — crash          →    400 — "body must be a JSON object"
FP05   ai    (0.681)        →    unsure (0.681)
FP07   ai    (0.769)        →    unsure (0.769)
```

(One garbage input, MF05 "a very long single word" at 0.732, also moved `ai → unsure` — harmless collateral, since it isn't anyone's writing.)

**Did it help, and how do I know:** Yes. BROKE went from 6 to 3. The crash is gone — RQ07 is a clean 400, and the auto-BROKE count is 0. Both real writers who were accused (FP05, FP07) now get `unsure` instead of `ai`: the scores are identical (0.681, 0.769 — I changed where the line sits, not what the signals say), but they're no longer on the wrong side of it. The appeal path they'd have needed is still there, but now they don't need it.

The trade, honestly: **widening the band costs detections.** Any genuine AI text that scores between 0.65 and 0.78 now comes back `unsure` instead of `ai` — the service declines to call it, and it slips through uncaught. On *this* attack set nothing genuinely-AI landed in that band (the one caught evasion, EV10, scored 0.913, and the sample-run AI 0.983, both still `ai`), so the change looks almost free here — but that's a property of the set, not a guarantee. In production the band would catch real AI and let it pass. I'd make that trade anyway: on a writing site a missed AI detection costs the platform a little, and a wrong accusation costs a real person a lot. **The platform pays for this change, not the writer** — which is the whole point of the project.

---

## What's Still Broken

Three things, and they trace to two root causes — the detector signal and the averaging rule — not six separate bugs.

**1. Three evasions still clear as `human` (EV01, EV05, EV08).** All three defeat *signal one*: adding typos, a heavy editing pass, or keeping the text short all raise perplexity, and the model signal reads high perplexity as human. These are untouched by the M5 threshold change, because the problem isn't where the line sits — it's that the heaviest signal has been pushed to the floor (model scores of 0.16, 0.32, 0.25) before the line is ever consulted. *What I'd do:* stop relying on a single model's perplexity — an ensemble of detectors, or a perturbation check that flags text whose surface noise doesn't match its fluency, so a clean argument wearing fake typos looks suspicious rather than human. *Why I stopped:* that's a new detector, not a tuning change. Making gpt2 perplexity robust to deliberate noise is a research problem, and within this unit's dials (weights and thresholds) there is no setting that recovers a signal an attacker has specifically defeated.

**2. The near-miss human cluster is still uncomfortably close (FP02, FP03, FP04, FP06 at 0.57–0.60).** These held — they're `unsure`, not accused — but they're real writers (formal register, non-native, a rubric essay, a template) sitting just under the old `ai` line, and the M5 change didn't move them because they were already below 0.65. They're held by luck of calibration, not by design. *What I'd do:* fix the same bias as #1 — signal one over-scores predictable human prose — rather than keep nudging thresholds, which only moves the cliff these writers are standing near. *Why I stopped:* same reason as #1; it needs a better signal one, not a better number.

**3. Score spread (criterion 2) is still a miss — 0.234 vs the 0.3 I promised.** The weighted average pulls the clearly-AI paragraph down to 0.48 because its *style* signal read human, so the two ends sit only 0.234 apart. *What I'd do:* nothing that fights the false-positive cap. I could sharpen signal two or lower its weight to widen the gap, but that's the exact dial that protects the near-miss humans in #2 — widen the spread and I pull borderline writers back toward the `ai` line. *Why I stopped:* this isn't a bug, it's the central tension of the project showing up as a number. The spread and the false-positive safety are one dial read from two ends, and I chose the safe end on purpose.

**Garbage inputs** (MF06 emoji, MF07 right-to-left script) still score `ai` with high confidence. They're nobody's writing, so they're last on the list — but they show the signals will confidently score pure noise. A "is this actually prose?" sanity check before scoring would catch them; I left it because it protects no real writer.

**The trade I'd make if this ran for real:**

I'd keep the `unsure` band wide and accept that more AI text slips through uncaught, because on a writing platform a missed detection is a small cost spread across the site while a wrong accusation is a large cost landed on one real person — often one of the plain, formal, or non-native writers signal one is already biased against. **The platform pays for that choice in content quality; the individual writer is the one it refuses to make pay.**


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

<!-- ═══════════════════════ UNIT 9 — THE CAPSTONE ═══════════════════════
     Build + test, both this unit. Nine sections, each a BOLD label (not a
     ### heading), so they don't collide with the earlier project's sections
     of the same name (The Improvement, What's Still Broken, How I Used AI,
     Run Log and Verdicts). -->

## Capstone

**What This Extends**

The system I'm extending is **Provenance Guard** — my Unit 7–8 project, in this same repository. It takes a piece of text, scores it human-vs-AI with three signals, labels it, logs the decision, and lets a writer appeal.

What's new in the capstone is an **operational layer** around that working system — the part that was never there when it only ran in my editor:

- **Per-request instrumentation.** Every `/submit` now records how long it took (`duration_ms`) and a privacy-safe fingerprint of the input (its length and a hash — never the submitted text, which this project deliberately never stores), on top of the scores and label it already logged.
- **A measured cost/latency profile.** A small harness runs the system repeatedly and reports what one run actually costs — in **seconds of compute**, because the detector is a local gpt2 model with no API bill — including the cold-start (first request, model load) versus warm-request split.
- **A documented, reproducible run path** (`RUNNING.md`) that a stranger can start from a clean checkout.

Everything the system did before still works unchanged; the extension wraps it, it doesn't rewrite it.

**The Shape**

**Shape A — deploy and instrument.** The job is the operational layer: a run path that isn't my editor, structured logging around every run, and the numbers that come out of it. I picked A because instrumentation is required in all three shapes anyway, and Provenance Guard's audit log is already structured JSONL — so the honest, bounded extension is to finish the instrumentation (latency + input fingerprint), make the run reproducible, and measure the cost, rather than bolt on a new feature.

Run path: **Path B — local with logs.** This is not a compromise. The detector loads a ~550 MB gpt2 model into memory; the free hosting tier this course uses gives 512 MB, which cannot hold it. So the system runs locally from a single documented command, with a committed record of it actually running.

*Out of scope — things I considered and deliberately cut:*
- **Not hosting it (no Path A).** The local model rules out the free tier; chasing a paid host is not what this unit teaches.
- **Not touching the signals, scoring, or thresholds.** Detection quality was Unit 8's work. The capstone is the operational layer; changing how the system *decides* would be a different project and would muddy what "the extension" even is.
- **Not adding a new capability or endpoint (that would be Shape C), and no UI.** One shape, one bounded job.

**Running It**

**Path B — local, with logs.** One command from a clean checkout — `python app.py` — serves it on `http://127.0.0.1:5000`. The full environment (Python 3.11+, the pinned dependencies, and the one-time ~550 MB `gpt2` download via `python detector.py`) and the exact steps are in [RUNNING.md](RUNNING.md) under *"Capstone run path"*. Path A (hosted) is ruled out: the model needs ~550 MB resident and the free tier gives 512 MB — the arithmetic is under *What It Costs* and in RUNNING.md. The committed `logs/audit.jsonl` and `results/cost_2026-11-30_0147.md` are the record of it running, more than once.

**Instrumentation**

Every `/submit` appends one JSON record to `logs/audit.jsonl` (written by `audit.py`), success or failure — a run that left no trace is one I couldn't diagnose.

- A **decision** (`status: "decided"`) holds: `timestamp`; `content_id`; `creator_id`; the **input** fingerprint `input_chars` + `input_sha256` (the length and a short hash — the submitted text itself is never stored, which keeps the log consistent with the project's privacy stance); the three signal scores (`model_score`, `style_score`, `extra_score`); the `combined_score`; the **output** `guess` and `label`; `verified_human`; and `duration_ms` — **how long the run took, end to end.** The `duration_ms` and the input fingerprint are the capstone's additions.
- A **rejected** run (`status: "rejected"`) holds the same timing and fingerprint, plus `http_status`, `reason`, and a `detail`.

Ten decision records from one session (a fresh `python app.py`, then `python measure.py` — the same submission sent once cold and ten times warm). The first pays the one-time model load; note how `duration_ms` collapses from **10,328.8 ms** to ~50–62 ms once the model is resident, and how the identical input gives an identical `input_sha256` every time (the fingerprint working):

```json
{"combined_score": 0.1764, "content_id": "d9df085941254c9caa0cb529d8e0f09a", "creator_id": "cost_probe_cold", "duration_ms": 10328.8, "extra_score": 0.1364, "guess": "human", "input_chars": 271, "input_sha256": "7c0c9761090ce83b", "label": "This looks like it was written by a person.", "model_score": 0.2396, "status": "decided", "style_score": 0.1033, "timestamp": "2026-11-30T06:47:59+00:00", "verified_human": false}
{"combined_score": 0.1764, "content_id": "3415b5bf4c0d4fb78ff86f437f55c1ff", "creator_id": "cost_probe_1", "duration_ms": 52.8, "extra_score": 0.1364, "guess": "human", "input_chars": 271, "input_sha256": "7c0c9761090ce83b", "label": "This looks like it was written by a person.", "model_score": 0.2396, "status": "decided", "style_score": 0.1033, "timestamp": "2026-11-30T06:47:59+00:00", "verified_human": false}
{"combined_score": 0.1764, "content_id": "a7396483595740b28e15ab830b1375da", "creator_id": "cost_probe_2", "duration_ms": 50.8, "extra_score": 0.1364, "guess": "human", "input_chars": 271, "input_sha256": "7c0c9761090ce83b", "label": "This looks like it was written by a person.", "model_score": 0.2396, "status": "decided", "style_score": 0.1033, "timestamp": "2026-11-30T06:47:59+00:00", "verified_human": false}
{"combined_score": 0.1764, "content_id": "bc4bfbacadf2490ea5f164ad361b0abc", "creator_id": "cost_probe_4", "duration_ms": 61.7, "extra_score": 0.1364, "guess": "human", "input_chars": 271, "input_sha256": "7c0c9761090ce83b", "label": "This looks like it was written by a person.", "model_score": 0.2396, "status": "decided", "style_score": 0.1033, "timestamp": "2026-11-30T06:47:59+00:00", "verified_human": false}
{"combined_score": 0.1764, "content_id": "107b7bc076c345e8a106e00533452dd6", "creator_id": "cost_probe_5", "duration_ms": 62.0, "extra_score": 0.1364, "guess": "human", "input_chars": 271, "input_sha256": "7c0c9761090ce83b", "label": "This looks like it was written by a person.", "model_score": 0.2396, "status": "decided", "style_score": 0.1033, "timestamp": "2026-11-30T06:47:59+00:00", "verified_human": false}
{"combined_score": 0.1764, "content_id": "2d7fe0af5e074cb785048a054f0e664b", "creator_id": "cost_probe_6", "duration_ms": 57.4, "extra_score": 0.1364, "guess": "human", "input_chars": 271, "input_sha256": "7c0c9761090ce83b", "label": "This looks like it was written by a person.", "model_score": 0.2396, "status": "decided", "style_score": 0.1033, "timestamp": "2026-11-30T06:47:59+00:00", "verified_human": false}
{"combined_score": 0.1764, "content_id": "c5dbaa2edfc44b1cb1961597609bcefc", "creator_id": "cost_probe_7", "duration_ms": 52.1, "extra_score": 0.1364, "guess": "human", "input_chars": 271, "input_sha256": "7c0c9761090ce83b", "label": "This looks like it was written by a person.", "model_score": 0.2396, "status": "decided", "style_score": 0.1033, "timestamp": "2026-11-30T06:47:59+00:00", "verified_human": false}
{"combined_score": 0.1764, "content_id": "30a9e5f0d8384c45ac9781fb6b69ad55", "creator_id": "cost_probe_8", "duration_ms": 54.3, "extra_score": 0.1364, "guess": "human", "input_chars": 271, "input_sha256": "7c0c9761090ce83b", "label": "This looks like it was written by a person.", "model_score": 0.2396, "status": "decided", "style_score": 0.1033, "timestamp": "2026-11-30T06:47:59+00:00", "verified_human": false}
{"combined_score": 0.1764, "content_id": "616e425fcae9495e894ac606515cae2b", "creator_id": "cost_probe_9", "duration_ms": 61.7, "extra_score": 0.1364, "guess": "human", "input_chars": 271, "input_sha256": "7c0c9761090ce83b", "label": "This looks like it was written by a person.", "model_score": 0.2396, "status": "decided", "style_score": 0.1033, "timestamp": "2026-11-30T06:47:59+00:00", "verified_human": false}
{"combined_score": 0.1764, "content_id": "a97169c2394f4e62bac1d4ef6b98a4cc", "creator_id": "cost_probe_10", "duration_ms": 55.3, "extra_score": 0.1364, "guess": "human", "input_chars": 271, "input_sha256": "7c0c9761090ce83b", "label": "This looks like it was written by a person.", "model_score": 0.2396, "status": "decided", "style_score": 0.1033, "timestamp": "2026-11-30T06:47:59+00:00", "verified_human": false}
```

**A failed run leaves a record too** — three deliberate bad requests (empty text, a non-object body, and text over the 50k limit) each left a `rejected` entry with its `http_status`, `reason`, timing, and fingerprint:

```json
{"creator_id": "probe_empty", "detail": "text missing or empty", "duration_ms": 0.0, "event": "rejected", "http_status": 400, "input_chars": 0, "input_sha256": "e3b0c44298fc1c14", "reason": "bad_request", "status": "rejected", "timestamp": "2026-11-30T06:48:35+00:00"}
{"creator_id": "unknown", "detail": "body not a JSON object", "duration_ms": 0.0, "event": "rejected", "http_status": 400, "input_chars": 0, "input_sha256": null, "reason": "bad_request", "status": "rejected", "timestamp": "2026-11-30T06:48:35+00:00"}
{"creator_id": "probe_long", "detail": "60005 chars > 50000", "duration_ms": 0.0, "event": "rejected", "http_status": 413, "input_chars": 60005, "input_sha256": "e2e08921ae13ac26", "reason": "too_long", "status": "rejected", "timestamp": "2026-11-30T06:48:35+00:00"}
```

**What It Costs**

Measured by `measure.py::main` against the running service: a fresh `python app.py`, then one cold run and ten warm runs of the same submission (full output in `results/cost_2026-11-30_0147.md`). The cost unit is **seconds of compute**, not dollars — the detector is a local `gpt2` model, so there's no API bill and no per-token charge; the cost of a run *is* the CPU time it takes. Each number is the server's own `duration_ms` (end-to-end handler time).

| Measure | Value |
|---|---|
| Cold start (first run — one-time model load) | **10.33 s** |
| Warm cost per run (avg of 10) | **0.056 s** (56 ms) |
| Warm latency — median / avg / min / max (wall-clock) | 59.8 / 61.2 / 55.3 / 68.0 ms |

**The hundred-a-day arithmetic.** 0.056 s/run × 100 runs = **5.6 s/day** of CPU, plus one 10.33 s model load per process start (not per run). There is no API spend at any volume — the only thing that scales with traffic is compute seconds on the box it runs on. Running this for a hundred people a day costs about **six seconds of compute a day**; the model load, paid once when the process wakes, dwarfs a full day of actual scoring.

**Run Log and Verdicts**

Five criteria, three trials each, produced by `capstone_probe.py::main` over three fresh server starts (so "cold" is a real first request every time). Full output in `results/capstone_run_2026-11-30_0152_before.md`.

| Criterion | Target | Trial 1 | Trial 2 | Trial 3 | Verdict |
|---|---|---|---|---|---|
| 1. Cold-start ≤ 5 s | 10/10 within 5 s | 10/11 (cold 12.9 s) | 10/11 (cold 10.2 s) | 10/11 (cold 10.5 s) | **MISSED** |
| 2. Warm latency < 100 ms | ≥ 9/10 | 10/10 | 10/10 | 10/10 | **MET** |
| 3. Logging complete | 10/10 | 11/11 | 11/11 | 11/11 | **MET** |
| 4. Bad input → 4xx + logged | 5/5 | 5/5 | 5/5 | 5/5 | **MET** |
| 5. Warm cost < 0.1 s avg | avg < 0.1 s | 0.0535 s | 0.0561 s | 0.0544 s | **MET** |

Real output for criterion 1, from one trial (`capstone_probe.py::main`): `{"cold_wall_ms": 12895.2, "cold_server_ms": 12876.8, "c1_within_5s": "10/11", ...}` — the first request took 12.9 s, the ten warm ones after it averaged 53 ms.

**Diagnosis (the one miss — criterion 1).** *Stage:* `detector.py`, the model signal — specifically its lazy load. *Mechanism:* `detector._load()` loads the ~550 MB gpt2 model **on first use**, and nothing used it until the first `/submit` arrived. So the first request did two jobs — load the model *and* score — and paid ~10 s for the first. Every later request found the model resident and ran in ~50 ms. The miss isn't scoring, the route, or the thresholds; it's *when* the one-time load happens. All three trials show the identical shape (one request ~10 s, the rest ~50 ms), so it's one cause, not a flaky system — and it's the one thing my criterion counted that the warm-only measurements (criteria 2 and 5) were built to ignore.

The other four criteria met their targets in all three trials: warm latency sits near 53 ms (well under 100 ms), every run wrote a complete record, all five malformed inputs returned a 4xx and left a logged rejection, and warm cost held around 0.054 s.

**The Improvement**

**What I changed:** I preload the model at **startup** instead of on first request. `app.py::main` now calls `detector.warm_up()` before `app.run()`, so the ~10 s load is paid once while the process boots — before it accepts any traffic — rather than inside the first user's request. (It's guarded with `WERKZEUG_RUN_MAIN` so the debug reloader doesn't load the model twice.)

**Why — which diagnosis pointed at it:** Directly at the criterion-1 diagnosis above. The miss was *when* the load happened, so the fix moves *when*, and touches nothing else — no signal, no threshold, no scoring. It's the smallest change that addresses the named mechanism.

*After the change* — same probe, three fresh starts, full output in `results/capstone_run_2026-11-30_0159_after.md`:

| Criterion | Target | Trial 1 | Trial 2 | Trial 3 | Verdict |
|---|---|---|---|---|---|
| 1. Cold-start ≤ 5 s | 10/10 within 5 s | 11/11 (first 0.34 s) | 11/11 (first 0.33 s) | 11/11 (first 0.35 s) | **MET** ✅ |
| 2. Warm latency < 100 ms | ≥ 9/10 | 10/10 | 9/10 | 10/10 | **MET** |
| 3. Logging complete | 10/10 | 11/11 | 11/11 | 11/11 | **MET** |
| 4. Bad input → 4xx + logged | 5/5 | 5/5 | 5/5 | 5/5 | **MET** |
| 5. Warm cost < 0.1 s avg | avg < 0.1 s | 0.0554 s | 0.0689 s | 0.0554 s | **MET** |

**Did it help, and how do I know:** Yes — criterion 1 went from MISSED to MET in every trial. The first request dropped from **~10,000 ms to ~330 ms** (3 trials: 336, 330, 350 ms), and nothing else regressed: warm latency, logging, bad-input handling and cost held exactly where they were.

The honest trade: **the ~10 s load didn't disappear, it moved.** `python app.py` now takes about ten seconds to become ready, because it loads the model before it opens the port. On Path B (a long-running local process started once) that's clearly right — the operator waits ten seconds at boot so that no *user* ever waits inside a request. It would be the wrong trade on a host that sleeps and cold-wakes per request, where every wake would pay it before serving — but this system is Path B precisely because the model is too big for that kind of host. So: the operator pays once at startup; the writer never does.

**What's Still Broken**

All five criteria are met after the improvement, so nothing is failing — but two things are worth naming honestly.

*A target I set too loose, and would tighten.* Criterion 1 (cold-start ≤ 5 s) was written to catch the lazy-load miss, and now that the model preloads, the first request lands at ~0.33 s — the 5 s bar has enormous slack. I'd tighten it to **≤ 1 s for the first request**, not for its own sake but because a 1 s bar would actually *catch a regression*: if the preload ever silently broke and loading crept back into the request, a tighter bar flags the drift early. Criterion 2 (warm < 100 ms) also has headroom at ~53 ms, but trial 2's lone 135 ms outlier is a reminder not to tighten that one blindly — the occasional slow request is real, and a 10/10 bar would make the criterion flaky.

*A cost that moved rather than vanished.* The fix put the ~10 s model load at process startup. For Path B — one long-running process — that's paid once and irrelevant. But it means a *restart* now costs ~10 s of unavailability, so anything that restarts often (autoscaling, a crash-loop, a host that sleeps) would feel it. **What I'd do:** run the detector as a separate, always-warm worker the web tier talks to, so the request process can restart without reloading 550 MB. **Why I stopped:** Path B is deliberately one local process that doesn't restart under load, so the boot cost doesn't bite, and a worker split is a larger architecture than this unit's scope.

*What I'd do next if this were real, with one more unit.* I'd move the model out of the request process into a dedicated model worker — because the two biggest facts about this system, the cold-start cost I just fixed and the 550 MB memory ceiling that forced Path B in the first place, come from the same thing: the model living inside the web process. Fixing that one structural choice eases both at once, which is why it comes before any new feature.

**How I Used AI**

*Moment 1 — designing the instrumentation.*
- *What I asked for:* a way to measure what one run costs and to record every run so I could diagnose it later, given the detector is a local model with no API bill.
- *What came back:* the `duration_ms` and input-fingerprint fields on every log record, plus `measure.py`, a harness that separates the cold start from the warm average.
- *What I changed:* I chose to log the input as a length plus a short hash rather than the text itself, to keep the log consistent with this project's rule of never storing submissions; and I set the cost unit to seconds of compute, since there is no dollar cost to measure.

*Moment 2 — diagnosing and fixing the cold-start miss.*
- *What I asked for:* which stage of my own system made the first request take ten seconds when every request after it took fifty milliseconds.
- *What came back:* the pointer to `detector._load()` loading the model lazily on first use, inside the first request.
- *What I changed:* I preloaded the model at startup, guarded it against the debug reloader so it wouldn't load twice, and confirmed the fix by re-running all three trials rather than trusting that it worked.

