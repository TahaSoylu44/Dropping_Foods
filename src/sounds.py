"""Plays a sound for each game event."""
from pathlib import Path

import pygame

SOUND_DIR = Path(__file__).parent.parent / "assets" / "sounds"
NAMES = ["eat", "bomb", "missed", "game_over"]


class Sounds:
    def __init__(self):
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
        except pygame.error as error:
            print("Audio device could not be opened:", error)
            return                      # keep playing without sound
        for name in NAMES:
            self.sounds[name] = pygame.mixer.Sound(str(SOUND_DIR / f"{name}.wav"))

    def play(self, name):
        sound = self.sounds[name] if self.sounds else None
        if sound:
            sound.stop()                # do not stack the same sound
            sound.play()

    def handle(self, events):
        for kind, _, _ in events:
            self.play(kind)
