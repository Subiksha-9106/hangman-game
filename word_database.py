"""Category and difficulty aware random word selection."""
import random
from settings import load

FALLBACK = {"Animals": {d: ["elephant:A large land animal with a trunk"]
                        for d in ("Easy", "Medium", "Hard")}}


class WordDatabase:
    def __init__(self):
        raw = load("words.json", {})
        self.words = {}
        for category, levels in raw.items():
            try:
                clean = {d: [w for w in levels[d] if w.split(":", 1)[0].isalpha() and ":" in w]
                         for d in FALLBACK["Animals"]}
                if all(clean.values()):
                    self.words[category] = clean
            except (KeyError, TypeError, AttributeError):
                pass
        self.words = self.words or FALLBACK
        self.last = None

    def pick(self, category, difficulty):
        """Return (category, WORD, hint), avoiding an immediate repeat."""
        if category not in self.words:
            category = random.choice(list(self.words))
        pool = self.words[category][difficulty]
        entry = random.choice([w for w in pool if w != self.last] or pool)
        self.last = entry
        word, hint = entry.split(":", 1)
        return category, word.upper(), hint
