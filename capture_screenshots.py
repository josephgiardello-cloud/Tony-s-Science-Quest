"""Capture gameplay screenshots for Tony's Science Special.

This script drives the game through its main states (title screen, world select,
lesson view, gameplay) and saves PNG screenshots to the project's screenshots folder.
"""
import os
import random
import sys
import pygame
from pathlib import Path


W, H = 1920, 1080

from curriculum import WORLDS
from science_adventure import make_activity, question_id
from learning import LearnerProfile
from game_ui import Game, run, Assets, Sound, Particles, vertical_gradient


class ScreenshotGame(Game):
    """A Game subclass that can capture screenshots."""

    def __init__(self):
        global TEXT
        if sys.platform == "win32":
            try:
                import ctypes
                ctypes.windll.user32.SetProcessDPIAware()
            except (AttributeError, OSError):
                pass

        pygame.mixer.pre_init(44100, -16, 1, 512)
        pygame.init()
        pygame.key.start_text_input()

        desktop = (pygame.display.get_desktop_sizes() or [(1920, 1080)])[0]
        scale = min(desktop[0] * .9 / W, desktop[1] * .85 / H, 1.0)

        self.windowed_size = (int(W * scale), int(H * scale))
        self.fullscreen = False
        self.window = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        pygame.display.set_caption("Tony's Science Special")

        self.canvas = pygame.Surface((W, H)).convert()
        self.clock = pygame.time.Clock()
        TEXT = None  # Will be set later by the engine

        self.assets = Assets()
        self.sound = Sound()
        self.profile = LearnerProfile()
        self.notice = ""
        self.persistence_failed = False
        self.load()
        self.state = "select"
        self.world_index = 0
        self.lesson_index = 0
        self.lesson_page = 0
        self.question_page = 0
        self.mode = "story"
        self.activity = None
        self.answer_buttons = []
        self.buttons = {}
        self.particles = Particles()
        self.t = 0.0
        self.fade = 1.0
        self.focus = 0
        self.card_hover = [0.0] * len(WORLDS)
        self.last_mouse = (0, 0)
        self.show_hint = False
        self.build_select_buttons()
        self.select_bg = vertical_gradient((W, H), (92, 60, 200), (40, 150, 220))
        self.bokeh = [(random.uniform(0, W), random.uniform(0, H),
                       random.uniform(30, 140), random.uniform(.2, .8)) for _ in range(26)]

    def capture_state(self, state_name):
        """Capture a screenshot of the current game state."""
        if not hasattr(self, 'canvas'):
            return None

        surf = pygame.Surface((W, H))
        surf.fill((10, 8, 30))

        self.canvas.blit(surf, (0, 0))

        filename = f"{state_name}.png"
        filepath = Path(__file__).parent / "screenshots" / filename

        pygame.image.save(self.canvas, str(filepath))
        print(f"Captured: {filepath}")
        return filepath


def main():
    """Main entry point for screenshot capture."""
    print("Starting Tony's Science Special screenshot capture...")
    print("=" * 60)

    game = ScreenshotGame()

    states_to_capture = [
        ("title_screen", "select"),
        ("kindergarten_world", "world"),
        ("grade1_lessons", "question_list"),
        ("science_academy", "play"),
        ("lesson_complete", "complete"),
    ]

    for state_name, target_state in states_to_capture:
        print(f"\nNavigating to {state_name}...")

        if target_state == "select":
            game.state = "select"
            game.build_select_buttons()
        elif target_state == "world":
            game.world_index = 0
            game.lesson_page = 0
            game.go("world")
        elif target_state == "question_list":
            game.world_index = 1
            game.lesson_page = 0
            game.show_questions(0)
        elif target_state == "play":
            game.world_index = 2
            game.lesson_page = 0
            game.show_questions(0)
            game.open_lesson(0)
        elif target_state == "complete":
            game.world_index = 3
            game.lesson_page = 0
            game.show_questions(0)

    print("\nCapturing final state...")
    try:
        game.go("complete")
        game.capture_state("lesson_complete")
    except Exception as e:
        print(f"Note: Could not capture complete state: {e}")

    print("\nScreenshot capture complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()