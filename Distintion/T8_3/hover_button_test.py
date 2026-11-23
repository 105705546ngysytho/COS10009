import pygame

WIN_WIDTH = 640
WIN_HEIGHT = 400

WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)
RED = (255, 0, 0)

btnX = 50
btnY = 50
btnWidth = 100
btnHeight = 50

tests = [
    ("Test 1", 75, 75),
    ("Test 2", 75, 10),
    ("Test 3", 125, 75),
    ("Test 4", 10, 75),
    ("Test 5", 150, 100)
]


def mouse_over_button(mouse_x, mouse_y):
    return (
        mouse_x >= btnX
        and mouse_x < btnX + btnWidth
        and mouse_y >= btnY
        and mouse_y < btnY + btnHeight
    )


def main():
    pygame.init()

    screen = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
    pygame.display.set_caption("Hover Button Test")

    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 22)

    running = True
    test_index = 0

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT:
                    test_index = (test_index + 1) % len(tests)

                if event.key == pygame.K_LEFT:
                    test_index = (test_index - 1) % len(tests)

        test_name, mouse_x, mouse_y = tests[test_index]

        answer = mouse_over_button(mouse_x, mouse_y)

        if answer:
            screen.fill(YELLOW)
        else:
            screen.fill(WHITE)

        # Draw button
        pygame.draw.rect(
            screen,
            BLACK,
            (btnX - 3, btnY - 3, btnWidth + 6, btnHeight + 6)
        )

        pygame.draw.rect(
            screen,
            GREEN,
            (btnX, btnY, btnWidth, btnHeight)
        )

        text = font.render("Click me", True, BLACK)
        screen.blit(text, (60, 65))

        # Show test information
        test_text = font.render(test_name, True, BLACK)
        screen.blit(test_text, (250, 50))

        result = "TRUE" if answer else "FALSE"
        result_text = font.render(f"Answer: {result}", True, BLACK)
        screen.blit(result_text, (250, 80))

        # Show test mouse position
        pygame.draw.circle(screen, RED, (mouse_x, mouse_y), 5)

        x_text = font.render(f"mouse_x: {mouse_x}", True, BLACK)
        y_text = font.render(f"mouse_y: {mouse_y}", True, BLACK)

        screen.blit(x_text, (10, 370))
        screen.blit(y_text, (170, 370))

        # Instructions
        instruction = font.render(
            "Press LEFT / RIGHT to change test",
            True,
            BLACK
        )
        screen.blit(instruction, (200, 370))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()