"""Kindergarten background placeholder."""


def draw(screen, size):
    """Draw a simple colorful background for kindergarten."""
    screen.fill((255, 248, 220))  # Light yellow/green


if __name__ == "__main__":
    import pygame

    pygame.init()
    screen = pygame.display.set_mode((1100, 720))
    draw(screen, (1100, 720))
    pygame.quit()
