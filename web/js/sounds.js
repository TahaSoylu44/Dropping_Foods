// Plays a sound for each game event.
const sounds = {};
for (const name of ["eat", "bomb", "missed", "game_over"]) {
  sounds[name] = new Audio(`assets/sounds/${name}.wav`);
}

export function play(name) {
  const sound = sounds[name];
  sound.currentTime = 0; // restart instead of stacking
  sound.play().catch(() => {}); // the game goes on without sound
}
