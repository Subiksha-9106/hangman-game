"""Drawing helpers and synthesized audio."""
import math
from array import array
import pygame

W, H = 1100, 720
WHITE, MUTED = (236, 240, 255), (150, 160, 200)
PURPLE, BLUE = (139, 92, 246), (56, 189, 248)
GREEN, RED = (52, 211, 153), (248, 113, 113)


class Painter:
    def __init__(self):
        self.surface = pygame.Surface((W, H))
        self.fonts, self.glow = {}, {}
        self.background = pygame.Surface((W, H))
        for y in range(H):
            t = y / H
            pygame.draw.line(self.background, (int(16 - 12 * t), int(20 - 16 * t), int(52 - 40 * t)),
                             (0, y), (W, y))

    def text(self, value, size, pos, color=WHITE, center=True):
        if size not in self.fonts:
            self.fonts[size] = pygame.font.SysFont("segoeui,arial", size, bold=size > 26)
        image = self.fonts[size].render(str(value), True, color)
        rect = image.get_rect(**({"center": pos} if center else {"midleft": pos}))
        self.surface.blit(image, rect)

    def panel(self, rect, border=PURPLE, alpha=22):
        rect = pygame.Rect(rect)
        glass = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(glass, (160, 170, 255, alpha), glass.get_rect(), border_radius=14)
        pygame.draw.rect(glass, (*border, 150), glass.get_rect(), 2, border_radius=14)
        self.surface.blit(glass, rect)

    def button(self, rect, label, mouse, enabled=True, color=PURPLE):
        rect = pygame.Rect(rect)
        key = (rect.x, rect.y, label)
        target = 1.0 if enabled and rect.collidepoint(mouse) else 0.0
        level = self.glow.get(key, 0.0)
        level += (target - level) * 0.25
        self.glow[key] = level
        self.panel(rect.inflate(int(8 * level), int(6 * level)), color, int(25 + 90 * level))
        self.text(label, 24 if len(label) > 1 else 30, rect.center, WHITE if enabled else (90, 95, 120))

    def hangman(self, parts):
        """Draw up to 10 parts; a fractional value animates the newest one."""
        lines = [((90, 520), (330, 520)), ((140, 520), (140, 170)), ((140, 170), (300, 170)),
                 ((300, 170), (300, 225)), None, ((300, 285), (300, 390)), ((300, 310), (250, 360)),
                 ((300, 310), (350, 360)), ((300, 390), (260, 460)), ((300, 390), (340, 460))]
        for i, line in enumerate(lines):
            amount = min(1.0, parts - i)
            if amount <= 0:
                break
            color = BLUE if i < 4 else WHITE
            if line is None:
                pygame.draw.arc(self.surface, color, (270, 225, 60, 60), math.pi / 2,
                                math.pi / 2 + math.tau * amount, 6)
            else:
                start, end = pygame.Vector2(line[0]), pygame.Vector2(line[1])
                pygame.draw.line(self.surface, color, start, start.lerp(end, amount), 7)


class Audio:
    """Tones are generated at runtime; silently disabled if no audio device."""
    def __init__(self, settings):
        self.settings, self.sounds, self.music = settings, {}, None
        try:
            pygame.mixer.init(22050, -16, 1, 512)
            tunes = {"click": [600], "good": [660, 880], "bad": [220, 160],
                     "win": [523, 659, 784, 1047], "lose": [392, 330, 262, 196]}
            self.sounds = {k: self.tone(v, 0.09, 0.35) for k, v in tunes.items()}
            self.music = self.tone([131, 165, 196, 165, 110, 131, 165, 131], 0.6, 0.08)
            self.music.play(-1)
            self.apply()
        except pygame.error:
            self.sounds, self.music = {}, None

    def tone(self, notes, seconds, loud):
        rate, _, channels = pygame.mixer.get_init()
        count, data = int(rate * seconds), array("h")
        for note in notes:
            for i in range(count):
                fade = min(1.0, i / 300, (count - i) / 1500)
                value = int(32767 * loud * fade * math.sin(math.tau * note * i / rate))
                data.extend([value] * channels)
        return pygame.mixer.Sound(buffer=data.tobytes())

    def apply(self):
        for sound in self.sounds.values():
            sound.set_volume(self.settings["volume"])
        if self.music:
            self.music.set_volume(self.settings["volume"] if self.settings["music"] else 0)

    def play(self, name):
        if self.settings["sound"] and name in self.sounds:
            self.sounds[name].play()
