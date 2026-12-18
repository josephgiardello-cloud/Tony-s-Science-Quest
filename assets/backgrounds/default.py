"""Default background placeholder."""


def draw(screen, size):
    """Draw a simple blue sky background."""
    screen.fill((135, 206, 235))  # Sky blue


if __name__ == "__main__":
    import pygame

    pygame.init()
    screen = pygame.display.set_mode(size)
    draw(screen, size)
    pygame.quit()
