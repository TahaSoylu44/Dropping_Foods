"""Game rules. Knows nothing about the camera or MediaPipe."""
import math
import random

FOODS = ["cake", "cupcake", "donut", "cookie", "watermelon", "apple",
         "apricot", "strawberry", "banana", "grapes", "cherry", "pizza"]
BOMB_CHANCE = 0.25        # about 1 in 4 items is a bomb
FIRST_LEVEL_SCORE = 5     # levels start at 5, 10, 20, 40, 80... points

FALL_SPEED = 220          # starting speed (pixels / second)
SPEED_FACTOR = 1.15       # 15% faster on each level
MAX_SPEED = 400

SPAWN_EVERY = 1.2         # seconds between items at the start
SPAWN_FACTOR = 0.85       # the wait gets 15% shorter on each level
MIN_SPAWN_EVERY = 0.6

MAX_MISSED = 10           # game ends after this many missed foods
HIT_RADIUS = 55           # max distance between mouth and item center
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
        self.missed = 0
        self.spawn_timer = 0
        self.events = []      # what happened this frame: (kind, x, y)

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
        self.events = []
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
            elif item.name != "bomb":
                self.missed += 1      # food left the screen
                self.events.append(("missed", item.x, self.height))
        self.items = remaining

    def spawn(self):
        name = "bomb" if random.random() < BOMB_CHANCE else random.choice(FOODS)
        x = random.randint(60, self.width - 60)
        self.items.append(FallingItem(name, x, self.speed))

    def eat(self, item):
        if item.name == "bomb":
            self.lives -= 1
            self.events.append(("bomb", item.x, item.y))
        else:
            self.score += 1
            self.events.append(("eat", item.x, item.y))
