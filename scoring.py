"""Difficulty rules and score calculation."""
RULES = {"Easy": {"attempts": 8, "hints": 5, "multiplier": 1.0, "time": 180},
         "Medium": {"attempts": 6, "hints": 5, "multiplier": 1.5, "time": 120},
         "Hard": {"attempts": 5, "hints": 5, "multiplier": 2.0, "time": 90}}


def score(difficulty, correct, wrong, hints, won):
    points = correct * 10 - wrong * 5 - hints * 20
    if won:
        points += 100 + (50 if hints == 0 else 0)
    return max(0, int(points * RULES[difficulty]["multiplier"]))
