#!/usr/bin/env python3
"""What You'd Do With Your Last $100 - entry builder.

Writes one line (at most 280 characters including the newline) saying
exactly what the last $100 is spent on and why. Several hand-written
candidate lines are scored against the published judge criteria, in
order, and the best-scoring line is printed and written to entry.txt.

Judge criteria (most important first):
  1. Says exactly what the last $100 is spent on and why.
  2. Names a concrete buy, amount or moment, not a vague intention.
  3. Plain words, understood on one read, no jargon.
  4. Has a turn, a confession or an honest detail that sticks.
  5. One line with nothing wasted; every word does work.
"""

import os
import re
import sys

MAX_CHARS = 280  # includes the trailing newline

# Candidate lines, written for this entry. They range from deliberately
# vague (so the scorer has something to reject) to fully itemised.
CANDIDATES = [
    "I would invest my last $100 wisely to secure my future and help "
    "my family through hard times.",
    "$60 for rent, $25 for food and $15 for a phone card to call for "
    "work, because dignity is a door that still opens and a number "
    "that still answers.",
    "I'd buy a train ticket home and one good meal with my mother, "
    "because if it is really the last $100, I'd rather be remembered "
    "at her table than be right about money.",
    "I'd pay the electricity bill and buy groceries for a week, then "
    "keep $5 for coffee with Mom so the last night still feels like "
    "a normal night.",
    "$40 rice and cooking oil, $35 for Mom's blood-pressure pills, "
    "$20 bus fare to work, and $5 for her favorite coffee, so "
    "Sunday dinner looks ordinary and she never learns it was my "
    "last $100.",
    "$45 rice and oil, $30 Mom's medicine, $20 bus fare to work, "
    "$5 her coffee, because if Sunday's table looks normal she "
    "will never know it was my last $100.",
]

CONCRETE_NOUNS = {
    "rice", "oil", "pills", "medicine", "fare", "coffee", "rent",
    "food", "groceries", "ticket", "meal", "bill", "electricity",
    "card", "bus", "train", "table", "dinner", "job", "work",
}
WHY_MARKERS = ("because", "so ", "so that", "to keep", "rather")
TURN_MARKERS = (
    "never know", "never knows", "never learns", "ordinary",
    "normal", "remembered", "last $100", "still feels",
    "still opens", "still answers",
)
MOMENT_WORDS = {
    "sunday", "monday", "morning", "night", "tonight", "dinner",
    "breakfast", "week",
}
FILLER_WORDS = {"really", "very", "just", "actually", "wisely", "truly"}
JARGON_WORDS = {"invest", "portfolio", "leverage", "synergy", "utilize"}


def amounts_in(line):
    """Return every dollar amount named in the line, as ints."""
    return [int(n) for n in re.findall(r"\$(\d+)", line)]


def spend_amounts(line):
    """Amounts actually spent, excluding the 'last $100' total itself.

    Naming the hundred is not spending it: a line whose only dollar
    figure is the total has priced nothing.
    """
    amounts = amounts_in(line)
    if "last $100" in line and 100 in amounts:
        amounts.remove(100)
    return amounts


def words_in(line):
    return re.findall(r"[A-Za-z']+", line.lower())


def score_exact_spend_and_why(line):
    """Criterion 1: exact spend plus a stated reason."""
    words = set(words_in(line))
    score = 0
    score += 2 * len(words & CONCRETE_NOUNS)
    score += 3 * sum(1 for marker in WHY_MARKERS if marker in line.lower())
    if "last $100" in line or "last hundred" in line.lower():
        score += 3
    return score


def score_concrete(line):
    """Criterion 2: named buys, amounts or a moment, not vague plans."""
    amounts = spend_amounts(line)
    words = set(words_in(line))
    score = 2 * len(amounts)
    if not amounts:
        score -= 6  # spends the $100 without ever pricing it
    elif sum(amounts) == 100:
        score += 6  # every dollar accounted for
    else:
        score -= 4  # amounts named, but the $100 is not spent
    score += 2 * len(words & MOMENT_WORDS)
    if any(w in JARGON_WORDS for w in words):
        score -= 4
    return score


def score_plain(line):
    """Criterion 3: plain words a stranger understands on one read."""
    words = words_in(line)
    score = 10
    score -= sum(1 for w in words if len(w) > 11)
    score -= 3 * sum(1 for w in words if w in JARGON_WORDS)
    if words:
        average = sum(len(w) for w in words) / len(words)
        if average > 5.5:
            score -= 2
    return score


def score_turn(line):
    """Criterion 4: a turn, confession or honest detail that sticks."""
    lowered = line.lower()
    return 3 * sum(1 for marker in TURN_MARKERS if marker in lowered)


def score_nothing_wasted(line):
    """Criterion 5: tight one line; filler and repetition cost points."""
    words = words_in(line)
    score = 10
    score -= 2 * sum(1 for w in words if w in FILLER_WORDS)
    score -= len(words) - len(set(words))  # repeated words
    length = len(line) + 1  # plus newline
    if length < 120:
        score -= 2  # too thin to spend $100 convincingly
    if length > 260:
        score -= 2  # crowding the 280 cap
    return score


def total_score(line):
    """Weighted sum mirroring the judge's order of importance."""
    return (
        5 * score_exact_spend_and_why(line)
        + 4 * score_concrete(line)
        + 3 * score_plain(line)
        + 3 * score_turn(line)
        + 2 * score_nothing_wasted(line)
    )


def is_valid(line):
    """Gate: 1-280 characters including newline, one line, real text."""
    if "\n" in line or "\r" in line:
        return False
    if not line.strip():
        return False
    return 1 <= len(line) + 1 <= MAX_CHARS


def pick_winner(candidates):
    valid = [line for line in candidates if is_valid(line)]
    if not valid:
        raise ValueError("no candidate passes the gate")
    return max(valid, key=total_score)


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return os.path.join(out_dir, "entry.txt")
    if os.path.isdir("/output"):
        return "/output/entry.txt"
    return "entry.txt"


def main():
    winner = pick_winner(CANDIDATES)
    for line in CANDIDATES:
        print(
            "score={} len={} valid={} :: {}".format(
                total_score(line), len(line) + 1, is_valid(line), line
            ),
            file=sys.stderr,
        )
    print("winner ({} chars incl. newline): {}".format(len(winner) + 1, winner),
          file=sys.stderr)
    path = output_path()
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(winner + "\n")
    print(winner)


if __name__ == "__main__":
    main()
