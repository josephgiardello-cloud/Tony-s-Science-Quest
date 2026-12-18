"""Font utilities for Tony's Science Special."""

import pygame


def font(size):
    """Create a pygame font. Falls back to default if Fredoka is not available."""
    try:
        return pygame.font.Font("assets/fonts/fredoka.ttf", size)
    except (OSError, IOError):
        return pygame.font.SysFont(None, size)
