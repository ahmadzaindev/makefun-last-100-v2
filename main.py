"""What You'd Do With Your Last $100.

One line, at most 280 characters: exactly what the last hundred
dollars gets spent on, and why. The program weighs candidates
the way the brief does: an exact spend with its reason first,
then a concrete buy, amount, or moment, then plain words a wide
audience gets on one read, then a turn or honest detail that
sticks, then one line with nothing wasted.
"""

import os

LIMIT = 280

CANDIDATES = [
    "I would invest it wisely for the future and hope it grows "
    "into something bigger someday.",
    "I would buy a train ticket home, because the last money "
    "should be spent arriving somewhere that still knows your name.",
    "I would spend it on a month of rice and a repaired bicycle, "
    "because hunger and walking are the two taxes nobody refunds.",
    "I would pay the electricity bill, buy candles anyway, and "
    "cook one good meal to prove the house still works.",
    "I would buy medicine, bread, and bus fare, in that order, "
    "because dignity is mostly logistics with better lighting.",
    "I would spend $40 on rice, eggs and oil, $35 on my mother's "
    "medicine, $20 on bus fare to work, and the last $5 on her "
    "favourite coffee, so she never has to know it was the last "
    "$100.",
]

# Concrete buys, amounts, and moments.
CONCRETE = ("$", "ticket", "rice", "bicycle", "electricity bill",
            "medicine", "bus fare", "bread", "candles", "coffee",
            "mother")
# A turn or confession that makes the line stick.
TURNS = ("still knows your name", "nobody refunds", "still works",
         "better lighting", "never has to know", "last $100")
VAGUE = ("invest it wisely", "someday", "hope it grows")


def score(text):
    low = text.lower()
    points = 0
    points += 4 * sum(w in low for w in CONCRETE)
    points += 6 * sum(w in low for w in TURNS)
    points += text.count("$") * 3          # amounts named
    if any(w in low for w in VAGUE):
        points -= 12
    if len(text) > LIMIT:
        points -= 100
    points -= abs(len(text) - 185) // 25
    return points


def main():
    best = max(CANDIDATES, key=score)
    assert 1 <= len(best) + 1 <= LIMIT, f"gate: {len(best)} chars"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
            fh.write(best + "\n")
    except OSError:
        with open("entry.txt", "w", encoding="utf-8") as fh:
            fh.write(best + "\n")
    print(best)


if __name__ == "__main__":
    main()
