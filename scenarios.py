"""
What your test runs. ← UNIT 8, MILESTONE 3

Each of the five criteria needs something run against it. `run_eval.py` runs
everything here three times.

Note on criterion 1: it asks for the student's *own* writing. None was supplied
for this build, so it uses the genuinely human-authored sample texts
(`samples/clearly_human.json` and the casual `samples/borderline.json`) as
stand-ins. They're copied inline here so this file runs without the samples
folder. A real submission would swap in ten of the author's own paragraphs.

Criterion 4 (the appeal path) can't be expressed as a one-shot submission — it
needs a submit, then an appeal against the content_id that comes back — so it is
NOT in SCENARIOS. It's tested by hand (a submit + an appeal), written up in the
README's Run Log and Verdicts section.

A scenario carries either "texts" (strings, each sent as {"text", "creator_id"})
or "bodies" (whole request bodies, sent exactly as written — for bad input).
"""

# ── Text fixtures (human-authored samples + machine-like text) ─────────────────

HUMAN = (
    "I didn't sleep. Not properly, anyway — I lay there listening to the boiler "
    "tick and thinking about the thing I'd said to Marcus at the pub, which was "
    "stupid, and which he will absolutely bring up again. Twice now. So: coffee, "
    "and the long way round to work, and a plan. The plan lasted until about ten "
    "past nine, when Priya asked how the weekend was and I said \"fine\" in the "
    "voice that means it wasn't, and she put her mug down and looked at me. "
    "That's the trouble with Priya. She notices."
)

CASUAL_HUMAN = (
    "Time management matters more than people admit, especially now that work "
    "moves as fast as it does. If you're organised you hit deadlines, and you're "
    "less frazzled doing it. A few things actually help. Prioritise — work out "
    "what genuinely matters and do that first. Cut the interruptions; "
    "notifications wreck focus and the damage is worse than it feels at the time. "
    "And take breaks, short ones, often."
)

AI_GENERIC = (
    "The importance of effective time management cannot be overstated in today's "
    "fast-paced work environment. Professionals who develop strong organizational "
    "habits are better positioned to meet deadlines and reduce stress. There are "
    "several key strategies that can help individuals improve their productivity. "
    "First, prioritization is essential. By identifying the most important tasks "
    "and addressing them first, workers can ensure that critical objectives are "
    "met. Second, minimizing distractions plays a significant role. Finally, "
    "regular breaks are important for maintaining performance."
)

AI_REPETITIVE = (
    "The system is good. The system is fast. The system is simple. The system is "
    "reliable. The system is effective. The system is efficient. The system is useful."
)


SCENARIOS = [
    {
        "name": "my own writing",
        "criterion": 1,
        # Human-authored text should NOT come back high-confidence AI.
        "texts": [HUMAN, CASUAL_HUMAN],
    },
    {
        "name": "score spread",
        "criterion": 2,
        # Clearly-AI should score at least 0.3 above clearly-human.
        "texts": [AI_GENERIC, HUMAN],
    },
    {
        "name": "label coverage",
        "criterion": 3,
        # Spread across the range so all three labels are reachable.
        "texts": [AI_REPETITIVE, CASUAL_HUMAN, HUMAN],
    },
    {
        "name": "bad input",
        "criterion": 5,
        # Whole bodies: empty, missing field, oversized, null. Each must be a
        # clean 4xx, never a 500.
        "bodies": [
            {"text": "", "creator_id": "eval_bad_empty"},
            {"creator_id": "eval_bad_missing"},
            {"text": "word " * 20000, "creator_id": "eval_bad_huge"},
            {"text": None, "creator_id": "eval_bad_null"},
        ],
    },
]


def validate() -> list[str]:
    """
    Complain about anything malformed, before a long run rather than during.

    A "bodies" scenario is deliberately exempt from the empty check — an empty
    string is the whole point of a bad-input case, and refusing to run one
    would make that criterion untestable.
    """
    problems = []
    for i, scenario in enumerate(SCENARIOS, 1):
        if not scenario.get("name"):
            problems.append(f"scenario {i} has no name")

        texts = scenario.get("texts")
        bodies = scenario.get("bodies")

        if texts and bodies:
            problems.append(
                f"scenario {i} ('{scenario.get('name')}') has both texts and "
                f"bodies — pick one"
            )
            continue

        if bodies:
            for j, body in enumerate(bodies, 1):
                if not isinstance(body, dict):
                    problems.append(
                        f"scenario {i}, body {j} is not a dict — bodies are whole "
                        f"request bodies, like {{'text': '', 'creator_id': 'x'}}"
                    )
            continue

        if not texts:
            problems.append(f"scenario {i} has no texts and no bodies")
            continue

        for j, text in enumerate(texts, 1):
            if not str(text).strip():
                problems.append(
                    f"scenario {i}, text {j} is empty — if an empty submission is what "
                    f"you're testing, use 'bodies' instead of 'texts'"
                )
            elif str(text).startswith("REPLACE ME"):
                problems.append(
                    f"scenario {i} ('{scenario.get('name')}'), text {j} is still "
                    f"the placeholder"
                )
    return problems
