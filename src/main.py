from pathlib import Path

import cv2
import pygame

from effects import Effects
from face_tracker import FaceTracker
from game import FOODS, Game
from sounds import Sounds
from mouth import mouth_ratio, update_state

ASSETS = Path(__file__).parent.parent / "assets" / "images"


def load_images():
    return {
        name: pygame.image.load(ASSETS / f"{name}.png").convert_alpha()
        for name in FOODS + ["bomb"]
    }


def draw_text(screen, font, text, pos):
    screen.blit(font.render(text, True, (0, 0, 0)), (pos[0] + 2, pos[1] + 2))  # shadow
    screen.blit(font.render(text, True, (255, 255, 255)), pos)


def main():
    cap = cv2.VideoCapture(0)
    ok, frame = cap.read()
    if not ok:
        print("Could not open the camera")
        cap.release()
        return

    h, w = frame.shape[:2]
    tracker = FaceTracker()

    pygame.init()
    screen = pygame.display.set_mode((w, h))
    pygame.display.set_caption("Dropping Foods")
    clock = pygame.time.Clock()
    images = load_images()
    font = pygame.font.Font(None, 48)
    game = Game(w, h)
    effects = Effects(w, h)
    sounds = Sounds()

    is_open = False
    mouth_pos = None
    running = True

    while running:
        dt = clock.tick(30) / 1000      # seconds since the last frame

        # 1) Input: window events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r and game.over:
                game.reset()
                effects.reset()

        # 2) Image processing
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        landmarks = tracker.detect(frame)

        if landmarks:
            is_open = update_state(is_open, mouth_ratio(landmarks, w, h))
            # mouth center: between the inner lips
            x = (landmarks[13].x + landmarks[14].x) / 2 * w
            y = (landmarks[13].y + landmarks[14].y) / 2 * h
            mouth_pos = (int(x), int(y))
        else:
            mouth_pos = None

        was_over = game.over
        game.update(dt, mouth_pos, is_open)
        sounds.handle(game.events)
        if game.over and not was_over:
            sounds.play("game_over")    # only once
        effects.handle(game.events)
        effects.update(dt)

        # 3) Drawing
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        background = pygame.image.frombuffer(rgb.tobytes(), (w, h), "RGB")
        screen.fill((0, 0, 0))
        screen.blit(background, effects.shake_offset())

        if mouth_pos:
            color = (0, 220, 0) if is_open else (220, 0, 0)
            pygame.draw.circle(screen, color, mouth_pos, 30, 4)

        for item in game.items:
            image = images[item.name]
            screen.blit(image, image.get_rect(center=(item.x, item.y)))

        effects.draw(screen)

        draw_text(screen, font, f"Score: {game.score}   Lives: {game.lives}   Missed: {game.missed}/10", (20, 20))
        draw_text(screen, font, f"Level: {game.level}", (20, 60))

        if game.over:
            shade = pygame.Surface((w, h), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 170))
            screen.blit(shade, (0, 0))
            draw_text(screen, font, f"Game over! Score: {game.score}", (w // 2 - 160, h // 2 - 40))
            draw_text(screen, font, "R: restart   ESC: quit", (w // 2 - 190, h // 2 + 20))

        pygame.display.flip()

    tracker.close()
    cap.release()
    pygame.quit()


if __name__ == "__main__":
    main()
