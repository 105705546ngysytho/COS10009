from pathlib import Path
import time
import pygame


def draw_text(surface, text, size, color, x, y):
    font = pygame.font.Font(None, size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(center=(x, y))
    surface.blit(text_surface, text_rect)


pygame.init()

WINDOW_SCALE = 4
window = pygame.display.set_mode((200 * WINDOW_SCALE, 130 * WINDOW_SCALE))
screen = pygame.Surface((200, 130)).convert()

pygame.display.set_caption("8.2C Pygame Game Cycle")

clock = pygame.time.Clock()
running = True
dt = 0.0

BLACK = (0, 0, 0)
CYAN = (0, 255, 255)

shape_x = 0
cycle_count = 0

image_path = Path(__file__).resolve().parent / "media" / "earth.png"

try:
    background_image = pygame.image.load(str(image_path)).convert()
except (pygame.error, OSError) as error:
    print(f"Error loading image: {error}")
    background_image = None

while running:
    # 1. Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if not running:
        break

    # 2. Update game state
    cycle_count += 1
    shape_x += 10

    # Return to the left when reaching the right edge
    if shape_x > 150:
        shape_x = 0

    time.sleep(1)

    # 3. Draw
    screen.fill("purple")

    if background_image is not None:
        screen.blit(background_image, (0, 0))

    pygame.draw.rect(screen, CYAN, (shape_x, 30, 50, 50))

    draw_text(
        screen,
        f"Cycle count: {cycle_count}",
        20,
        BLACK,
        100,
        10
    )

    # 4. Update display
    window.blit(
        pygame.transform.scale(screen, window.get_size()),
        (0, 0)
    )

    pygame.display.flip()

    # 5. Control frame rate
    dt = clock.tick(60) / 1000

pygame.quit()