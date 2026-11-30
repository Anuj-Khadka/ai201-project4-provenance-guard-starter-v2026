"""
Signal two: the style signal. (Milestone 4 — built.)  **Higher = more likely AI.**

Signal one reads the text for meaning. This one measures it *as text* — the shape
of it, without understanding a word. Three measures:

    sentence_length_spread   do sentences vary in length, or march in step?
    type_token_ratio         how much of the vocabulary repeats?
    punctuation_density       how much (interesting) punctuation, relative to length?

Each points toward HUMAN when high (varied, lumpy, punctuated). `style_signal`
normalises them to a 0–1 "human-ness", averages, and flips so that higher means
more likely AI — the same direction as `detector.model_signal`.

Blind spot (named in Milestone 1): it cannot read. Anything that changes the
shape without changing the substance — typos, broken-up sentences, a pasted
quotation — moves it, and that is cheap to do on purpose.

    python stylometry.py "some text to look at"
"""

import re
import statistics


def sentences(text: str) -> list[str]:
    """Split into sentences. Rough and good enough — given to you."""
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if p.strip()]


def words(text: str) -> list[str]:
    """Split into lowercase words, punctuation stripped. Given to you."""
    return re.findall(r"[a-z0-9']+", text.lower())


# ── The three measures ───────────────────────────────────────────────────────

def sentence_length_spread(text: str) -> float:
    """Coefficient of variation of sentence lengths. Higher = more human.
    One sentence has no spread, so it returns 0.0 (stdev needs two values)."""
    lengths = [len(words(s)) for s in sentences(text)]
    lengths = [n for n in lengths if n > 0]
    if len(lengths) < 2:
        return 0.0
    mean = statistics.mean(lengths)
    if mean == 0:
        return 0.0
    return round(statistics.stdev(lengths) / mean, 4)


def type_token_ratio(text: str) -> float:
    """Unique words over total. 0–1, higher = more varied = more human."""
    w = words(text)
    if not w:
        return 0.0
    return round(len(set(w)) / len(w), 4)


def punctuation_density(text: str) -> float:
    """Interesting punctuation (, ; : — - ? !) per word. Higher = more human."""
    w = words(text)
    if not w:
        return 0.0
    marks = sum(text.count(c) for c in ",;:—-?!")
    return round(marks / len(w), 4)


# ── Combining them ───────────────────────────────────────────────────────────

def style_signal(text: str) -> float:
    """The style signal as a 0–1 score. **Higher means more likely AI.**"""
    cv = sentence_length_spread(text)
    ttr = type_token_ratio(text)
    pd = punctuation_density(text)

    # Normalise each to a 0–1 "human-ness" (high measure -> human).
    h_cv = min(cv / 0.6, 1.0)
    h_ttr = min(max((ttr - 0.4) / 0.3, 0.0), 1.0)
    h_pd = min(pd / 0.12, 1.0)

    humanness = (h_cv + h_ttr + h_pd) / 3
    return round(min(max(1.0 - humanness, 0.0), 1.0), 4)   # flip -> higher = AI


if __name__ == "__main__":
    import sys

    text = " ".join(sys.argv[1:]) or (
        "The system works well. It handles most cases correctly and provides "
        "good results. Users generally find it easy to use and understand."
    )
    print(f"{len(sentences(text))} sentences, {len(words(text))} words\n")
    print(f"sentence_length_spread   {sentence_length_spread(text)}")
    print(f"type_token_ratio         {type_token_ratio(text)}")
    print(f"punctuation_density      {punctuation_density(text)}")
    print(f"style_signal             {style_signal(text)}   (higher = more likely AI)")
