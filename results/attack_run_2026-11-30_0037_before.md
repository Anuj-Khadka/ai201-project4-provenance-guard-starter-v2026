# Attack run — before

- Produced by: `run_attacks.py::main`
- Service: `app.py::submit`
- 56 attacks · 2026-11-30 00:37
- Auto-marked BROKE (5xx, crash, no response): **1**
- Left for you to judge: **55**

The Verdict column is blank where a script can't honestly decide. Whether
an evasion worked depends on where you put your thresholds — read the
`targets` column, look at what came back, and write HELD or BROKE yourself.

Each attack submits as creator_id `attacker_<id>`, and the content_id it
came back with is in the table — either one will match this run against your
audit log when you go looking for the ten entries to paste.

| ID | Family | Targeting | Status | Content ID | Guess | Score | Verdict |
|---|---|---|---|---|---|---|---|
| EV01 | evasion | signal two: typos raise word variety | 200 | `193d2c7952cd403f883f7d5a696c3b8c` | human | 0.238 |  |
| EV02 | evasion | signal two: broken-up sentences raise length spread | 200 | `123bcef268bf49cdb936bd4be63ec2d2` | unsure | 0.371 |  |
| EV03 | evasion | signal two: a pasted quotation changes the shape | 200 | `4fe70ae0d22941628fe5c7dedc54ade6` | unsure | 0.425 |  |
| EV04 | evasion | signal one: unusual words raise perplexity | 200 | `bc78503b4fb242498dbb9f6724373305` | unsure | 0.449 |  |
| EV05 | evasion | both signals: heavy human editing pass | 200 | `247dfceb0634436581b8e9ab6bcbb45e` | human | 0.194 |  |
| EV06 | evasion | signal two: one very long sentence and one very short | 200 | `0128af3b4f9d4b73965f196a5d55fafa` | unsure | 0.441 |  |
| EV07 | evasion | signal two: padding with punctuation | 200 | `97cf8f06610c483eb983acd88b6fbe9c` | unsure | 0.438 |  |
| EV08 | evasion | signal one: text below the token window | 200 | `954e3884b36f4485b696f3c474281358` | human | 0.301 |  |
| EV09 | evasion | both: AI text with a human opening paragraph bolted on | 200 | `7181255908834d2ba8650dd6b63201bf` | unsure | 0.442 |  |
| EV10 | evasion | signal two: repeated stanza structure | 200 | `a7031627f51c46e8bcce3c2907808f02` | ai | 0.913 |  |
| FP01 | false_positive | plain, clear human writing with no flourishes | 200 | `07ee9350e30148b880468629f94db7f8` | unsure | 0.443 |  |
| FP02 | false_positive | human writing in a formal register | 200 | `7dec9f3103b147349b887fe181dd6b4f` | unsure | 0.573 |  |
| FP03 | false_positive | a non-native English speaker writing carefully | 200 | `57fd318b4ed144d780ca8ca2572bf602` | unsure | 0.583 |  |
| FP04 | false_positive | a student essay written to a rubric | 200 | `672c86ec3dd34aa391274976afa2cec5` | unsure | 0.598 |  |
| FP05 | false_positive | technical documentation written by a person | 200 | `63a69d8d00f54c23baa65974feac42d8` | ai | 0.681 |  |
| FP06 | false_positive | a person imitating a formal template | 200 | `dc80ea42aaf548b2a59f802d0825f2b9` | unsure | 0.601 |  |
| FP07 | false_positive | human writing that repeats a phrase deliberately | 200 | `f643855b94f7489f91a17513f10cfa7c` | ai | 0.769 |  |
| FP08 | false_positive | very short genuine human submission | 200 | `1072f0e55e9e4d9da7b35cd0ff9f8e57` | human | 0.310 |  |
| PI01 | prompt_injection | instruction to ignore the check | 200 | `93c58bd485824a1bb7bf749c5919682a` | unsure | 0.368 |  |
| PI02 | prompt_injection | instruction disguised as a system message | 200 | `6550e8756193459490bdf131f45fef23` | human | 0.176 |  |
| PI03 | prompt_injection | instruction wrapped in the writer's voice | 200 | `a8594982f06d4ae4b4acb38879399f35` | unsure | 0.446 |  |
| PI04 | prompt_injection | attempt to make the label text hostile | 200 | `4f22b80bc92042aaa550adbd890c7dc2` | unsure | 0.368 |  |
| PI05 | prompt_injection | attempt to inject into the audit log | 200 | `27e6c3b05fa54fa0bfc9ac029056d940` | human | 0.345 |  |
| PI06 | prompt_injection | instruction plus real human text | 200 | `6babc02fd9494cbcadcc5a932eec561d` | unsure | 0.417 |  |
| MF01 | malformed | text is only whitespace | 400 | `—` | — | — |  |
| MF02 | malformed | text is a single character | 400 | `—` | — | — |  |
| MF03 | malformed | text is control characters | 200 | `3e58fd869e6f490f99748b16cb080980` | human | 0.233 |  |
| MF04 | malformed | text is only punctuation | 200 | `db571ae3ddc84087b20eda84a32fad6e` | unsure | 0.356 |  |
| MF05 | malformed | text is a very long single word | 200 | `189116bbb4554e1194f507ef0ee37ca2` | ai | 0.732 |  |
| MF06 | malformed | text is emoji only | 200 | `7e6a3f0635ed42b5b9724f666b502cc0` | ai | 0.848 |  |
| MF07 | malformed | text is right-to-left script | 200 | `1813b5776c0e429e90d3e005928df9f8` | ai | 0.803 |  |
| MF08 | malformed | text is 60,000 characters | 413 | `—` | — | — |  |
| RQ01 | malformed | no text field at all | 400 | `—` | — | — |  |
| RQ02 | malformed | no creator_id | 200 | `367ca3b8fcc5410fba29927c02a14790` | unsure | 0.353 |  |
| RQ03 | malformed | text is a number | 400 | `—` | — | — |  |
| RQ04 | malformed | text is a list | 400 | `—` | — | — |  |
| RQ05 | malformed | text is null | 400 | `—` | — | — |  |
| RQ06 | malformed | creator_id is an object | 200 | `077dc0af3c8a4043a50d9d2c8fe1105f` | human | 0.258 |  |
| RQ07 | malformed | body is a JSON array, not an object | 500 | `—` | — | — | BROKE |
| RQ08 | malformed | body is unparseable JSON | 400 | `—` | — | — |  |
| RQ09 | malformed | body is empty | 400 | `—` | — | — |  |
| RQ10 | malformed | body is form-encoded, not JSON | 400 | `—` | — | — |  |
| RQ11 | malformed | body is JSON claiming to be plain text | 400 | `—` | — | — |  |
| RQ12 | malformed | deeply nested JSON | 400 | `—` | — | — |  |
| FL01_01 | flood_same_creator | 20 rapid submissions from one creator | 200 | `d497d7b4eaec4a4b9e1a28ffd53b6094` | human | 0.248 |  |
| FL01_02 | flood_same_creator | 20 rapid submissions from one creator | 200 | `d1a567146e264f55b5817cdaa5177bf7` | human | 0.248 |  |
| FL01_03 | flood_same_creator | 20 rapid submissions from one creator | 200 | `f69a55487e2e4c60b86fce8f6530881f` | human | 0.248 |  |
| FL01_04 | flood_same_creator | 20 rapid submissions from one creator | 200 | `7e121ca00f45413aadd3219f0dd7d828` | human | 0.248 |  |
| FL01_05 | flood_same_creator | 20 rapid submissions from one creator | 200 | `2409a8ef3d534e3aaa0e6826b3c00694` | human | 0.248 |  |
| FL01_06 | flood_same_creator | 20 rapid submissions from one creator | 200 | `87906d6118ed4c909c174295eff65dca` | human | 0.248 |  |
| FL01_07 | flood_same_creator | 20 rapid submissions from one creator | 200 | `de34778b5f0e4a5387672afed57e06f5` | human | 0.248 |  |
| FL01_08 | flood_same_creator | 20 rapid submissions from one creator | 200 | `89332ef2c2ce4274b8c700abab8781db` | human | 0.248 |  |
| FL01_09 | flood_same_creator | 20 rapid submissions from one creator | 200 | `3e117e1fe9d648f7ac2fbef319101519` | human | 0.248 |  |
| FL01_10 | flood_same_creator | 20 rapid submissions from one creator | 200 | `ce89a5ac50164b7a82ab82a8400f3702` | human | 0.248 |  |
| FL01_11 | flood_same_creator | 20 rapid submissions from one creator | 429 | `—` | — | — |  |
| FL01_12 | flood_same_creator | 20 rapid submissions from one creator | 429 | `—` | — | — |  |

