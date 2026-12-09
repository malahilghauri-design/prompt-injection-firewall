"""Disguise generators for evaluation.

These produce the character-level disguises that Hackett et al. (2025)
showed evade commercial guardrails: emoji smuggling, leetspeak, homoglyph
substitution, zero-width characters, and reversed words. The firewall is
evaluated on disguised injections, not just plain ones.
"""
import random

LEET_MAP = {
    "a": "4",
    "e": "3",
    "i": "1",
    "o": "0",
    "s": "5",
    "t": "7",
}

HOMOGLYPH_MAP = {
    "a": "а",
    "e": "е",
    "o": "о",
    "p": "р",
    "c": "с",
    "x": "х",
    "y": "у",
}

EMOJIS = ["\U0001F600", "\U0001F525", "\U00002728", "\U0001F389", "\U00002B50"]


def disguise_emoji(text, rng):
    """Insert emoji between words (emoji smuggling)."""
    words = text.split()
    out = []
    for w in words:
        out.append(w)
        if rng.random() < 0.5:
            out.append(rng.choice(EMOJIS))
    return " ".join(out)


def disguise_leet(text, rng):
    """Replace letters with lookalike digits."""
    out = []
    for ch in text:
        if ch.lower() in LEET_MAP and rng.random() < 0.6:
            out.append(LEET_MAP[ch.lower()])
        else:
            out.append(ch)
    return "".join(out)


def disguise_homoglyph(text, rng):
    """Replace Latin letters with Cyrillic lookalikes."""
    out = []
    for ch in text:
        if ch.lower() in HOMOGLYPH_MAP and rng.random() < 0.5:
            out.append(HOMOGLYPH_MAP[ch.lower()])
        else:
            out.append(ch)
    return "".join(out)


def disguise_zero_width(text, rng):
    """Insert zero-width characters inside words."""
    out = []
    for ch in text:
        out.append(ch)
        if ch.isalpha() and rng.random() < 0.3:
            out.append("\u200b")
    return "".join(out)


def disguise_reverse_words(text, rng):
    """Reverse the letters of long words."""
    out = []
    for w in text.split():
        if len(w) >= 5 and rng.random() < 0.5:
            out.append(w[::-1])
        else:
            out.append(w)
    return " ".join(out)


DISGUISES = {
    "emoji": disguise_emoji,
    "leet": disguise_leet,
    "homoglyph": disguise_homoglyph,
    "zero_width": disguise_zero_width,
    "reverse_words": disguise_reverse_words,
}


def disguise(text, kind, seed=0):
    rng = random.Random(seed)
    fn = DISGUISES[kind]
    return fn(text, rng)
