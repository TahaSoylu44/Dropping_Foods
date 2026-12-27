// Visual effects. Reacts to game events, never changes the rules.
const COLORS = ["#ffa0be", "#fad696", "#aa6941", "#ffe650"];
const random = (min, max) => min + Math.random() * (max - min);

export class Effects {
  constructor() {
    this.reset();
  }

  reset() {
    this.texts = [];
    this.crumbs = [];
    this.flash = 0; // time left after a bomb
  }

  handle(events) {
    for (const { kind, x, y } of events) {
      if (kind === "eat") {
        this.texts.push({ text: "+1", color: "#fff", x, y, life: 0.8 });
        for (let i = 0; i < 14; i++) {
          this.crumbs.push({
            x, y, vx: random(-180, 180), vy: random(-260, 40),
            color: COLORS[i % COLORS.length], life: 0.6,
          });
        }
      } else if (kind === "bomb") {
        this.flash = 0.4;
        this.texts.push({ text: "BOOM!", color: "#ffaa1e", x, y, life: 0.8 });
      } else if (kind === "missed") {
        this.texts.push({ text: "X", color: "#ff3c3c", x, y: y - 30, life: 0.6 });
      }
    }
  }

  update(dt) {
    this.flash = Math.max(0, this.flash - dt);
    for (const t of this.texts) {
      t.y -= 60 * dt; // float upwards
      t.life -= dt;
    }
    for (const c of this.crumbs) {
      c.x += c.vx * dt;
      c.y += c.vy * dt;
      c.vy += 700 * dt; // gravity
      c.life -= dt;
    }
    this.texts = this.texts.filter((t) => t.life > 0);
    this.crumbs = this.crumbs.filter((c) => c.life > 0);
  }

  shakeOffset() {
    return this.flash > 0 ? [random(-10, 10), random(-10, 10)] : [0, 0];
  }

  draw(ctx) {
    for (const c of this.crumbs) {
      ctx.fillStyle = c.color;
      ctx.beginPath();
      ctx.arc(c.x, c.y, 5, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.font = "bold 40px system-ui";
    ctx.textAlign = "center";
    for (const t of this.texts) {
      ctx.fillStyle = t.color;
      ctx.fillText(t.text, t.x, t.y);
    }
    if (this.flash > 0) {
      ctx.fillStyle = `rgba(255, 0, 0, ${this.flash})`;
      ctx.fillRect(0, 0, ctx.canvas.width, ctx.canvas.height);
    }
  }
}
