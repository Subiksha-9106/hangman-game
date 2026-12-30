"""Statistics and top-10 leaderboard (named to avoid Python's 'statistics')."""
from settings import load, save

EMPTY = {"played": 0, "won": 0, "lost": 0, "high": 0, "hints": 0,
         "win_time": 0.0, "category": {}, "difficulty": {}}


class Stats:
    def __init__(self):
        saved = load("statistics.json", {})
        self.data = {k: saved[k] if isinstance(saved.get(k), type(v)) else type(v)(v)
                     for k, v in EMPTY.items()}
        self.board = [e for e in load("leaderboard.json", [])
                      if isinstance(e, dict) and isinstance(e.get("score"), int)
                      and all(k in e for k in ("name", "category", "difficulty"))]

    def record(self, r, name):
        d, won, points = self.data, r.result == "won", r.score
        d["played"] += 1
        d["won" if won else "lost"] += 1
        d["high"] = max(d["high"], points)
        d["hints"] += r.hints
        if won:
            d["win_time"] += r.elapsed
        for group in ("category", "difficulty"):
            key = getattr(r, group)
            d[group][key] = max(points, d[group].get(key, 0))
        if points:
            self.board.append({"name": name or "Player", "score": points,
                               "category": r.category, "difficulty": r.difficulty})
        self.board = sorted(self.board, key=lambda e: -e["score"])[:10]
        self.save()

    def save(self):
        save("statistics.json", self.data)
        save("leaderboard.json", self.board)

    def reset(self):
        self.data = {k: type(v)(v) for k, v in EMPTY.items()}
        self.board = []
        self.save()
