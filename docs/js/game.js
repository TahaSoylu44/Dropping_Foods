// Game rules. Knows nothing about the camera, drawing or sound.
export const FOODS = ["cake", "cupcake", "donut", "cookie", "watermelon", "apple",
  "apricot", "strawberry", "banana", "grapes", "cherry", "pizza"];

const BOMB_CHANCE = 0.25;
const FIRST_LEVEL_SCORE = 5; // levels start at 5, 10, 20, 40, 80... points
const FALL_SPEED = 220;      // pixels / second
const SPEED_FACTOR = 1.15;
const MAX_SPEED = 400;
const SPAWN_EVERY = 1.2;     // seconds
const SPAWN_FACTOR = 0.85;
const MIN_SPAWN_EVERY = 0.6;
export const MAX_MISSED = 10;
const HIT_RADIUS = 55;
const LIVES = 3;

export class Game {
  constructor(width, height) {
    this.width = width;
    this.height = height;
    this.reset();
  }

  reset() {
    this.items = [];
    this.score = 0;
    this.lives = LIVES;
    this.missed = 0;
    this.spawnTimer = 0;
    this.events = []; // what happened this frame: {kind, x, y}
  }

  get over() {
    return this.lives <= 0 || this.missed >= MAX_MISSED;
  }

  get level() {
    let level = 0;
    for (let limit = FIRST_LEVEL_SCORE; this.score >= limit; limit *= 2) level++;
    return level;
  }

  get speed() {
    return Math.min(FALL_SPEED * SPEED_FACTOR ** this.level, MAX_SPEED);
  }

  get spawnInterval() {
    return Math.max(SPAWN_EVERY * SPAWN_FACTOR ** this.level, MIN_SPAWN_EVERY);
  }

  update(dt, mouth, isOpen) {
    this.events = [];
    if (this.over) return;

    this.spawnTimer += dt;
    if (this.spawnTimer >= this.spawnInterval) {
      this.spawnTimer = 0;
      this.spawn();
    }

    this.items = this.items.filter((item) => {
      item.y += item.speed * dt;
      if (isOpen && mouth && Math.hypot(mouth.x - item.x, mouth.y - item.y) < HIT_RADIUS) {
        this.eat(item);
        return false;
      }
      if (item.y < this.height + 50) return true;
      if (item.name !== "bomb") {
        this.missed++;
        this.events.push({ kind: "missed", x: item.x, y: this.height });
      }
      return false;
    });
  }

  spawn() {
    const name = Math.random() < BOMB_CHANCE
      ? "bomb"
      : FOODS[Math.floor(Math.random() * FOODS.length)];
    const x = 60 + Math.random() * (this.width - 120);
    this.items.push({ name, x, y: -50, speed: this.speed });
  }

  eat(item) {
    if (item.name === "bomb") this.lives--;
    else this.score++;
    const kind = item.name === "bomb" ? "bomb" : "eat";
    this.events.push({ kind, x: item.x, y: item.y });
  }
}
