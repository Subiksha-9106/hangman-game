"""Pure rules for one round (no graphics)."""
from scoring import RULES, score


EXTRA_HINTS = 5


class Round:
    def __init__(self, category, word, hint, difficulty, timed):
        self.category, self.word, self.hint = category, word, hint
        self.difficulty = difficulty
        self.rules = RULES[difficulty]
        self.limit = self.rules["time"] if timed else None
        self.guessed, self.wrong, self.hints = set(), 0, 0
        self.elapsed = 0.0
        self.result = None  # "won", "lost" or "timeup"

    @property
    def left(self):
        return self.rules["attempts"] - self.wrong

    @property
    def score(self):
        correct = sum(c in self.guessed for c in self.word)
        return score(self.difficulty, correct, self.wrong, self.hints, self.result == "won")

    def guess(self, letter):
        """True/False for right/wrong, None if ignored."""
        if self.result or letter in self.guessed or not "A" <= letter <= "Z" or len(letter) != 1:
            return None
        self.guessed.add(letter)
        hit = letter in self.word
        if not hit:
            self.wrong += 1
        if set(self.word) <= self.guessed:
            self.result = "won"
        elif self.left == 0:
            self.result = "lost"
        return hit

    def use_hint(self):
        if self.result or self.hints >= EXTRA_HINTS:
            return False
        self.hints += 1
        return True

    def hint_lines(self):
        extra = [
            f"The word has {len(self.word)} letters.",
            f"It starts with {self.word[0]}.",
            f"It ends with {self.word[-1]}.",
            f"The first two letters are {self.word[:2]}.",
            f"The last two letters are {self.word[-2:]}.",
        ]
        return [self.hint] + extra[:self.hints]

    def update(self, dt):
        if not self.result:
            self.elapsed += dt
            if self.limit and self.elapsed >= self.limit:
                self.elapsed, self.result = self.limit, "timeup"
