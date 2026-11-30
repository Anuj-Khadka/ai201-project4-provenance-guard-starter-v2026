"""
Signal three (stretch): repetition of phrasing. **Higher = more likely AI.**

Distinct from the type-token ratio (single-word variety): this looks at repeated
word *bigrams*. Generated prose tends to reuse phrasings more than a person
writing freely does.

Blind spot: like signal two it can't read, and on short text it has little to go
on — so it carries the lightest weight in the combining rule.

    python signal3.py "some text"
"""

from collections import Counter

from stylometry import words


def repetition_signal(text: str) -> float:
    w = words(text)
    if len(w) < 3:
        return 0.0
    bigrams = list(zip(w, w[1:]))
    counts = Counter(bigrams)
    repeated = sum(1 for b in bigrams if counts[b] > 1)
    ratio = repeated / len(bigrams)
    return round(min(ratio * 3.0, 1.0), 4)


if __name__ == "__main__":
    import sys

    t = " ".join(sys.argv[1:]) or "the system works the system works very well indeed"
    print(f"repetition_signal   {repetition_signal(t)}   (higher = more likely AI)")
