"""Application loop and screens."""
import math
import random
import sys
import pygame
from round import Round
from settings import load_settings, save
from stats import Stats
from ui import Audio, Painter, W, H, WHITE, MUTED, PURPLE, BLUE, GREEN, RED
from word_database import WordDatabase


class App:
    def __init__(self):
        pygame.init()
        self.window = pygame.display.set_mode((W, H), pygame.RESIZABLE)
        pygame.display.set_caption("Hangman")
        self.settings, self.stats, self.words = load_settings(), Stats(), WordDatabase()
        self.ui, self.audio = Painter(), Audio(self.settings)
        self.screen, self.round, self.fade, self.parts = "menu", None, 255, 0.0
        self.buttons, self.running = [], True

    # ---------- actions ----------
    def go(self, screen):
        self.screen, self.fade = screen, 180

    def new_round(self):
        s = self.settings
        category, word, hint = self.words.pick(s["category"], s["difficulty"])
        self.round = Round(category, word, hint, s["difficulty"], s["timer"])
        self.parts = 0.0
        self.go("play")

    def set(self, key, value):
        self.settings[key] = value
        save("settings.json", self.settings)
        self.audio.apply()

    def guess(self, letter):
        hit = self.round.guess(letter)
        if hit is not None:
            self.audio.play("good" if hit else "bad")
            if self.round.result:
                self.finish()

    def finish(self):
        self.stats.record(self.round, self.settings["name"])
        self.audio.play("win" if self.round.result == "won" else "lose")
        self.go("result")

    def reset_stats(self):
        self.stats.reset()
        self.go("settings")

    def quit(self):
        self.running = False

    # ---------- drawing ----------
    def button(self, rect, label, action, enabled=True, color=PURPLE):
        self.ui.button(rect, label, self.mouse, enabled, color)
        if enabled:
            self.buttons.append((pygame.Rect(rect), action))

    def draw(self):
        self.buttons = []
        self.ui.surface.blit(self.ui.background, (0, 0))
        if self.screen not in ("play", "result"):
            title = "HANGMAN" if self.screen == "menu" else self.screen.upper()
            self.ui.text(title, 64 if self.screen == "menu" else 46, (W / 2, 75), BLUE)
        getattr(self, "draw_" + self.screen)()
        if self.screen not in ("menu", "play", "result", "confirm"):
            self.button((450, 640, 200, 48), "Back", lambda: self.go("menu"))

    def draw_menu(self):
        s = self.settings
        self.ui.text(f"{s['name']}  |  {s['category']}  |  {s['difficulty']}", 24, (W / 2, 150), MUTED)
        self.button((390, 190, 320, 66), "Play Game", self.new_round, color=BLUE)
        items = [("Select Category", "category"), ("Difficulty", "difficulty"),
                 ("How to Play", "help"), ("Leaderboard", "leaderboard"),
                 ("Statistics", "statistics"), ("Settings", "settings")]
        for i, (label, screen) in enumerate(items):
            self.button((260 + i % 2 * 300, 285 + i // 2 * 80, 280, 58), label,
                        lambda x=screen: self.go(x))
        self.button((410, 550, 280, 54), "Exit Game", self.quit, color=RED)

    def choose(self, key, value):
        self.set(key, value)
        self.go("menu")

    def draw_category(self):
        for i, name in enumerate(["Random", *self.words.words]):
            self.button((90 + i % 3 * 315, 150 + i // 3 * 85, 290, 62), name,
                        lambda n=name: self.choose("category", n),
                        color=GREEN if name == self.settings["category"] else PURPLE)

    def draw_difficulty(self):
        notes = {"Easy": "8 mistakes, 5 extra hints, common words, x1",
                 "Medium": "6 mistakes, 5 extra hints, trickier words, x1.5",
                 "Hard": "5 mistakes, 5 extra hints, rarer words, x2"}
        for i, (name, note) in enumerate(notes.items()):
            self.button((400, 160 + i * 140, 300, 68), name,
                        lambda n=name: self.choose("difficulty", n),
                        color=GREEN if name == self.settings["difficulty"] else PURPLE)
            self.ui.text(note, 22, (W / 2, 250 + i * 140), MUTED)

    def lines(self, rows, top=150, step=38):
        self.ui.panel((120, top - 25, 860, len(rows) * step + 20))
        for i, row in enumerate(rows):
            self.ui.text(row, 23, (W / 2, top + i * step))

    def draw_help(self):
        self.lines(["Guess the secret word one letter at a time.",
                    "Click the on-screen keys or type A-Z. Repeats are ignored.",
                    "Each mistake adds to the hangman. A full drawing means you lose.",
                    "Letter +10, mistake -5, hint -20, win +100, no-hint win +50.",
                    "Scores are multiplied by difficulty and never drop below zero.",
                    "Turn on the countdown in Settings. Esc returns to the menu."], 180, 55)

    def draw_leaderboard(self):
        rows = [f"{i}.  {e['name']}   {e['score']} pts   ({e['category']}, {e['difficulty']})"
                for i, e in enumerate(self.stats.board, 1)]
        self.lines(rows or ["No scores yet. Play a round!"], 160, 45)

    def draw_statistics(self):
        d = self.stats.data
        rate = 100 * d["won"] / d["played"] if d["played"] else 0
        average = d["win_time"] / d["won"] if d["won"] else 0
        self.lines([f"Played {d['played']}   Won {d['won']}   Lost {d['lost']}   Win rate {rate:.0f}%",
                    f"Highest score {d['high']}   Hints used {d['hints']}   Avg. win time {average:.0f}s"],
                   150, 34)
        self.ui.text("Best score by category", 26, (380, 250), BLUE)
        self.ui.text("Best by difficulty", 26, (760, 250), BLUE)
        for i, name in enumerate(self.words.words):
            self.ui.text(f"{name}: {d['category'].get(name, '-')}", 20, (380, 290 + i * 27))
        for i, name in enumerate(("Easy", "Medium", "Hard")):
            self.ui.text(f"{name}: {d['difficulty'].get(name, '-')}", 22, (760, 295 + i * 36))

    def draw_settings(self):
        s = self.settings
        self.ui.text(f"Name (type to edit): {s['name']}_", 30, (W / 2, 160))
        for i, key in enumerate(("sound", "music", "timer")):
            self.button((230 + i * 220, 220, 200, 58), f"{key.title()}: {'ON' if s[key] else 'OFF'}",
                        lambda k=key: self.set(k, not s[k]))
        self.ui.text(f"Volume {round(s['volume'] * 100)}%", 28, (W / 2, 345))
        for x, label, step in ((340, "-", -0.1), (690, "+", 0.1)):
            self.button((x, 320, 70, 50), label,
                        lambda v=step: self.set("volume", round(min(1, max(0, s["volume"] + v)), 1)))
        self.button((390, 420, 320, 58), f"Difficulty: {s['difficulty']}",
                    lambda: self.go("difficulty"))
        self.button((390, 510, 320, 58), "Reset Statistics", lambda: self.go("confirm"), color=RED)

    def draw_confirm(self):
        self.ui.text("Erase all statistics and leaderboard scores?", 30, (W / 2, 250))
        self.button((330, 340, 200, 60), "Yes, reset", self.reset_stats, color=RED)
        self.button((570, 340, 200, 60), "Cancel", lambda: self.go("settings"))

    def draw_play(self):
        r, ui = self.round, self.ui
        ui.panel((30, 90, 400, 470))
        ui.hangman(self.parts)
        ui.text(f"{r.category}  |  {r.difficulty}", 30, (W / 2, 40), BLUE)
        time = f"Time left {math.ceil(r.limit - r.elapsed)}s   " if r.limit else ""
        ui.text(f"Score {r.score}    Wrong {r.wrong}    Attempts left {r.left}    "
                f"{time}Elapsed {int(r.elapsed)}s", 22, (W / 2, 76), MUTED)
        shown = " ".join(c if c in r.guessed else "_" for c in r.word)
        ui.text(shown, 46 if len(r.word) < 11 else 34, (765, 150))
        for i in range(26):
            letter = chr(65 + i)
            color = PURPLE if letter not in r.guessed else GREEN if letter in r.word else RED
            self.button((465 + i % 7 * 87, 215 + i // 7 * 67, 74, 55), letter,
                        lambda c=letter: self.guess(c), letter not in r.guessed, color)
        for i, line in enumerate(r.hint_lines()):
            ui.text(line, 18, (765, 505 + i * 20), GREEN)
        left = r.rules["hints"] - r.hints
        self.button((180, 620, 230, 54), f"Hint ({left} left)", r.use_hint, left > 0, BLUE)
        self.button((435, 620, 230, 54), "Restart Game", self.new_round)
        self.button((690, 620, 230, 54), "Back to Menu", lambda: self.go("menu"))

    def draw_result(self):
        r, ui = self.round, self.ui
        won = r.result == "won"
        if won:  # confetti
            tick = pygame.time.get_ticks()
            rng = random.Random(7)
            for _ in range(90):
                x, y = rng.randrange(W), (rng.randrange(H) + tick // rng.randrange(5, 12)) % H
                pygame.draw.rect(ui.surface, rng.choice((PURPLE, BLUE, GREEN)), (x, y, 7, 11))
        ui.panel((30, 90, 400, 470))
        ui.hangman(self.parts)
        title = {"won": "YOU WON!", "lost": "GAME OVER!", "timeup": "TIME'S UP!"}[r.result]
        size_y = 150 + 6 * math.sin(pygame.time.get_ticks() / 250)
        ui.text(title, 60, (765, size_y), GREEN if won else RED)
        for i, row in enumerate((f"The word was {r.word}", f"Final score: {r.score}",
                                 f"Remaining attempts: {r.left}", f"Time taken: {r.elapsed:.1f}s")):
            ui.text(row, 28, (765, 250 + i * 52), WHITE)
        self.button((520, 500, 230, 58), "Play Again", self.new_round, color=BLUE)
        self.button((780, 500, 230, 58), "Main Menu", lambda: self.go("menu"))

    # ---------- loop ----------
    def view(self):
        """Letterboxed area of the window that shows the 1100x720 canvas."""
        width, height = self.window.get_size()
        scale = min(width / W, height / H)
        rect = pygame.Rect(0, 0, max(1, int(W * scale)), max(1, int(H * scale)))
        rect.center = (width // 2, height // 2)
        return rect

    def to_canvas(self, pos):
        v = self.view()
        return ((pos[0] - v.x) * W / v.width, (pos[1] - v.y) * H / v.height)

    def handle(self, event):
        if event.type == pygame.QUIT:
            self.quit()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = self.to_canvas(event.pos)
            for rect, action in self.buttons:
                if rect.collidepoint(pos):
                    self.buttons = []  # one action per screen draw
                    self.audio.play("click")
                    action()
                    break
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.go("menu")
            elif self.screen == "play":
                self.guess(event.unicode.upper())
            elif self.screen == "settings":
                name = self.settings["name"]
                if event.key == pygame.K_BACKSPACE:
                    self.set("name", name[:-1])
                elif event.unicode and event.unicode.isprintable() and len(name) < 16:
                    self.set("name", name + event.unicode)

    def step(self, dt):
        for event in pygame.event.get():
            self.handle(event)
        if self.round:
            if self.screen == "play":
                self.round.update(dt)
                if self.round.result:
                    self.finish()
            r = self.round
            target = 10 if r.result == "lost" else 10 * r.wrong / r.rules["attempts"]
            self.parts = min(target, self.parts + dt * 6)
        self.mouse = self.to_canvas(pygame.mouse.get_pos())
        self.draw()
        if self.fade > 0:
            veil = pygame.Surface((W, H))
            veil.set_alpha(int(self.fade))
            self.ui.surface.blit(veil, (0, 0))
            self.fade -= 700 * dt
        v = self.view()
        self.window.fill((0, 0, 0))
        self.window.blit(pygame.transform.smoothscale(self.ui.surface, v.size), v)
        pygame.display.flip()

    def run(self):
        clock = pygame.time.Clock()
        while self.running:
            self.step(min(clock.tick(60) / 1000, 0.1))
        pygame.quit()
        sys.exit()
