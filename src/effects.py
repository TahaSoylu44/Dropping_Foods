"""Visual effects. Reacts to game events, never changes the rules."""
import random

import pygame

CRUMB_COLORS = [(255, 160, 190), (250, 214, 150), (170, 105, 65), (255, 230, 80)]


class Effects:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.font = pygame.font.Font(None, 56)
        self.reset()

    def reset(self):
        self.texts = []     # [text, color, x, y, time left]
        self.crumbs = []    # [x, y, vx, vy, color, time left]
        self.flash = 0      # time left after a bomb

    def handle(self, events):
        for kind, x, y in events:
            if kind == "eat":
                self.texts.append(["+1", (255, 255, 255), x, y, 0.8])
                for _ in range(14):
                    self.crumbs.append([x, y, random.uniform(-180, 180),
                                        random.uniform(-260, 40),
                                        random.choice(CRUMB_COLORS), 0.6])
            elif kind == "bomb":
                self.flash = 0.4
                self.texts.append(["BOOM!", (255, 170, 30), x, y, 0.8])
            elif kind == "missed":
                self.texts.append(["X", (255, 60, 60), x, y - 30, 0.6])

    def update(self, dt):
        self.flash = max(0, self.flash - dt)
        for text in self.texts:
            text[3] -= 60 * dt          # float upwards
            text[4] -= dt
        for c in self.crumbs:
            c[0] += c[2] * dt
            c[1] += c[3] * dt
            c[3] += 700 * dt            # gravity
            c[5] -= dt
        # drop expired ones
        self.texts = [t for t in self.texts if t[4] > 0]
        self.crumbs = [c for c in self.crumbs if c[5] > 0]

    def shake_offset(self):
        if self.flash <= 0:
            return (0, 0)
        return (random.randint(-10, 10), random.randint(-10, 10))

    def draw(self, screen):
        for x, y, _, _, color, _ in self.crumbs:
            pygame.draw.circle(screen, color, (int(x), int(y)), 5)

        for text, color, x, y, _ in self.texts:
            image = self.font.render(text, True, color)
            screen.blit(image, image.get_rect(center=(x, y)))

        if self.flash > 0:
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((255, 0, 0, int(300 * self.flash)))    # fades out
            screen.blit(overlay, (0, 0))
