// Decides whether the mouth is open.
const OPEN_THRESHOLD = 0.35;
const CLOSE_THRESHOLD = 0.2;

export function mouthRatio(landmarks, w, h) {
  const distance = (a, b) =>
    Math.hypot((landmarks[a].x - landmarks[b].x) * w,
               (landmarks[a].y - landmarks[b].y) * h);
  return distance(13, 14) / distance(61, 291);
}

export function updateState(isOpen, ratio) {
  if (ratio > OPEN_THRESHOLD) return true;
  if (ratio < CLOSE_THRESHOLD) return false;
  return isOpen; // in between: keep the previous state
}
