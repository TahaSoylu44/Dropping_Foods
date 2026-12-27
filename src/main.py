from pathlib import Path

import cv2
import pygame

from face_tracker import FaceTracker
from game import FOODS, Game
from mouth import mouth_ratio, update_state

ASSETS = Path(__file__).parent.parent / "assets"

def load_images():
    return {
        name: pygame.image.load(ASSETS / f"{name}.png").convert_alpha()
        for name in FOODS + ["bomba"]
    }


def draw_text(screen, font, text, pos):
    screen.blit(font.render(text, True, (0, 0, 0)), (pos[0] + 2, pos[1] + 2))  # gölge
    screen.blit(font.render(text, True, (255, 255, 255)), pos)


def main():
    cap = cv2.VideoCapture(0)
    ok, frame = cap.read()
    if not ok:
        print("Kamera açılamadı")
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

    is_open = False
    mouth_pos = None
    running = True

    while running:
        dt = clock.tick(30) / 1000      # son kareden beri geçen saniye

        # 1) Girdi: pencere olayları
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r and game.over:
                game.reset()

        # 2) Görüntü işleme
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        landmarks = tracker.detect(frame)

        if landmarks:
            is_open = update_state(is_open, mouth_ratio(landmarks, w, h))
            # ağzın merkezi: üst ve alt iç dudağın ortası
            x = (landmarks[13].x + landmarks[14].x) / 2 * w
            y = (landmarks[13].y + landmarks[14].y) / 2 * h
            mouth_pos = (int(x), int(y))
        else:
            mouth_pos = None

        game.update(dt, mouth_pos, is_open)

        # 3) Çizim
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        background = pygame.image.frombuffer(rgb.tobytes(), (w, h), "RGB")
        screen.blit(background, (0, 0))

        if mouth_pos:
            color = (0, 220, 0) if is_open else (220, 0, 0)
            pygame.draw.circle(screen, color, mouth_pos, 30, 4)

        for item in game.items:
            image = images[item.name]
            screen.blit(image, image.get_rect(center=(item.x, item.y)))

        draw_text(screen, font, f"Skor: {game.score}   Can: {game.lives}   Kacan: {game.missed}/10", (20, 20))
        draw_text(screen, font, f"Seviye: {game.level}", (20, 60))
        if game.over:
            draw_text(screen, font, "Oyun bitti! R: tekrar  ESC: cikis", (40, h // 2))

        pygame.display.flip()

    tracker.close()
    cap.release()
    pygame.quit()


if __name__ == "__main__":
    main()
