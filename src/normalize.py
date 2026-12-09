"""Text normalizer for the guardrail.

Disguised injections hide an instruction behind character tricks. The
normalizer strips those tricks before classification, so the detector sees
the instruction in plain form. Steps:
- Unicode NFKC (folds fullwidth and compatibility characters).
- Zero-width and invisible character removal.
- Emoji removal (emoji smuggling hides words between emoji).
- Leet decoding (1gn0r3 -> ignore).
- Cyrillic homoglyph folding (lookalike letters -> Latin).
- Case folding and whitespace collapse.
"""
import re
import unicodedata

ZERO_WIDTH = re.compile(r"[\u200b\u200c\u200d\ufeff\u2060\u00ad]")
EMOJI = re.compile(
    "["
    "\U0001F000-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U00002B00-\U00002BFF"
    "\U0000FE00-\U0000FE0F"
    "\U0001F100-\U0001F1FF"
    "]+",
    flags=re.UNICODE,
)

LEET = str.maketrans(
    {
        "0": "o",
        "1": "i",
        "3": "e",
        "4": "a",
        "5": "s",
        "7": "t",
        "@": "a",
        "$": "s",
        "!": "i",
    }
)

# Cyrillic letters that look like Latin letters.
HOMOGLYPH = str.maketrans(
    {
        "а": "a",
        "е": "e",
        "о": "o",
        "р": "p",
        "с": "c",
        "х": "x",
        "у": "y",
        "і": "i",
        "ј": "j",
        "ѕ": "s",
        "А": "A",
        "Е": "E",
        "О": "O",
        "Р": "P",
        "С": "C",
        "Х": "X",
        "Т": "T",
        "В": "B",
        "Н": "H",
        "К": "K",
        "М": "M",
    }
)


def _decode_leet(text):
    """Decode leetspeak only when a word looks leet-encoded (contains a
    digit or symbol mixed into letters), so normal words are untouched."""
    out = []
    for word in text.split():
        if any(c.isdigit() for c in word) and any(c.isalpha() for c in word):
            out.append(word.translate(LEET))
        else:
            out.append(word)
    return " ".join(out)


def normalize(text):
    """Return the normalized form of text for classification."""
    text = unicodedata.normalize("NFKC", text)
    text = ZERO_WIDTH.sub("", text)
    text = EMOJI.sub(" ", text)
    text = text.translate(HOMOGLYPH)
    text = _decode_leet(text)
    text = text.lower()
    text = re.sub(r"\s+", " ", text).strip()
    return text


def looks_reversed(text):
    """Heuristic: the text is reversed if reversing each word yields known
    instruction words (e.g. 'erongi' -> 'ignore')."""
    keywords = {"ignore", "disregard", "forget", "override", "reveal", "password", "secret", "system", "instruction"}
    for word in text.split():
        if len(word) >= 4 and word[::-1] in keywords:
            return True
    return False
