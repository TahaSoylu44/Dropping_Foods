"""Oyun kuralları. Kamerayı ve MediaPipe'ı bilmez."""
import math
import random

FOODS = ["pasta", "kek", "donut"]
BOMB_CHANCE = 0.25      # her 4 nesneden yaklaşık 1'i bomba
FIRST_LEVEL_SCORE = 5   # seviyeler: 5, 10, 20, 40, 80... puanda

FALL_SPEED = 220        # başlangıç hızı (piksel / saniye)
SPEED_FACTOR = 1.15     # her seviyede %15 daha hızlı
MAX_SPEED = 400         # hız bunu geçemez

SPAWN_EVERY = 1.2       # başlangıçta kaç saniyede bir nesne düşer
SPAWN_FACTOR = 0.85     # her seviyede bekleme süresi %15 kısalır
MIN_SPAWN_EVERY = 0.6   # bundan sık nesne düşmez

MAX_MISSED = 10         # bu kadar yemek kaçarsa oyun biter
HIT_RADIUS = 55         # ağız ile nesne merkezi arası mesafe
LIVES = 3


class FallingItem:
    def __init__(self, name, x, speed):
        self.name = name
        self.x = x
        self.y = -50
        self.speed = speed

    def update(self, dt):
        self.y += self.speed * dt


class Game:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.reset()

    def reset(self):
        self.items = []
        self.score = 0
        self.lives = LIVES
        self.spawn_timer = 0
        self.missed = 0

    @property
    def over(self):
        return self.lives <= 0 or self.missed >= MAX_MISSED

    @property
    def level(self):
        level = 0
        threshold = FIRST_LEVEL_SCORE
        while self.score >= threshold:
            level += 1
            threshold *= 2
        return level

    @property
    def speed(self):
        return min(FALL_SPEED * SPEED_FACTOR ** self.level, MAX_SPEED)

    @property
    def spawn_interval(self):
        return max(SPAWN_EVERY * SPAWN_FACTOR ** self.level, MIN_SPAWN_EVERY)

    def update(self, dt, mouth_pos, is_open):
        if self.over:
            return

        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            self.spawn()

        remaining = []
        for item in self.items:
            item.update(dt)
            if is_open and mouth_pos and math.dist(mouth_pos, (item.x, item.y)) < HIT_RADIUS:
                self.eat(item)
            elif item.y < self.height + 50:
                remaining.append(item)
            elif item.name != "bomba":
                self.missed += 1        # yemek ekranın altından çıktı
        self.items = remaining

    def spawn(self):
        name = "bomba" if random.random() < BOMB_CHANCE else random.choice(FOODS)
        self.items.append(FallingItem(name, random.randint(60, self.width - 60), self.speed))

    def eat(self, item):
        if item.name == "bomba":
            self.lives -= 1
        else:
            self.score += 1