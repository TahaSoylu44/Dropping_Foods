// Game loop: connects the camera, face tracker, rules, effects and sounds.
import { createFaceTracker } from "./faceTracker.js";
import { mouthRatio, updateState } from "./mouth.js";
import { Game, FOODS, MAX_MISSED } from "./game.js";
import { Effects } from "./effects.js";
import { play } from "./sounds.js";

const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");
const overlay = document.getElementById("overlay");
const message = document.getElementById("message");
const button = document.getElementById("start");
const pauseButton = document.getElementById("pause");

const images = {};
for (const name of [...FOODS, "bomb"]) {
  images[name] = new Image();
  images[name].src = `assets/${name}.png`;
}

const effects = new Effects();
let detect, game, mouth = null, isOpen = false, lastTime = 0;
let best = Number(readBest());
let paused = false;
const showFps = new URLSearchParams(location.search).has("fps");
let fps = 0;

function readBest() {
  try { return localStorage.getItem("best") ?? 0; } catch { return 0; }
}

function saveBest(score) {
  try { localStorage.setItem("best", score); } catch { /* private mode */ }
}

async function setup() {
  const stream = await navigator.mediaDevices.getUserMedia({
    video: { width: 640, height: 480, facingMode: "user" },
  });
  video.srcObject = stream;
  await video.play();
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  detect = await createFaceTracker();
  game = new Game(canvas.width, canvas.height);
  lastTime = performance.now();
  requestAnimationFrame(loop);
}

button.addEventListener("click", async () => {
  button.disabled = true;
  if (paused) {
    setPaused(false);
  } else if (game) {
    game.reset();
    effects.reset();
    overlay.hidden = true;
  } else {
    message.textContent = "Loading...";
    try {
      await setup();
      overlay.hidden = true;
    } catch (error) {
      console.error(error);
      message.textContent = `Could not start: ${error.message}`;
    }
  }
  button.disabled = false;
  pauseButton.disabled = !game;
});

function setPaused(value) {
  // nothing to pause before the game starts or after it ends
  if (!game || game.over) return;
  paused = value;
  overlay.hidden = !paused;
  message.textContent = "Paused";
  button.textContent = "Resume";
  pauseButton.textContent = paused ? "Resume (P)" : "Pause (P)";
}

pauseButton.addEventListener("click", () => {
  setPaused(!paused);
  pauseButton.blur();
});

document.addEventListener("keydown", (event) => {
  if (!event.repeat && (event.code === "KeyP" || event.code === "Escape")) {
    setPaused(!paused);
  }
});

// pause automatically when the player switches to another tab
document.addEventListener("visibilitychange", () => {
  if (document.hidden) setPaused(true);
});

function loop(now) {
  const elapsed = Math.max((now - lastTime) / 1000, 0.001);
  fps += (1 / elapsed - fps) * 0.05; // smoothed, for the counter
  // limit dt so items do not jump after switching tabs
  const dt = Math.min(elapsed, 0.1);
  lastTime = now;
  const { width: w, height: h } = canvas;

  // 1) find the mouth
  const landmarks = detect(video);
  if (landmarks) {
    isOpen = updateState(isOpen, mouthRatio(landmarks, w, h));
    mouth = {
      x: (1 - (landmarks[13].x + landmarks[14].x) / 2) * w, // mirrored
      y: ((landmarks[13].y + landmarks[14].y) / 2) * h,
    };
  } else {
    mouth = null;
  }

  // 2) update the game
  const wasOver = game.over;
  if (overlay.hidden) game.update(dt, mouth, isOpen);
  else game.events = [];
  effects.handle(game.events);
  if (!paused) effects.update(dt); // effects freeze too
  game.events.forEach((event) => play(event.kind));
  if (game.over && !wasOver) finish();

  // 3) draw
  draw(w, h);
  requestAnimationFrame(loop);
}

function finish() {
  play("game_over");
  if (game.score > best) {
    best = game.score;
    saveBest(best);
  }
  message.textContent = `Game over! Score: ${game.score} (best: ${best})`;
  button.textContent = "Play again";
  overlay.hidden = false;
  pauseButton.disabled = true;
}

function draw(w, h) {
  const [dx, dy] = effects.shakeOffset();
  ctx.save();
  ctx.translate(w + dx, dy);
  ctx.scale(-1, 1); // mirror the camera
  ctx.drawImage(video, 0, 0, w, h);
  ctx.restore();

  if (mouth) {
    ctx.strokeStyle = isOpen ? "#0d0" : "#d00";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.arc(mouth.x, mouth.y, 30, 0, Math.PI * 2);
    ctx.stroke();
  }

  for (const item of game.items) {
    ctx.drawImage(images[item.name], item.x - 48, item.y - 48);
  }
  effects.draw(ctx);

  ctx.font = "bold 24px system-ui";
  ctx.textAlign = "left";
  ctx.lineWidth = 4;
  ctx.strokeStyle = "#000";
  ctx.fillStyle = "#fff";
  const lines = [
    `Score: ${game.score}   Lives: ${game.lives}   Missed: ${game.missed}/${MAX_MISSED}`,
    `Level: ${game.level}   Best: ${best}`,
  ];
  if (showFps) lines.push(`FPS: ${Math.round(fps)}`);
  lines.forEach((line, i) => {
    ctx.strokeText(line, 16, 34 + i * 32);
    ctx.fillText(line, 16, 34 + i * 32);
  });
}
