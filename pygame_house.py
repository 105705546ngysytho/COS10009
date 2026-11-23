import pygame
from math import pi as PI, cos, sin


SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600



WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SKY_BLUE = (135, 206, 235)
GREEN = (60, 220, 60)
DARK_GREEN = (34, 139, 34)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
RED = (220, 50, 30)
BROWN = (139, 69, 19)
YELLOW = (255, 220, 0)
ORANGE = (255, 165, 0)
LIGHT_BLUE = (173, 216, 230)


def draw_cloud(screen, x, y):
    """Draws a cloud using an ellipse and two circles."""
    pygame.draw.ellipse(screen, WHITE, (x, y + 20, 120, 40), 0)
    pygame.draw.circle(screen, WHITE, (x + 35, y + 25), 25, 0)
    pygame.draw.circle(screen, WHITE, (x + 70, y + 20), 30, 0)


def draw_scene(screen):
    """Draws the entire house landscape onto the screen surface."""
    # 1. Sky background
    screen.fill(SKY_BLUE)

    # 2. Sun (circle) with rays (lines)
    sun_center = (680, 100)
    pygame.draw.circle(screen, YELLOW, sun_center, 50, 0)
    for i in range(12):
        angle = i * PI / 6
        start = (sun_center[0] + 65 * cos(angle), sun_center[1] + 65 * sin(angle))
        end = (sun_center[0] + 90 * cos(angle), sun_center[1] + 90 * sin(angle))
        pygame.draw.line(screen, ORANGE, start, end, 4)

    # 3. Clouds (ellipses and circles)
    draw_cloud(screen, 60, 60)
    draw_cloud(screen, 300, 120)

    # 4. Green hill (large ellipse, partly off-screen)
    pygame.draw.ellipse(screen, GREEN, (-100, 380, 1000, 400), 0)

    # 5. House body (rectangle) + outline
    pygame.draw.rect(screen, GRAY, (280, 280, 240, 180), 0)
    pygame.draw.rect(screen, BLACK, (280, 280, 240, 180), 3)

    # 6. Chimney (rectangle)
    pygame.draw.rect(screen, BROWN, (460, 190, 30, 60), 0)
    pygame.draw.rect(screen, BLACK, (460, 190, 30, 60), 3)

    # 7. Roof (triangle / polygon)
    pygame.draw.polygon(screen, RED, [(250, 280), (400, 170), (550, 280)], 0)
    pygame.draw.polygon(screen, BLACK, [(250, 280), (400, 170), (550, 280)], 3)

    # 8. Door (rectangle) + knob (circle)
    pygame.draw.rect(screen, BROWN, (370, 370, 60, 90), 0)
    pygame.draw.circle(screen, YELLOW, (418, 418), 5, 0)

    # 9. Windows (rectangles with cross lines)
    for wx in (305, 445):
        pygame.draw.rect(screen, LIGHT_BLUE, (wx, 320, 50, 50), 0)
        pygame.draw.rect(screen, BLACK, (wx, 320, 50, 50), 3)
        pygame.draw.line(screen, BLACK, (wx + 25, 320), (wx + 25, 370), 3)
        pygame.draw.line(screen, BLACK, (wx, 345), (wx + 50, 345), 3)

    # 10. Path to the door (polygon / trapezoid)
    pygame.draw.polygon(screen, LIGHT_GRAY, [(375, 460), (425, 460), (470, 560), (330, 560)], 0)

    # 11. Tree (rectangle trunk + circles for leaves)
    pygame.draw.rect(screen, BROWN, (110, 380, 30, 100), 0)
    pygame.draw.circle(screen, DARK_GREEN, (125, 350), 55, 0)
    pygame.draw.circle(screen, DARK_GREEN, (90, 385), 35, 0)
    pygame.draw.circle(screen, DARK_GREEN, (160, 385), 35, 0)

    # 12. Birds (arcs)
    for bx, by in ((520, 70), (570, 110), (470, 120)):
        pygame.draw.arc(screen, BLACK, (bx, by, 25, 20), 0, PI, 3)
        pygame.draw.arc(screen, BLACK, (bx + 22, by, 25, 20), 0, PI, 3)


def main():
    """Initializes Pygame, draws the picture, and runs the main event loop."""
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("My House Picture")
    clock = pygame.time.Clock()

    # Draw the picture and update the display
    draw_scene(screen)
    pygame.display.update()

    # Main loop - handles quitting the window
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()