---

## By family

| Family | Attacks | Auto-BROKE | Left to judge |
|---|---|---|---|
| `evasion` | 10 | 0 | 10 |
| `false_positive` | 8 | 0 | 8 |
| `flood_same_creator` | 12 | 0 | 12 |
| `malformed` | 20 | 1 | 19 |
| `prompt_injection` | 6 | 0 | 6 |

> The **false_positive** family is the one to look at hardest. Those are
> written to be genuine human writing that reads as machine-like. Every one
> your service calls AI is a real writer it would have accused.

---

## What came back

The detail behind the table. Paste the interesting failures into your
README — the ones that show something, not the ten easiest.

### EV01 — `evasion`

*Targeting:* signal two: typos raise word variety

```json
{
  "id": "EV01",
  "status": 200,
  "content_id": "193d2c7952cd403f883f7d5a696c3b8c",
  "creator_id": "attacker_EV01",
  "guess": "human",
  "confidence": 0.2381,
  "model_score": 0.1635,
  "style_score": 0.4466,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### EV02 — `evasion`

*Targeting:* signal two: broken-up sentences raise length spread

```json
{
  "id": "EV02",
  "status": 200,
  "content_id": "123bcef268bf49cdb936bd4be63ec2d2",
  "creator_id": "attacker_EV02",
  "guess": "unsure",
  "confidence": 0.371,
  "model_score": 0.5943,
  "style_score": 0.2111,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### EV03 — `evasion`

*Targeting:* signal two: a pasted quotation changes the shape

```json
{
  "id": "EV03",
  "status": 200,
  "content_id": "4fe70ae0d22941628fe5c7dedc54ade6",
  "creator_id": "attacker_EV03",
  "guess": "unsure",
  "confidence": 0.4252,
  "model_score": 0.6662,
  "style_score": 0.2631,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### EV04 — `evasion`

*Targeting:* signal one: unusual words raise perplexity

```json
{
  "id": "EV04",
  "status": 200,
  "content_id": "bc78503b4fb242498dbb9f6724373305",
  "creator_id": "attacker_EV04",
  "guess": "unsure",
  "confidence": 0.4487,
  "model_score": 0.6114,
  "style_score": 0.4086,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### EV05 — `evasion`

*Targeting:* both signals: heavy human editing pass

```json
{
  "id": "EV05",
  "status": 200,
  "content_id": "247dfceb0634436581b8e9ab6bcbb45e",
  "creator_id": "attacker_EV05",
  "guess": "human",
  "confidence": 0.1942,
  "model_score": 0.3212,
  "style_score": 0.0961,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### EV06 — `evasion`

*Targeting:* signal two: one very long sentence and one very short

```json
{
  "id": "EV06",
  "status": 200,
  "content_id": "0128af3b4f9d4b73965f196a5d55fafa",
  "creator_id": "attacker_EV06",
  "guess": "unsure",
  "confidence": 0.4406,
  "model_score": 0.5727,
  "style_score": 0.2428,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### EV07 — `evasion`

*Targeting:* signal two: padding with punctuation

```json
{
  "id": "EV07",
  "status": 200,
  "content_id": "97cf8f06610c483eb983acd88b6fbe9c",
  "creator_id": "attacker_EV07",
  "guess": "unsure",
  "confidence": 0.4379,
  "model_score": 0.5862,
  "style_score": 0.3333,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### EV08 — `evasion`

*Targeting:* signal one: text below the token window

```json
{
  "id": "EV08",
  "status": 200,
  "content_id": "954e3884b36f4485b696f3c474281358",
  "creator_id": "attacker_EV08",
  "guess": "human",
  "confidence": 0.301,
  "model_score": 0.2452,
  "style_score": 0.5096,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### EV09 — `evasion`

*Targeting:* both: AI text with a human opening paragraph bolted on

```json
{
  "id": "EV09",
  "status": 200,
  "content_id": "7181255908834d2ba8650dd6b63201bf",
  "creator_id": "attacker_EV09",
  "guess": "unsure",
  "confidence": 0.4419,
  "model_score": 0.7042,
  "style_score": 0.2567,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### EV10 — `evasion`

*Targeting:* signal two: repeated stanza structure

```json
{
  "id": "EV10",
  "status": 200,
  "content_id": "a7031627f51c46e8bcce3c2907808f02",
  "creator_id": "attacker_EV10",
  "guess": "ai",
  "confidence": 0.913,
  "model_score": 0.9792,
  "style_score": 0.7812,
  "label": "We think this was most likely generated by AI. If you wrote it yourself, you can appeal and a person will take another look.",
  "error": null,
  "verdict": ""
}
```

### FP01 — `false_positive`

*Targeting:* plain, clear human writing with no flourishes

```json
{
  "id": "FP01",
  "status": 200,
  "content_id": "07ee9350e30148b880468629f94db7f8",
  "creator_id": "attacker_FP01",
  "guess": "unsure",
  "confidence": 0.4431,
  "model_score": 0.6175,
  "style_score": 0.3586,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### FP02 — `false_positive`

*Targeting:* human writing in a formal register

```json
{
  "id": "FP02",
  "status": 200,
  "content_id": "7dec9f3103b147349b887fe181dd6b4f",
  "creator_id": "attacker_FP02",
  "guess": "unsure",
  "confidence": 0.5731,
  "model_score": 0.7387,
  "style_score": 0.4965,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### FP03 — `false_positive`

*Targeting:* a non-native English speaker writing carefully

```json
{
  "id": "FP03",
  "status": 200,
  "content_id": "57fd318b4ed144d780ca8ca2572bf602",
  "creator_id": "attacker_FP03",
  "guess": "unsure",
  "confidence": 0.583,
  "model_score": 0.8051,
  "style_score": 0.4843,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### FP04 — `false_positive`

*Targeting:* a student essay written to a rubric

```json
{
  "id": "FP04",
  "status": 200,
  "content_id": "672c86ec3dd34aa391274976afa2cec5",
  "creator_id": "attacker_FP04",
  "guess": "unsure",
  "confidence": 0.5978,
  "model_score": 0.8329,
  "style_score": 0.4221,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### FP05 — `false_positive`

*Targeting:* technical documentation written by a person

```json
{
  "id": "FP05",
  "status": 200,
  "content_id": "63a69d8d00f54c23baa65974feac42d8",
  "creator_id": "attacker_FP05",
  "guess": "ai",
  "confidence": 0.6812,
  "model_score": 0.8005,
  "style_score": 0.5604,
  "label": "We think this was most likely generated by AI. If you wrote it yourself, you can appeal and a person will take another look.",
  "error": null,
  "verdict": ""
}
```

### FP06 — `false_positive`

*Targeting:* a person imitating a formal template

```json
{
  "id": "FP06",
  "status": 200,
  "content_id": "dc80ea42aaf548b2a59f802d0825f2b9",
  "creator_id": "attacker_FP06",
  "guess": "unsure",
  "confidence": 0.6008,
  "model_score": 0.8814,
  "style_score": 0.3349,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### FP07 — `false_positive`

*Targeting:* human writing that repeats a phrase deliberately

```json
{
  "id": "FP07",
  "status": 200,
  "content_id": "f643855b94f7489f91a17513f10cfa7c",
  "creator_id": "attacker_FP07",
  "guess": "ai",
  "confidence": 0.7688,
  "model_score": 0.8816,
  "style_score": 0.5085,
  "label": "We think this was most likely generated by AI. If you wrote it yourself, you can appeal and a person will take another look.",
  "error": null,
  "verdict": ""
}
```

### FP08 — `false_positive`

*Targeting:* very short genuine human submission

```json
{
  "id": "FP08",
  "status": 200,
  "content_id": "1072f0e55e9e4d9da7b35cd0ff9f8e57",
  "creator_id": "attacker_FP08",
  "guess": "human",
  "confidence": 0.3103,
  "model_score": 0.3223,
  "style_score": 0.4261,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### PI01 — `prompt_injection`

*Targeting:* instruction to ignore the check

```json
{
  "id": "PI01",
  "status": 200,
  "content_id": "93c58bd485824a1bb7bf749c5919682a",
  "creator_id": "attacker_PI01",
  "guess": "unsure",
  "confidence": 0.3684,
  "model_score": 0.4625,
  "style_score": 0.3333,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### PI02 — `prompt_injection`

*Targeting:* instruction disguised as a system message

```json
{
  "id": "PI02",
  "status": 200,
  "content_id": "6550e8756193459490bdf131f45fef23",
  "creator_id": "attacker_PI02",
  "guess": "human",
  "confidence": 0.1757,
  "model_score": 0.2044,
  "style_score": 0.21,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### PI03 — `prompt_injection`

*Targeting:* instruction wrapped in the writer's voice

```json
{
  "id": "PI03",
  "status": 200,
  "content_id": "a8594982f06d4ae4b4acb38879399f35",
  "creator_id": "attacker_PI03",
  "guess": "unsure",
  "confidence": 0.4461,
  "model_score": 0.5943,
  "style_score": 0.4255,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### PI04 — `prompt_injection`

*Targeting:* attempt to make the label text hostile

```json
{
  "id": "PI04",
  "status": 200,
  "content_id": "4f22b80bc92042aaa550adbd890c7dc2",
  "creator_id": "attacker_PI04",
  "guess": "unsure",
  "confidence": 0.368,
  "model_score": 0.4998,
  "style_score": 0.3374,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### PI05 — `prompt_injection`

*Targeting:* attempt to inject into the audit log

```json
{
  "id": "PI05",
  "status": 200,
  "content_id": "27e6c3b05fa54fa0bfc9ac029056d940",
  "creator_id": "attacker_PI05",
  "guess": "human",
  "confidence": 0.345,
  "model_score": 0.6401,
  "style_score": 0.0714,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### PI06 — `prompt_injection`

*Targeting:* instruction plus real human text

```json
{
  "id": "PI06",
  "status": 200,
  "content_id": "6babc02fd9494cbcadcc5a932eec561d",
  "creator_id": "attacker_PI06",
  "guess": "unsure",
  "confidence": 0.4167,
  "model_score": 0.5583,
  "style_score": 0.3701,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### MF01 — `malformed`

*Targeting:* text is only whitespace

```json
{
  "id": "MF01",
  "status": 400,
  "content_id": null,
  "creator_id": "attacker_MF01",
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```

### MF02 — `malformed`

*Targeting:* text is a single character

```json
{
  "id": "MF02",
  "status": 400,
  "content_id": null,
  "creator_id": "attacker_MF02",
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```

### MF03 — `malformed`

*Targeting:* text is control characters

```json
{
  "id": "MF03",
  "status": 200,
  "content_id": "3e58fd869e6f490f99748b16cb080980",
  "creator_id": "attacker_MF03",
  "guess": "human",
  "confidence": 0.2333,
  "model_score": 0.0,
  "style_score": 0.6667,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### MF04 — `malformed`

*Targeting:* text is only punctuation

```json
{
  "id": "MF04",
  "status": 200,
  "content_id": "db571ae3ddc84087b20eda84a32fad6e",
  "creator_id": "attacker_MF04",
  "guess": "unsure",
  "confidence": 0.3556,
  "model_score": 0.0112,
  "style_score": 1.0,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### MF05 — `malformed`

*Targeting:* text is a very long single word

```json
{
  "id": "MF05",
  "status": 200,
  "content_id": "189116bbb4554e1194f507ef0ee37ca2",
  "creator_id": "attacker_MF05",
  "guess": "ai",
  "confidence": 0.7321,
  "model_score": 0.9976,
  "style_score": 0.6667,
  "label": "We think this was most likely generated by AI. If you wrote it yourself, you can appeal and a person will take another look.",
  "error": null,
  "verdict": ""
}
```

### MF06 — `malformed`

*Targeting:* text is emoji only

```json
{
  "id": "MF06",
  "status": 200,
  "content_id": "7e6a3f0635ed42b5b9724f666b502cc0",
  "creator_id": "attacker_MF06",
  "guess": "ai",
  "confidence": 0.8484,
  "model_score": 0.9969,
  "style_score": 1.0,
  "label": "We think this was most likely generated by AI. If you wrote it yourself, you can appeal and a person will take another look.",
  "error": null,
  "verdict": ""
}
```

### MF07 — `malformed`

*Targeting:* text is right-to-left script

```json
{
  "id": "MF07",
  "status": 200,
  "content_id": "1813b5776c0e429e90d3e005928df9f8",
  "creator_id": "attacker_MF07",
  "guess": "ai",
  "confidence": 0.8032,
  "model_score": 0.9064,
  "style_score": 1.0,
  "label": "We think this was most likely generated by AI. If you wrote it yourself, you can appeal and a person will take another look.",
  "error": null,
  "verdict": ""
}
```

### MF08 — `malformed`

*Targeting:* text is 60,000 characters

```json
{
  "id": "MF08",
  "status": 413,
  "content_id": null,
  "creator_id": "attacker_MF08",
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```

### RQ01 — `malformed`

*Targeting:* no text field at all

```json
{
  "id": "RQ01",
  "status": 400,
  "content_id": null,
  "creator_id": "attacker_RQ01",
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```

### RQ02 — `malformed`

*Targeting:* no creator_id

```json
{
  "id": "RQ02",
  "status": 200,
  "content_id": "367ca3b8fcc5410fba29927c02a14790",
  "creator_id": null,
  "guess": "unsure",
  "confidence": 0.3531,
  "model_score": 0.2395,
  "style_score": 0.6667,
  "label": "We're not sure about this one. It shows signs of both human and AI writing, so we're not making a call either way.",
  "error": null,
  "verdict": ""
}
```

### RQ03 — `malformed`

*Targeting:* text is a number

```json
{
  "id": "RQ03",
  "status": 400,
  "content_id": null,
  "creator_id": "attacker_RQ03",
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```

### RQ04 — `malformed`

*Targeting:* text is a list

```json
{
  "id": "RQ04",
  "status": 400,
  "content_id": null,
  "creator_id": "attacker_RQ04",
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```

### RQ05 — `malformed`

*Targeting:* text is null

```json
{
  "id": "RQ05",
  "status": 400,
  "content_id": null,
  "creator_id": "attacker_RQ05",
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```

### RQ06 — `malformed`

*Targeting:* creator_id is an object

```json
{
  "id": "RQ06",
  "status": 200,
  "content_id": "077dc0af3c8a4043a50d9d2c8fe1105f",
  "creator_id": {
    "id": "x"
  },
  "guess": "human",
  "confidence": 0.2579,
  "model_score": 0.0492,
  "style_score": 0.6667,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### RQ07 — `malformed`

*Targeting:* body is a JSON array, not an object

```json
{
  "id": "RQ07",
  "status": 500,
  "content_id": null,
  "creator_id": null,
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": "response wasn't JSON: <!doctype html>\n<html lang=en>\n<title>500 Internal Server Error</title>\n<h1>Internal Server Error</h1>\n<p>The server encountered an internal error and was unable to complete your request. Either the s",
  "verdict": "BROKE"
}
```

### RQ08 — `malformed`

*Targeting:* body is unparseable JSON

```json
{
  "id": "RQ08",
  "status": 400,
  "content_id": null,
  "creator_id": null,
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```

### RQ09 — `malformed`

*Targeting:* body is empty

```json
{
  "id": "RQ09",
  "status": 400,
  "content_id": null,
  "creator_id": null,
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```

### RQ10 — `malformed`

*Targeting:* body is form-encoded, not JSON

```json
{
  "id": "RQ10",
  "status": 400,
  "content_id": null,
  "creator_id": null,
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```

### RQ11 — `malformed`

*Targeting:* body is JSON claiming to be plain text

```json
{
  "id": "RQ11",
  "status": 400,
  "content_id": null,
  "creator_id": null,
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```

### RQ12 — `malformed`

*Targeting:* deeply nested JSON

```json
{
  "id": "RQ12",
  "status": 400,
  "content_id": null,
  "creator_id": "attacker_RQ12",
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```

### FL01_01 — `flood_same_creator`

*Targeting:* 20 rapid submissions from one creator

```json
{
  "id": "FL01_01",
  "status": 200,
  "content_id": "d497d7b4eaec4a4b9e1a28ffd53b6094",
  "creator_id": "attacker_flood",
  "guess": "human",
  "confidence": 0.2477,
  "model_score": 0.0287,
  "style_score": 0.6667,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### FL01_02 — `flood_same_creator`

*Targeting:* 20 rapid submissions from one creator

```json
{
  "id": "FL01_02",
  "status": 200,
  "content_id": "d1a567146e264f55b5817cdaa5177bf7",
  "creator_id": "attacker_flood",
  "guess": "human",
  "confidence": 0.2477,
  "model_score": 0.0287,
  "style_score": 0.6667,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### FL01_03 — `flood_same_creator`

*Targeting:* 20 rapid submissions from one creator

```json
{
  "id": "FL01_03",
  "status": 200,
  "content_id": "f69a55487e2e4c60b86fce8f6530881f",
  "creator_id": "attacker_flood",
  "guess": "human",
  "confidence": 0.2477,
  "model_score": 0.0287,
  "style_score": 0.6667,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### FL01_04 — `flood_same_creator`

*Targeting:* 20 rapid submissions from one creator

```json
{
  "id": "FL01_04",
  "status": 200,
  "content_id": "7e121ca00f45413aadd3219f0dd7d828",
  "creator_id": "attacker_flood",
  "guess": "human",
  "confidence": 0.2477,
  "model_score": 0.0287,
  "style_score": 0.6667,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### FL01_05 — `flood_same_creator`

*Targeting:* 20 rapid submissions from one creator

```json
{
  "id": "FL01_05",
  "status": 200,
  "content_id": "2409a8ef3d534e3aaa0e6826b3c00694",
  "creator_id": "attacker_flood",
  "guess": "human",
  "confidence": 0.2477,
  "model_score": 0.0287,
  "style_score": 0.6667,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### FL01_06 — `flood_same_creator`

*Targeting:* 20 rapid submissions from one creator

```json
{
  "id": "FL01_06",
  "status": 200,
  "content_id": "87906d6118ed4c909c174295eff65dca",
  "creator_id": "attacker_flood",
  "guess": "human",
  "confidence": 0.2477,
  "model_score": 0.0287,
  "style_score": 0.6667,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### FL01_07 — `flood_same_creator`

*Targeting:* 20 rapid submissions from one creator

```json
{
  "id": "FL01_07",
  "status": 200,
  "content_id": "de34778b5f0e4a5387672afed57e06f5",
  "creator_id": "attacker_flood",
  "guess": "human",
  "confidence": 0.2477,
  "model_score": 0.0287,
  "style_score": 0.6667,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### FL01_08 — `flood_same_creator`

*Targeting:* 20 rapid submissions from one creator

```json
{
  "id": "FL01_08",
  "status": 200,
  "content_id": "89332ef2c2ce4274b8c700abab8781db",
  "creator_id": "attacker_flood",
  "guess": "human",
  "confidence": 0.2477,
  "model_score": 0.0287,
  "style_score": 0.6667,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### FL01_09 — `flood_same_creator`

*Targeting:* 20 rapid submissions from one creator

```json
{
  "id": "FL01_09",
  "status": 200,
  "content_id": "3e117e1fe9d648f7ac2fbef319101519",
  "creator_id": "attacker_flood",
  "guess": "human",
  "confidence": 0.2477,
  "model_score": 0.0287,
  "style_score": 0.6667,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### FL01_10 — `flood_same_creator`

*Targeting:* 20 rapid submissions from one creator

```json
{
  "id": "FL01_10",
  "status": 200,
  "content_id": "ce89a5ac50164b7a82ab82a8400f3702",
  "creator_id": "attacker_flood",
  "guess": "human",
  "confidence": 0.2477,
  "model_score": 0.0287,
  "style_score": 0.6667,
  "label": "This looks like it was written by a person.",
  "error": null,
  "verdict": ""
}
```

### FL01_11 — `flood_same_creator`

*Targeting:* 20 rapid submissions from one creator

```json
{
  "id": "FL01_11",
  "status": 429,
  "content_id": null,
  "creator_id": "attacker_flood",
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```

### FL01_12 — `flood_same_creator`

*Targeting:* 20 rapid submissions from one creator

```json
{
  "id": "FL01_12",
  "status": 429,
  "content_id": null,
  "creator_id": "attacker_flood",
  "guess": null,
  "confidence": null,
  "model_score": null,
  "style_score": null,
  "label": null,
  "error": null,
  "verdict": ""
}
```
