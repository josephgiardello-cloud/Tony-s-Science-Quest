"""Pygame front end for Tony's Science Special."""
from __future__ import annotations

import array
import json
import math
import os
import random
import subprocess
import sys
import tempfile
from dataclasses import asdict
from pathlib import Path

import pygame

from curriculum import WORLDS
from learning import LearnerProfile, PracticeAttempt
from science_adventure import (
    STORY_GOAL, StoryActivity, make_activity, make_story_activity, question_id, retired_question_id, skill_id,
    story_chapter, story_scene, story_update,
)

W, H = 1920, 1080
FPS = 60
INK = (46, 36, 88)
WHITE = (255, 255, 255)
GREEN = (46, 196, 96)
GOLD = (255, 204, 51)
GOLD_DARK = (232, 146, 20)
ANSWER_COLORS = ((255, 104, 120), (64, 156, 255), (255, 178, 36), (150, 104, 248))
CONFETTI = ((255, 92, 120), (255, 204, 51), (64, 156, 255), (46, 196, 96), (170, 110, 250), (255, 140, 60))
BUDDY_MESSAGES = (
    "Let's explore together!",
    "Curiosity is your superpower!",
    "It's okay to take your time.",
    "Scientists learn by trying!",
)
FONT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "fonts", "Fredoka-SemiBold.ttf")
SAVE_PATH = os.path.join(os.path.expanduser("~"), ".tonys_science_special.json")

TEXT = None


def lighten(color, amount):
    return tuple(min(255, int(v + (255 - v) * amount)) for v in color[:3])


def darken(color, amount):
    return tuple(max(0, int(v * (1 - amount))) for v in color[:3])


def vertical_gradient(size, top, bottom):
    surf = pygame.Surface(size)
    for y in range(size[1]):
        k = y / max(1, size[1] - 1)
        pygame.draw.line(surf, tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)),
                         (0, y), (size[0], y))
    return surf


def alpha_gradient(size, color, top_alpha, bottom_alpha):
    surf = pygame.Surface(size, pygame.SRCALPHA)
    for y in range(size[1]):
        k = y / max(1, size[1] - 1)
        pygame.draw.line(surf, (*color, int(top_alpha + (bottom_alpha - top_alpha) * k)),
                         (0, y), (size[0], y))
    return surf


def panel(surface, rect, color, radius, alpha=255, border=0, border_color=WHITE):
    rect = pygame.Rect(rect)
    if alpha == 255 and not border:
        pygame.draw.rect(surface, color, rect, border_radius=radius)
        return
    temp = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(temp, (*color[:3], alpha), temp.get_rect(), border_radius=radius)
    if border:
        pygame.draw.rect(temp, (*border_color[:3], alpha), temp.get_rect(), border, border_radius=radius)
    surface.blit(temp, rect)


def draw_shadow(surface, rect, radius=30, offset=(0, 14), alpha=90):
    pad = 40
    shadow = pygame.Surface((rect.w + pad * 2, rect.h + pad * 2), pygame.SRCALPHA)
    pygame.draw.rect(shadow, (20, 10, 50, alpha),
                     (pad, pad, rect.w, rect.h), border_radius=radius)
    shadow = pygame.transform.smoothscale(shadow, (rect.w + pad * 2, rect.h + pad * 2))
    surface.blit(shadow, (rect.x - pad + offset[0], rect.y - pad + offset[1]))


def star_points(cx, cy, outer, inner=None, rotation=-math.pi / 2):
    inner = outer * 0.48 if inner is None else inner
    points = []
    for i in range(10):
        radius = outer if i % 2 == 0 else inner
        angle = rotation + i * math.pi / 5
        points.append((cx + math.cos(angle) * radius, cy + math.sin(angle) * radius))
    return points


def draw_star(surface, center, radius, color=GOLD, outline=GOLD_DARK, width=0):
    points = star_points(center[0], center[1], radius)
    pygame.draw.polygon(surface, color, points)
    if outline and not width:
        pygame.draw.polygon(surface, outline, points, max(2, int(radius / 9)))


class Text:
    def __init__(self):
        self.fonts = {}
        self.cache = {}

    def font(self, size):
        font = self.fonts.get(size)
        if font is None:
            try:
                font = pygame.font.Font(FONT_PATH, size)
            except (OSError, pygame.error):
                font = pygame.font.SysFont("comicsansms,segoeui,arial", size, bold=True)
            self.fonts[size] = font
        return font

    def width(self, text, size):
        return self.font(size).size(text)[0]

    def wrap(self, text, size, max_width):
        words = str(text).split()
        lines = []
        line = ""
        for word in words:
            test = f"{line} {word}".strip()
            if line and self.width(test, size) > max_width:
                lines.append(line)
                line = word
            else:
                line = test
        if line:
            lines.append(line)
        return lines or [""]

    def fit(self, text, sizes, max_width, max_height, spacing=1.18):
        for size in sizes:
            lines = self.wrap(text, size, max_width)
            height = len(lines) * int(size * spacing)
            if height <= max_height and all(self.width(line, size) <= max_width for line in lines):
                return size, lines
        size = 1
        return size, self.wrap(text, size, max_width)

    def render(self, text, size, color, outline=0, outline_color=INK):
        key = (str(text), size, color, outline, outline_color)
        surf = self.cache.get(key)
        if surf is not None:
            return surf
        body = self.font(size).render(str(text), True, color)
        if outline:
            edge = self.font(size).render(str(text), True, outline_color)
            pad = outline + 2
            surf = pygame.Surface((body.get_width() + pad * 2, body.get_height() + pad * 2),
                                  pygame.SRCALPHA)
            for dx in range(-outline, outline + 1):
                for dy in range(-outline, outline + 1):
                    surf.blit(edge, (pad + dx, pad + dy))
            surf.blit(body, (pad, pad))
        else:
            surf = body
        if len(self.cache) > 900:
            self.cache.clear()
        self.cache[key] = surf
        return surf


def blit_text(surface, text, size, color, pos, anchor="center", outline=0, outline_color=INK):
    surf = TEXT.render(text, size, color, outline, outline_color)
    rect = surf.get_rect(**{anchor: (int(pos[0]), int(pos[1]))})
    surface.blit(surf, rect)
    return rect


class Button:
    def __init__(self, rect, label="", color=GREEN, text_color=WHITE, size=52,
                 icon=None, radius=None, key_label=None):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.color = color
        self.text_color = text_color
        self.size = size
        self.icon = icon
        self.radius = radius if radius is not None else 34
        self.key_label = key_label
        self.enabled = True
        self.state = None
        self.hover = 0.0
        self.pulse = False

    def update(self, dt, mouse):
        target = 1.0 if self.enabled and self.rect.collidepoint(mouse) else 0.0
        self.hover += (target - self.hover) * min(1.0, dt * 14)

    def hit(self, pos):
        return self.enabled and self.rect.collidepoint(pos)

    def draw(self, surface, t):
        rect = self.rect.copy()
        lift = int(self.hover * 6)
        rect.y -= lift
        if self.pulse and self.enabled:
            rect.inflate_ip(int((math.sin(t * 5) + 1) * 5), int((math.sin(t * 5) + 1) * 3))
        base = GREEN if self.state == "correct" else ((196, 192, 210) if self.state == "wrong" else self.color)
        face = lighten(base, 0.14 * self.hover)
        draw_shadow(surface, rect, self.radius, offset=(0, 12 + lift), alpha=80)
        pygame.draw.rect(surface, darken(base, 0.28), rect.move(0, 9), border_radius=self.radius)
        pygame.draw.rect(surface, face, rect, border_radius=self.radius)
        if self.hover > 0.05:
            pygame.draw.rect(surface, WHITE, rect, 5, border_radius=self.radius)
        if self.key_label:
            badge = pygame.Rect(rect.x + 18, rect.y + rect.h // 2 - 28, 56, 56)
            pygame.draw.circle(surface, darken(base, 0.12), badge.center, 28)
            blit_text(surface, self.key_label, 32, WHITE, badge.center)
        left = rect.x + (100 if self.key_label else 20)
        right = rect.right - 20
        sizes = tuple(range(self.size, 21, -4))
        size, lines = TEXT.fit(self.label, sizes, right - left, rect.h - 16)
        line_h = int(size * 1.18)
        for i, line in enumerate(lines):
            blit_text(surface, line, size, self.text_color,
                      ((left + right) / 2, rect.centery + (i - (len(lines) - 1) / 2) * line_h))


class Particles:
    def __init__(self):
        self.items = []

    def burst(self, pos, count=60):
        for _ in range(count):
            angle = random.uniform(-math.pi, 0)
            speed = random.uniform(300, 800)
            self.items.append({
                "x": pos[0], "y": pos[1],
                "vx": math.cos(angle) * speed, "vy": math.sin(angle) * speed,
                "rot": random.uniform(0, math.tau), "vrot": random.uniform(-10, 10),
                "color": random.choice(CONFETTI), "size": random.uniform(10, 20),
                "life": random.uniform(1.4, 2.4), "age": 0.0,
            })

    def update(self, dt):
        alive = []
        for p in self.items:
            p["age"] += dt
            p["vy"] += 1500 * dt
            p["vx"] *= 1 - 1.4 * dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["rot"] += p["vrot"] * dt
            if p["age"] < p["life"]:
                alive.append(p)
        self.items = alive

    def draw(self, surface):
        for p in self.items:
            c, s = math.cos(p["rot"]), math.sin(p["rot"])
            w, h = p["size"], p["size"] * 0.55
            points = [(p["x"] + dx * c - dy * s, p["y"] + dx * s + dy * c)
                      for dx, dy in ((-w, -h), (w, -h), (w, h), (-w, h))]
            pygame.draw.polygon(surface, p["color"], points)


class Sound:
    def __init__(self):
        self.enabled = True
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(44100, -16, 1, 512)
            frequency, size, channels = pygame.mixer.get_init()
            notes = {
                "click": ((660, .04), (990, .05)),
                "correct": ((523, .08), (659, .08), (784, .08), (1047, .24)),
                "wrong": ((392, .11), (311, .22)),
                "complete": ((523, .12), (659, .12), (784, .12), (1047, .18)),
            }
            for name, tone_list in notes.items():
                samples = array.array("h")
                for hz, duration in tone_list:
                    count = int(frequency * duration)
                    for i in range(count):
                        t = i / frequency
                        envelope = min(1.0, i / (frequency * .006)) * (1 - i / count) ** 1.6
                        value = math.sin(math.tau * hz * t) * .35 * envelope
                        samples.extend([int(value * 26000)] * channels)
                self.sounds[name] = pygame.mixer.Sound(buffer=samples.tobytes())
        except (pygame.error, TypeError):
            self.sounds = {}

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()


class Assets:
    def __init__(self):
        self.backgrounds = {}
        self.characters = {}
        for index, world in enumerate(WORLDS):
            key = f"grade{0 if world.grade == 'K' else world.grade}"
            base = os.path.dirname(os.path.abspath(__file__))
            path = os.path.join(base,
                                "assets", "backgrounds", f"{key}.jpg")
            try:
                image = pygame.image.load(path).convert()
                self.backgrounds[index] = pygame.transform.smoothscale(image, (W, H))
            except (OSError, pygame.error, FileNotFoundError):
                accent = ((88, 196, 120), (240, 168, 60), (240, 110, 130),
                          (60, 170, 220), (255, 140, 50), (120, 90, 210),
                          (70, 130, 200))[index]
                self.backgrounds[index] = vertical_gradient((W, H), lighten(accent, .55), darken(accent, .25))
            char_path = os.path.join(base, "assets", "characters", f"{key}.png")
            try:
                self.characters[index] = pygame.image.load(char_path).convert_alpha()
            except (OSError, pygame.error, FileNotFoundError):
                self.characters[index] = None


class Game:
    CARD_W, CARD_H = 540, 205
    LESSONS_PER_PAGE = 8
    QUESTIONS_PER_PAGE = 6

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
        desktop = (pygame.display.get_desktop_sizes() or [(1280, 720)])[0]
        scale = min(desktop[0] * .9 / W, desktop[1] * .85 / H, 1.0)
        self.windowed_size = (int(W * scale), int(H * scale))
        self.fullscreen = False
        self.window = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        pygame.display.set_caption("Tony's Science Special")
        self.canvas = pygame.Surface((W, H)).convert()
        self.clock = pygame.time.Clock()
        TEXT = Text()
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
        self.answer_focus = 0
        self.story_feedback = ""
        self.streak = 0
        self.best_streak = 0
        self.buddy_message = ""
        self.buddy_time = 0.0
        self.buddy_message_index = 0
        self.celebrate_time = 0.0
        self.build_select_buttons()
        self.select_bg = vertical_gradient((W, H), (92, 60, 200), (40, 150, 220))
        self.bokeh = [(random.uniform(0, W), random.uniform(0, H),
                       random.uniform(30, 140), random.uniform(.2, .8)) for _ in range(26)]

    def load(self):
        path = Path(SAVE_PATH)
        if not path.exists():
            return
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Progress must be a JSON object")
            for field in ("completed", "retry"):
                entries = data.get(field, {})
                if not isinstance(entries, dict) or any(
                    not isinstance(key, str) or not isinstance(values, list)
                    or any(not isinstance(value, str) for value in values)
                    for key, values in entries.items()
                ):
                    raise ValueError(f"Invalid {field} progress")
            stars = data.get("stars", {})
            if not isinstance(stars, dict) or any(
                not isinstance(key, str) or type(value) is not int or value < 0
                for key, value in stars.items()
            ):
                raise ValueError("Invalid stars")
            story_clues = data.get("story_clues", {})
            if not isinstance(story_clues, dict) or any(
                not isinstance(key, str) or not isinstance(values, list)
                or any(not isinstance(value, str) or not value for value in values)
                for key, values in story_clues.items()
            ):
                raise ValueError("Invalid story progress")
            attempts = data.get("attempts", {})
            if not isinstance(attempts, dict):
                raise ValueError("Invalid practice attempts")
            parsed_attempts = {}
            for lesson_id, entries in attempts.items():
                if not isinstance(lesson_id, str) or not isinstance(entries, list):
                    raise ValueError("Invalid practice attempts")
                parsed_attempts[lesson_id] = []
                for entry in entries:
                    if (not isinstance(entry, dict)
                        or set(entry) != {"item_id", "correct", "hint_used", "mode"}
                        or not isinstance(entry["item_id"], str)
                        or not entry["item_id"]
                        or type(entry["correct"]) is not bool
                        or type(entry["hint_used"]) is not bool
                        or entry["mode"] not in ("story", "academy")):
                        raise ValueError("Invalid practice attempt")
                    parsed_attempts[lesson_id].append(PracticeAttempt(**entry))
            for world in WORLDS:
                for index, lesson in enumerate(world.lessons):
                    lesson_id = f"{world.grade}:{index}"
                    legacy = parsed_attempts.pop(lesson_id, [])
                    question_skills = {
                        question_id(question): skill_id(lesson_id, question)
                        for question in lesson.questions
                    }
                    for question in lesson.questions:
                        retired = retired_question_id(question)
                        if retired is not None:
                            question_skills[retired] = skill_id(lesson_id, question)
                    migrated = {}
                    for attempt in legacy:
                        key = question_skills.get(attempt.item_id, lesson_id)
                        migrated.setdefault(key, []).append(attempt)
                    for key, entries in migrated.items():
                        parsed_attempts[key] = entries + parsed_attempts.get(key, [])
                    for question in lesson.questions:
                        retired = retired_question_id(question)
                        if retired is None:
                            continue
                        key = skill_id(lesson_id, question)
                        entries = parsed_attempts.get(key, [])
                        retired_entries = [entry for entry in entries if entry.item_id == retired]
                        if retired_entries:
                            parsed_attempts[key] = [entry for entry in entries if entry.item_id != retired]
                            parsed_attempts.setdefault(f"retired:{key}", []).extend(retired_entries)
            self.profile.completed_items = {key: set(values) for key, values in data.get("completed", {}).items()}
            self.profile.retry_items = {key: set(values) for key, values in data.get("retry", {}).items()}
            self.profile.stars = stars
            self.profile.attempts = parsed_attempts
            self.profile.story_clues = {key: set(values) for key, values in story_clues.items()}
        except (OSError, ValueError, TypeError) as exc:
            self.persistence_failed = True
            self.notice = f"Progress could not be loaded; saving disabled: {exc}"

    def persist(self):
        if self.persistence_failed:
            return
        data = {
            "completed": {key: sorted(values) for key, values in self.profile.completed_items.items()},
            "retry": {key: sorted(values) for key, values in self.profile.retry_items.items()},
            "stars": self.profile.stars,
            "attempts": {key: [asdict(attempt) for attempt in attempts]
                         for key, attempts in self.profile.attempts.items()},
            "story_clues": {key: sorted(values) for key, values in self.profile.story_clues.items()},
        }
        temp_name = None
        try:
            path = Path(SAVE_PATH)
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                             delete=False, suffix=".tmp") as file:
                temp_name = file.name
                json.dump(data, file, indent=2)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temp_name, path)
        except OSError as exc:
            self.notice = f"Progress could not be saved: {exc}"
        finally:
            if temp_name is not None and os.path.exists(temp_name):
                os.unlink(temp_name)

    def card_rect(self, index):
        row, col = divmod(index, 3)
        return pygame.Rect(125 + col * 590, 300 + row * 240, self.CARD_W, self.CARD_H)

    def build_select_buttons(self):
        self.buttons = {
            "story": Button((410, 180, 520, 90), "Story Adventure", (64, 156, 255), size=44),
            "academy": Button((990, 180, 520, 90), "Academy Practice", GREEN, size=44),
        }

    def go(self, state):
        self.state = state
        self.fade = 1.0
        self.buttons = {}
        self.answer_buttons = []
        if state == "select":
            self.build_select_buttons()
        elif state == "intro":
            self.buttons = {
                "back": Button((40, 36, 104, 104), "", WHITE, INK, radius=52),
                "go": Button((1380, 880, 460, 140), "Let's explore!", GREEN, size=64),
            }
        elif state == "world":
            self.buttons = {
                "back": Button((70, 40, 240, 76), "Back", WHITE, INK, size=34),
            }
            lessons = WORLDS[self.world_index].lessons
            start = self.lesson_page * self.LESSONS_PER_PAGE
            for i in range(start, min(start + self.LESSONS_PER_PAGE, len(lessons))):
                row, col = divmod(i - start, 4)
                rect = pygame.Rect(80 + col * 460, 300 + row * 300, 420, 240)
                lesson = lessons[i]
                self.buttons[f"lesson:{i}"] = Button(rect, lesson.title, (64, 156, 255), size=38)
            if self.lesson_page:
                self.buttons["previous"] = Button((540, 925, 300, 75), "Previous", WHITE, INK, size=32)
            if start + self.LESSONS_PER_PAGE < len(lessons):
                self.buttons["next"] = Button((1080, 925, 300, 75), "Next", WHITE, INK, size=32)
        elif state == "question_list":
            self.buttons = {
                "back": Button((70, 40, 240, 76), "Back", WHITE, INK, size=34),
                "start": Button((1300, 930, 480, 90), "Start practice", GREEN, size=40),
            }
            count = len(WORLDS[self.world_index].lessons[self.lesson_index].questions)
            if self.question_page:
                self.buttons["previous"] = Button((390, 930, 300, 75), "Previous", WHITE, INK, size=32)
            if (self.question_page + 1) * self.QUESTIONS_PER_PAGE < count:
                self.buttons["next"] = Button((710, 930, 300, 75), "Next", WHITE, INK, size=32)
        elif state == "play":
            self.buttons = {
                "back": Button((40, 36, 104, 104), "", WHITE, INK, radius=52),
                "hint": Button((1510, 192, 230, 68), "Hint  H", GOLD, INK, size=31),
                "read": Button((1760, 192, 70, 68), "", (120, 200, 255), WHITE, size=32),
            }
            if self.activity.stage == "question":
                self.build_answers()
        elif state == "complete":
            self.buttons = {
                "worlds": Button((960, 860, 420, 110),
                                 "Grades" if self.mode == "story" else "Worlds", GREEN, size=48),
                "lessons": Button((1410, 860, 420, 110),
                                  "Play again" if self.mode == "story" else "More lessons",
                                  (120, 110, 240), size=44),
            }

    def open_world(self, index):
        self.world_index = index
        self.lesson_page = 0
        if self.mode == "story":
            self.activity = make_story_activity(self.profile, index)
            self.show_hint = False
            self.story_feedback = ""
            self.reset_adventure_effects()
            self.go("intro")
        else:
            self.go("world")
        self.sound.play("click")

    def show_questions(self, index):
        self.lesson_index = index
        self.question_page = 0
        self.go("question_list")

    def change_page(self, delta):
        if self.state == "world":
            count = len(WORLDS[self.world_index].lessons)
            pages = max(1, (count + self.LESSONS_PER_PAGE - 1) // self.LESSONS_PER_PAGE)
            self.lesson_page = max(0, min(pages - 1, self.lesson_page + delta))
            self.go("world")
        elif self.state == "question_list":
            count = len(WORLDS[self.world_index].lessons[self.lesson_index].questions)
            pages = max(1, (count + self.QUESTIONS_PER_PAGE - 1) // self.QUESTIONS_PER_PAGE)
            self.question_page = max(0, min(pages - 1, self.question_page + delta))
            self.go("question_list")

    def open_lesson(self, index):
        self.lesson_index = index
        self.activity = make_activity(self.profile, self.world_index, index, self.mode)
        self.show_hint = False
        self.story_feedback = ""
        self.reset_adventure_effects()
        if self.mode == "academy":
            self.go("play")
        else:
            self.go("intro")
        self.sound.play("click")

    def reset_adventure_effects(self):
        self.streak = 0
        self.best_streak = 0
        self.buddy_message = ""
        self.buddy_time = 0.0
        self.celebrate_time = 0.0
        self.particles.items.clear()

    def encourage(self):
        self.buddy_message = BUDDY_MESSAGES[self.buddy_message_index % len(BUDDY_MESSAGES)]
        self.buddy_message_index += 1
        self.buddy_time = 3.5
        self.sound.play("click")

    def build_answers(self):
        self.answer_buttons = []
        self.answer_focus = 0
        question = self.activity.question
        choices = self.activity.display_choices or question.choices
        for i, choice in enumerate(choices):
            rect = pygame.Rect(750, 590 + i * 120, 1000, 95)
            button = Button(rect, choice, ANSWER_COLORS[i % len(ANSWER_COLORS)], size=42,
                            key_label=str(i + 1))
            self.answer_buttons.append(button)

    def to_canvas(self, pos):
        width, height = self.window.get_size()
        scale = min(width / W, height / H)
        x = (pos[0] - (width - W * scale) / 2) / scale
        y = (pos[1] - (height - H * scale) / 2) / scale
        return int(x), int(y)

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.VIDEORESIZE:
            self.window = pygame.display.set_mode(event.size, pygame.RESIZABLE)
        elif event.type == pygame.KEYDOWN:
            return self.handle_key(event.key)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.click(self.to_canvas(event.pos))
        return True

    def handle_key(self, key):
        if key == pygame.K_F11:
            self.fullscreen = not self.fullscreen
            if self.fullscreen:
                self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            else:
                self.window = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
            return True
        if key == pygame.K_ESCAPE:
            if self.state == "select":
                return False
            self.go("world" if self.state == "question_list" else "select")
            return True
        if self.state == "select":
            if key == pygame.K_TAB:
                self.mode = "academy" if self.mode == "story" else "story"
                self.sound.play("click")
            elif key in (pygame.K_RIGHT, pygame.K_d):
                self.focus = (self.focus + 1) % len(WORLDS)
            elif key in (pygame.K_LEFT, pygame.K_a):
                self.focus = (self.focus - 1) % len(WORLDS)
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.focus = (self.focus + 3) % len(WORLDS)
            elif key in (pygame.K_UP, pygame.K_w):
                self.focus = (self.focus - 3) % len(WORLDS)
            elif key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self.open_world(self.focus)
        elif self.state == "world":
            if key in (pygame.K_LEFT, pygame.K_PAGEUP):
                self.change_page(-1)
            elif key in (pygame.K_RIGHT, pygame.K_PAGEDOWN):
                self.change_page(1)
            elif pygame.K_1 <= key <= pygame.K_8:
                index = self.lesson_page * self.LESSONS_PER_PAGE + key - pygame.K_1
                if index < len(WORLDS[self.world_index].lessons):
                    self.show_questions(index)
            elif key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self.show_questions(self.lesson_page * self.LESSONS_PER_PAGE)
        elif self.state == "question_list":
            if key in (pygame.K_LEFT, pygame.K_PAGEUP):
                self.change_page(-1)
            elif key in (pygame.K_RIGHT, pygame.K_PAGEDOWN):
                self.change_page(1)
            elif key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self.open_lesson(self.lesson_index)
        elif self.state == "intro" and key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
            self.go("play")
        elif self.state == "play" and self.activity:
            numbers = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3,
                       pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2, pygame.K_KP4: 3}
            if self.activity.stage == "teaching" and key in (
                    pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self.activity.begin()
                self.build_answers()
                self.go("play")
            elif self.activity.stage == "question" and key in numbers:
                self.choose(numbers[key])
            elif self.activity.stage == "question" and key in (pygame.K_UP, pygame.K_DOWN):
                step = -1 if key == pygame.K_UP else 1
                self.answer_focus = (self.answer_focus + step) % len(self.answer_buttons)
            elif self.activity.stage == "question" and key in (
                    pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self.choose(self.answer_focus)
            elif key == pygame.K_h and self.activity.stage == "question":
                self.show_hint = not self.show_hint
                if self.show_hint:
                    self.activity.hint()
            elif key == pygame.K_r:
                self.read_question()
            elif key == pygame.K_c:
                self.encourage()
            elif self.activity.stage == "feedback" and key in (
                    pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self.advance()
        elif self.state == "complete" and key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
            if self.mode == "story":
                self.open_world(self.world_index)
            else:
                self.go("world")
        return True

    def click(self, pos):
        if self.state == "select":
            for i in range(len(WORLDS)):
                if self.card_rect(i).collidepoint(pos):
                    self.open_world(i)
                    return
            for name, button in self.buttons.items():
                if button.hit(pos):
                    if name in ("story", "academy"):
                        self.mode = name
                        self.sound.play("click")
                    return
        elif self.state == "world":
            for name, button in self.buttons.items():
                if button.hit(pos):
                    if name == "back":
                        self.go("select")
                    elif name.startswith("lesson:"):
                        self.show_questions(int(name.split(":")[1]))
                    elif name in ("previous", "next"):
                        self.change_page(-1 if name == "previous" else 1)
                    return
        elif self.state == "question_list":
            for name, button in self.buttons.items():
                if button.hit(pos):
                    if name == "back":
                        self.go("world")
                    elif name == "start":
                        self.open_lesson(self.lesson_index)
                    elif name in ("previous", "next"):
                        self.change_page(-1 if name == "previous" else 1)
                    return
        elif self.state == "intro":
            for name, button in self.buttons.items():
                if button.hit(pos):
                    if name == "back":
                        self.go("select")
                    elif name == "go":
                        self.go("play")
                    return
        elif self.state == "play":
            for name, button in self.buttons.items():
                if button.hit(pos):
                    if name == "back":
                        self.go("select")
                    elif name == "hint" and self.activity.stage == "question":
                        self.show_hint = not self.show_hint
                        if self.show_hint:
                            self.activity.hint()
                        self.sound.play("click")
                    elif name == "read":
                        self.read_question()
                    elif name == "next" and self.activity.stage == "feedback":
                        self.advance()
                    elif name == "start_rect" and self.activity.stage == "teaching":
                        self.activity.begin()
                        self.build_answers()
                        self.go("play")
                    return
            if self.activity.stage == "question":
                for i, button in enumerate(self.answer_buttons):
                    if button.hit(pos):
                        self.choose(i)
                        return
            if pygame.Rect(55, 330, 555, 455).collidepoint(pos):
                self.encourage()
        elif self.state == "complete":
            for name, button in self.buttons.items():
                if button.hit(pos):
                    if name == "lessons" and self.mode == "story":
                        self.open_world(self.world_index)
                    else:
                        self.go("world" if name == "lessons" else "select")
                    return

    def choose(self, index):
        if self.activity is None or self.activity.stage != "question":
            return
        question = self.activity.question
        choices = self.activity.display_choices or question.choices
        if index < 0 or index >= len(choices):
            return
        choice = choices[index]
        correct = self.activity.answer(choice)
        self.streak = self.streak + 1 if correct else 0
        self.best_streak = max(self.best_streak, self.streak)
        if correct and self.mode == "story":
            grade = WORLDS[self.world_index].grade
            clues = self.profile.story_clues.setdefault(grade, set())
            previous = len(clues)
            clues.add(question_id(question))
            self.story_feedback = story_update(previous, len(clues))
        else:
            self.story_feedback = ""
        for i, button in enumerate(self.answer_buttons):
            button.enabled = False
            if i == index:
                button.state = "correct" if correct else "wrong"
            elif correct and choices[i] == question.answer:
                button.state = "correct"
        self.persist()
        self.sound.play("correct" if correct else "wrong")
        self.buttons["next"] = Button((1420, 870, 360, 110), "Next", GREEN, size=48)
        if correct:
            self.celebrate_time = 0.8
            self.particles.burst((330, 740), 35)
        else:
            self.celebrate_time = 0.0

    def advance(self):
        if self.activity is None:
            return
        self.activity.advance()
        if self.activity.stage == "complete":
            self.persist()
            self.go("complete")
            self.sound.play("complete")
            self.particles.burst((300, 900), 35)
            self.particles.burst((1620, 900), 35)
        else:
            self.show_hint = False
            self.go("play")
            self.sound.play("click")

    def read_question(self):
        if self.activity is None:
            return
        text = self.activity.question.prompt
        if sys.platform == "win32":
            try:
                subprocess.Popen([
                    "powershell", "-NoProfile", "-Command",
                    f"$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;$s.Speak('{text.replace(chr(39), chr(39)*2)}')"
                ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except OSError:
                pass

    def update(self, dt):
        self.t += dt
        self.buddy_time = max(0.0, self.buddy_time - dt)
        self.celebrate_time = max(0.0, self.celebrate_time - dt)
        self.fade = max(0.0, self.fade - dt * 3.2)
        mouse = self.to_canvas(pygame.mouse.get_pos())
        for button in self.buttons.values():
            button.update(dt, mouse)
        for button in self.answer_buttons:
            button.update(dt, mouse)
        if self.state == "select":
            moved = mouse != self.last_mouse
            for i in range(len(WORLDS)):
                if moved and self.card_rect(i).collidepoint(mouse):
                    self.focus = i
                target = 1.0 if i == self.focus else 0.0
                self.card_hover[i] += (target - self.card_hover[i]) * min(1.0, dt * 12)
        self.last_mouse = mouse
        self.particles.update(dt)

    def draw_companion(self, surface, world_index, center, height):
        cx, cy = center
        image = self.assets.characters.get(world_index)
        if image is not None:
            scale = height / max(1, image.get_height())
            dimensions = (max(1, int(image.get_width() * scale)), height)
            character = pygame.transform.smoothscale(image, dimensions)
            bob = int(math.sin(self.t * 2.2) * 8)
            if self.state == "play" and self.celebrate_time:
                bob -= int(math.sin((0.8 - self.celebrate_time) * math.pi / 0.8) * 30)
            surface.blit(character, character.get_rect(bottomleft=(cx - 120, cy + bob)))
            return
        accent = ((88, 196, 120), (240, 168, 60), (240, 110, 130),
                  (60, 170, 220), (255, 140, 50), (120, 90, 210),
                  (70, 130, 200))[world_index]
        bob = int(math.sin(self.t * 2.2) * 8)
        cy += bob
        pygame.draw.ellipse(surface, darken(accent, .18), (cx - height // 3, cy - height // 5,
                                                          height // 1.5, height // 2.2))
        pygame.draw.circle(surface, lighten(accent, .12), (cx, cy - height // 3), height // 4)
        pygame.draw.circle(surface, WHITE, (cx - height // 8, cy - height // 3), height // 16)
        pygame.draw.circle(surface, INK, (cx - height // 8, cy - height // 3), height // 28)
        pygame.draw.circle(surface, WHITE, (cx + height // 8, cy - height // 3), height // 16)
        pygame.draw.circle(surface, INK, (cx + height // 8, cy - height // 3), height // 28)
        pygame.draw.arc(surface, INK, (cx - height // 10, cy - height // 5,
                                       height // 5, height // 12), math.pi * 1.1, math.pi * 1.9, 5)
        pygame.draw.circle(surface, GOLD, (cx + height // 3, cy - height // 2), height // 12)

    def draw_select(self, surface):
        surface.blit(self.select_bg, (0, 0))
        for i, (x, y, r, a) in enumerate(self.bokeh):
            yy = (y - self.t * 12 * a) % (H + 300) - 150
            panel(surface, (x - r, yy - r, r * 2, r * 2), WHITE, int(r), alpha=int(18 + 22 * a))
        blit_text(surface, "Tony's Science Special", 80, GOLD, (960, 85), outline=7)
        blit_text(surface, "Choose a mode (Tab), then choose your grade!", 36, WHITE, (960, 148), outline=3)
        order = sorted(range(len(WORLDS)), key=lambda i: self.card_hover[i])
        for i in order:
            world = WORLDS[i]
            rect = self.card_rect(i)
            hover = self.card_hover[i]
            rect.y -= int(hover * 10)
            accent = ((88, 196, 120), (240, 168, 60), (240, 110, 130),
                      (60, 170, 220), (255, 140, 50), (120, 90, 210),
                      (70, 130, 200))[i]
            card = pygame.Surface((rect.w, rect.h))
            card.blit(pygame.transform.smoothscale(self.assets.backgrounds[i], (rect.w, rect.h)), (0, 0))
            card.blit(alpha_gradient((rect.w, 150), (15, 8, 40), 0, 220), (0, rect.h - 150))
            card = card
            draw_shadow(surface, rect, 32, offset=(0, 16), alpha=110)
            surface.blit(card, rect)
            pygame.draw.rect(surface, lighten(accent, .3) if hover > .3 else WHITE,
                             rect, 7 if hover > .3 else 4, border_radius=32)
            grade = "Kindergarten" if world.grade == "K" else f"Grade {world.grade}"
            mode_label = "STORY" if self.mode == "story" else "ACADEMY"
            pill = pygame.Rect(rect.x + 20, rect.y + 18,
                               TEXT.width(mode_label, 26) + 40, 52)
            pygame.draw.rect(surface, accent, pill, border_radius=26)
            pygame.draw.rect(surface, WHITE, pill, 4, border_radius=26)
            blit_text(surface, mode_label, 26, WHITE, pill.center)
            stars = self.profile.stars.get(f"{world.grade}:*", 0)
            for k in range(3):
                center = (pill.right + 30 + k * 44, pill.centery)
                if k < stars:
                    draw_star(surface, center, 19)
            blit_text(surface, grade, 48, WHITE,
                      (rect.x + 26, rect.bottom - 58), anchor="bottomleft", outline=4)
            blit_text(surface, world.name, 24, (255, 240, 200),
                      (rect.x + 28, rect.bottom - 20), anchor="bottomleft", outline=3)
        for name, button in self.buttons.items():
            button.draw(surface, self.t)
            if name == self.mode:
                pygame.draw.rect(surface, WHITE, button.rect.inflate(10, 10), 5, border_radius=38)

    def draw_world(self, surface):
        world = WORLDS[self.world_index]
        background = pygame.transform.smoothscale(self.assets.backgrounds[self.world_index], (W, H))
        surface.blit(background, (0, 0))
        surface.blit(alpha_gradient((W, 260), (20, 10, 50), 170, 0), (0, 0))
        panel(surface, (40, 140, 1840, 130), (255, 255, 255), 38, alpha=235)
        grade = "Kindergarten" if world.grade == "K" else f"Grade {world.grade}"
        blit_text(surface, f"{grade} - {world.name}", 74, INK, (960, 205))
        if self.mode == "story":
            clues = len(self.profile.story_clues.get(world.grade, set()))
            chapter, _ = story_chapter(clues)
            subtitle = f"{chapter}  |  Beacon discoveries: {min(clues, STORY_GOAL)}/{STORY_GOAL}"
        else:
            subtitle = world.description
        blit_text(surface, subtitle, 32, INK, (960, 250))

        lesson_count = len(world.lessons)
        start = self.lesson_page * self.LESSONS_PER_PAGE
        for i in range(start, min(start + self.LESSONS_PER_PAGE, lesson_count)):
            row, col = divmod(i - start, 4)
            rect = pygame.Rect(80 + col * 460, 300 + row * 300, 420, 240)
            lesson = world.lessons[i]
            completed = self.profile.completed_items.get(f"{world.grade}:{i}", set())
            completed_count = sum(question_id(q) in completed for q in lesson.questions)
            draw_shadow(surface, rect, 28, alpha=90)
            color = (125, 128, 138) if completed_count == len(lesson.questions) else ANSWER_COLORS[i % len(ANSWER_COLORS)]
            pygame.draw.rect(surface, color, rect, border_radius=28)
            pygame.draw.rect(surface, WHITE, rect, 5, border_radius=28)
            size, lines = TEXT.fit(lesson.title, (42, 38, 34, 30), rect.w - 50, 80)
            y = rect.y + 70
            for line in lines:
                blit_text(surface, line, size, WHITE, (rect.centerx, y), outline=2)
                y += int(size * 1.15)
            blit_text(surface, f"{completed_count}/{len(lesson.questions)} completed", 28,
                      (255, 255, 220), (rect.centerx, rect.bottom - 42), outline=2)
        for name, button in self.buttons.items():
            if not name.startswith("lesson:"):
                button.draw(surface, self.t)
        pages = max(1, (lesson_count + self.LESSONS_PER_PAGE - 1) // self.LESSONS_PER_PAGE)
        blit_text(surface, f"Page {self.lesson_page + 1} of {pages}", 30, WHITE, (960, 965), outline=3)

    def draw_question_list(self, surface):
        world = WORLDS[self.world_index]
        lesson = world.lessons[self.lesson_index]
        lesson_id = f"{world.grade}:{self.lesson_index}"
        completed = self.profile.completed_items.get(lesson_id, set())
        surface.blit(self.assets.backgrounds[self.world_index], (0, 0))
        panel(surface, (40, 135, 1840, 755), (255, 253, 247), 38, alpha=245)
        blit_text(surface, lesson.title, 60, INK, (960, 200))
        count = sum(question_id(question) in completed for question in lesson.questions)
        skills = {skill_id(lesson_id, question) for question in lesson.questions}
        mastered = sum(self.profile.practice_mastery(key)[0] for key in skills)
        summary = (f"{count}/{len(lesson.questions)} completed  |  "
                   f"{mastered}/{len(skills)} skill practice targets met")
        blit_text(surface, summary, 28, INK, (960, 255))
        start = self.question_page * self.QUESTIONS_PER_PAGE
        for i, question in enumerate(lesson.questions[start:start + self.QUESTIONS_PER_PAGE], start):
            rect = pygame.Rect(100, 300 + (i - start) * 92, 1720, 78)
            done = question_id(question) in completed
            pygame.draw.rect(surface, (211, 213, 218) if done else (220, 239, 251),
                             rect, border_radius=18)
            target_met, correct, total = self.profile.practice_mastery(skill_id(lesson_id, question))
            status = ("Completed" if done else "Not completed") + f" | {correct}/{total}"
            if target_met:
                status += " target met"
            color = (82, 85, 92) if done else INK
            size, lines = TEXT.fit(f"{i + 1}. {question.prompt}", (32, 28, 24), 1200, 65)
            for line_index, line in enumerate(lines):
                blit_text(surface, line, size, color, (rect.x + 25, rect.centery +
                          (line_index - (len(lines) - 1) / 2) * size * 1.15), anchor="midleft")
            blit_text(surface, status, 26, color, (rect.right - 20, rect.centery), anchor="midright")
        for button in self.buttons.values():
            button.draw(surface, self.t)

    def draw_play(self, surface):
        world = WORLDS[self.world_index]
        surface.blit(pygame.transform.smoothscale(self.assets.backgrounds[self.world_index], (W, H)), (0, 0))
        surface.blit(alpha_gradient((W, 220), (20, 10, 50), 150, 0), (0, 0))
        for i, (x, y) in enumerate(((95, 385), (545, 410), (120, 650), (580, 600))):
            offset = int(math.sin(self.t * 1.4 + i) * 7)
            draw_star(surface, (x, y + offset), 13, (255, 234, 151), WHITE)
        self.particles.draw(surface)
        name = world.name
        pill = pygame.Rect(170, 50, TEXT.width(name, 38) + 60, 76)
        accent = ((88, 196, 120), (240, 168, 60), (240, 110, 130),
                  (60, 170, 220), (255, 140, 50), (120, 90, 210),
                  (70, 130, 200))[self.world_index]
        pygame.draw.rect(surface, accent, pill, border_radius=38)
        pygame.draw.rect(surface, WHITE, pill, 5, border_radius=38)
        blit_text(surface, name, 38, WHITE, pill.center)

        stars = sum(self.profile.stars.values())
        counter = pygame.Rect(1450, 44, 300, 88)
        panel(surface, counter, WHITE, 44)
        pygame.draw.rect(surface, GOLD, counter, 5, border_radius=44)
        draw_star(surface, (counter.x + 52, counter.centery), 30)
        blit_text(surface, str(stars), 54, INK, (counter.x + 100, counter.centery), anchor="midleft")
        for i, question in enumerate(self.activity.questions):
            lesson_id = (self.activity.sources[i][1] if isinstance(self.activity, StoryActivity)
                         else self.activity.lesson_id)
            completed = self.profile.completed_items.get(lesson_id, set())
            if self.activity.question_count > 5:
                center = (650 + i * 75, 95)
                radius = 24
            else:
                center = (750 + i * 95, 95)
                radius = 30
            done = question_id(question) in completed
            pygame.draw.circle(surface, (150, 152, 160) if done else WHITE, center, radius)
            pygame.draw.circle(surface, INK, center, radius, 3)
            blit_text(surface, str(i + 1), 23 if radius == 24 else 27, WHITE if done else INK, center)
            if i == self.activity.index:
                pygame.draw.circle(surface, GOLD, center, radius + 5, 4)

        self.draw_companion(surface, self.world_index, (360, 820), 520)
        panel(surface, (95, 772, 465, 40), (26, 31, 66), 20, alpha=220)
        blit_text(surface, "Click your buddy or press C!", 23, WHITE, (327, 792))
        if self.buddy_time:
            bubble = pygame.Rect(60, 680, 540, 78)
            draw_shadow(surface, bubble, 24, offset=(0, 5), alpha=60)
            panel(surface, bubble, WHITE, 24)
            pygame.draw.rect(surface, GOLD, bubble, 4, border_radius=24)
            size, lines = TEXT.fit(self.buddy_message, (31, 27, 23), bubble.w - 40, 60)
            for i, line in enumerate(lines):
                blit_text(surface, line, size, INK,
                          (bubble.centerx, bubble.centery + (i - (len(lines) - 1) / 2) * size))
        if self.mode == "story":
            count = len(self.profile.story_clues.get(world.grade, set()))
            chapter, objective = story_chapter(count)
            panel(surface, (55, 165, 555, 150), (26, 31, 66), 28, alpha=225)
            blit_text(surface, "DISCOVERY BEACON", 27, WHITE, (85, 188), anchor="topleft")
            for i in range(STORY_GOAL):
                center = (118 + i * 95, 270)
                pygame.draw.line(surface, (110, 125, 150), (center[0] - 25, center[1]),
                                 (center[0] + 25, center[1]), 6)
                if i < count:
                    glow = pygame.Surface((62, 62), pygame.SRCALPHA)
                    pygame.draw.circle(glow, (255, 204, 51, 45), (31, 31),
                                       25 + int(2 * math.sin(self.t * 1.5 + i)))
                    surface.blit(glow, (center[0] - 31, center[1] - 31))
                    draw_star(surface, center, 20)
                else:
                    pygame.draw.circle(surface, (91, 101, 130), center, 20)
                    pygame.draw.circle(surface, WHITE, center, 20, 3)
            mission = pygame.Rect(55, 825, 555, 190)
            panel(surface, mission, (26, 31, 66), 28, alpha=225)
            blit_text(surface, "BEACON MISSION", 25, GOLD, (85, 852), anchor="topleft")
            size, lines = TEXT.fit(chapter, (33, 30, 27), 490, 44)
            blit_text(surface, lines[0], size, WHITE, (85, 890), anchor="topleft")
            size, lines = TEXT.fit(objective, (26, 23, 20), 490, 70)
            for i, line in enumerate(lines):
                blit_text(surface, line, size, WHITE, (85, 935 + i * 27), anchor="topleft")
            if self.streak >= 2:
                panel(surface, (433, 843, 150, 42), GOLD, 21)
                blit_text(surface, f"{self.streak} streak!", 23, INK, (508, 864))

        card = pygame.Rect(680, 170, 1140, 820)
        draw_shadow(surface, card, 44, alpha=110)
        panel(surface, card, (255, 253, 247), 44, alpha=245)
        pygame.draw.rect(surface, WHITE, card, 6, border_radius=44)

        lesson = self.activity.lesson
        tag = pygame.Rect(card.x + 32, card.y + 30, 560, 56)
        pygame.draw.rect(surface, lighten(accent, .78), tag, border_radius=28)
        size, lines = TEXT.fit(lesson.title, (30, 26, 22), tag.w - 24, 46)
        blit_text(surface, lines[0], size, darken(accent, .45), tag.center)

        if self.activity.stage == "teaching":
            blit_text(surface, "Let's learn together!", 62, INK, (card.centerx, card.y + 170))
            size, lines = TEXT.fit(lesson.teaching, (44, 40, 36, 32), card.w - 100, 300)
            y = card.y + 300
            for line in lines:
                blit_text(surface, line, size, INK, (card.centerx, y))
                y += int(size * 1.18)
            start = pygame.Rect(card.centerx - 220, card.bottom - 180, 440, 110)
            pygame.draw.rect(surface, GREEN, start, border_radius=30)
            blit_text(surface, "Start practice", 44, WHITE, start.center)
            self.buttons["start_rect"] = Button(start, "", GREEN)
        elif self.activity.stage in ("question", "feedback"):
            question = self.activity.question
            label = f"Question {self.activity.index + 1} of {self.activity.question_count}"
            blit_text(surface, label, 24, (110, 100, 140), (1490, card.y + 58),
                      anchor="midright")
            size, lines = TEXT.fit(question.prompt, (55, 50, 46, 42, 38, 34), card.w - 100, 170)
            y = card.y + 155
            for line in lines:
                blit_text(surface, line, size, INK, (card.centerx, y))
                y += int(size * 1.18)

            if self.show_hint:
                panel(surface, (card.x + 70, card.y + 300, card.w - 140, 100),
                      (255, 244, 199), 24)
                size, lines = TEXT.fit(f"Hint: {question.hint}", (32, 28, 24), card.w - 190, 80)
                for i, line in enumerate(lines):
                    blit_text(surface, line, size, INK,
                              (card.centerx, card.y + 350 + (i - (len(lines) - 1) / 2) * size * 1.15))

            if self.activity.stage == "feedback":
                good = self.activity.feedback.startswith("Correct")
                area = pygame.Rect(card.x + 70, card.y + 425, card.w - 140, 250)
                panel(surface, area, (222, 248, 228) if good else (255, 241, 214), 28)
                pygame.draw.rect(surface, GREEN if good else GOLD_DARK, area, 5, border_radius=28)
                blit_text(surface, "Discovery found!" if good else "Let's investigate!", 45,
                          GREEN if good else darken(GOLD_DARK, .3),
                          (area.centerx, area.y + 55))
                message = ((self.story_feedback or "That's right!") if good else
                           f"The answer is {question.answer}. {question.hint}")
                size, lines = TEXT.fit(message, (34, 30, 26, 22), area.w - 60, 140)
                y = area.y + 115
                for line in lines:
                    blit_text(surface, line, size, INK, (area.centerx, y))
                    y += int(size * 1.15)
            else:
                blit_text(surface, "Choose an answer  |  1-3 or arrow keys + Enter", 24,
                          (102, 98, 125), (card.centerx, 560))
                for i, button in enumerate(self.answer_buttons):
                    button.draw(surface, self.t)
                    if i == self.answer_focus:
                        pygame.draw.rect(surface, INK, button.rect.inflate(10, 10), 4, border_radius=36)

        elif self.activity.stage == "complete":
            blit_text(surface, "Practice Complete!", 74, GREEN, (card.centerx, card.y + 180))
            earned = self.activity.earned
            count = self.activity.question_count
            blit_text(surface, f"You earned {earned} of {count} stars", 44, INK,
                      (card.centerx, card.y + 300))

        for name, button in self.buttons.items():
            if name != "start_rect":
                if name == "back":
                    pygame.draw.circle(surface, WHITE, button.rect.center, 52)
                    pygame.draw.polygon(surface, INK, [
                        (button.rect.centerx - 18, button.rect.centery),
                        (button.rect.centerx + 18, button.rect.centery - 30),
                        (button.rect.centerx + 18, button.rect.centery + 30),
                    ])
                elif name == "read":
                    pygame.draw.circle(surface, (120, 200, 255), button.rect.center, 38)
                    blit_text(surface, "R", 34, WHITE, button.rect.center)
                else:
                    button.draw(surface, self.t)

    def draw_intro(self, surface):
        world = WORLDS[self.world_index]
        surface.blit(pygame.transform.smoothscale(self.assets.backgrounds[self.world_index], (W, H)), (0, 0))
        surface.blit(alpha_gradient((W, 460), (20, 10, 50), 150, 190), (0, H - 460))
        blit_text(surface, world.name, 110, WHITE, (960, 110), outline=8)
        grade = "Kindergarten" if world.grade == "K" else f"Grade {world.grade}"
        pill = pygame.Rect(0, 0, TEXT.width(grade, 36) + 60, 60)
        pill.center = (960, 205)
        accent = ((88, 196, 120), (240, 168, 60), (240, 110, 130),
                  (60, 170, 220), (255, 140, 50), (120, 90, 210),
                  (70, 130, 200))[self.world_index]
        pygame.draw.rect(surface, accent, pill, border_radius=30)
        pygame.draw.rect(surface, WHITE, pill, 4, border_radius=30)
        blit_text(surface, grade, 36, WHITE, pill.center)
        self.draw_companion(surface, self.world_index, (470, 1050), 740)
        card = pygame.Rect(900, 300, 940, 420)
        panel(surface, card, (255, 253, 247), 38, alpha=245)
        pygame.draw.rect(surface, WHITE, card, 5, border_radius=38)
        lesson = self.activity.lesson
        count = len(self.profile.story_clues.get(world.grade, set()))
        chapter, _ = story_chapter(count)
        blit_text(surface, chapter, 34, darken(accent, .4), (card.centerx, card.y + 50))
        topic = "science across this grade" if isinstance(self.activity, StoryActivity) else lesson.title
        story = story_scene(count, world.name, topic)
        size, lines = TEXT.fit(story, (43, 39, 35, 31, 27), card.w - 100, 260)
        y = card.y + 115
        for line in lines:
            blit_text(surface, line, size, INK, (card.centerx, y))
            y += int(size * 1.18)
        subtitle = f"Beacon discoveries: {min(count, STORY_GOAL)}/{STORY_GOAL}"
        if isinstance(self.activity, StoryActivity):
            subtitle += f"  |  {self.activity.question_count} mixed questions"
        blit_text(surface, subtitle, 30, (110, 100, 140),
                  (card.centerx, card.bottom - 50))
        for button in self.buttons.values():
            button.draw(surface, self.t)
        back = self.buttons["back"].rect
        pygame.draw.polygon(surface, INK, [
            (back.centerx - 18, back.centery),
            (back.centerx + 18, back.centery - 30),
            (back.centerx + 18, back.centery + 30),
        ])

    def draw_complete(self, surface):
        world = WORLDS[self.world_index]
        surface.blit(pygame.transform.smoothscale(self.assets.backgrounds[self.world_index], (W, H)), (0, 0))
        panel(surface, (0, 0, W, H), (20, 10, 50), 0, alpha=120)
        self.particles.draw(surface)
        card = pygame.Rect(430, 150, 1060, 720)
        draw_shadow(surface, card, 50, alpha=120)
        panel(surface, card, (255, 253, 247), 50)
        pygame.draw.rect(surface, GOLD, card, 8, border_radius=50)
        title = "Mission report" if self.mode == "story" else "Lesson Complete!"
        blit_text(surface, title, 86, GOLD, (card.centerx, card.y + 100), outline=6)
        earned = self.activity.earned
        count = max(1, self.activity.question_count)
        spacing = min(120, 880 // count)
        radius = min(70, spacing // 2 - 4)
        for k in range(count):
            center = (card.centerx + (k - (count - 1) / 2) * spacing, card.y + 300)
            if k < earned:
                draw_star(surface, center, radius)
            else:
                pygame.draw.polygon(surface, (220, 214, 232), star_points(*center, radius), 4)
        if self.best_streak >= 2:
            blit_text(surface, f"Best science streak: {self.best_streak}", 31,
                      darken(GOLD_DARK, .2), (card.centerx, card.y + 390))
        blit_text(surface, f"{earned} of {count} stars", 56, INK,
                  (card.centerx, card.y + 470))
        if self.mode == "story":
            count = len(self.profile.story_clues.get(world.grade, set()))
            chapter, objective = story_chapter(count)
            blit_text(surface, f"{chapter}  |  {min(count, STORY_GOAL)}/{STORY_GOAL}", 34,
                      darken(GOLD_DARK, .2), (card.centerx, card.y + 540))
            size, lines = TEXT.fit(objective, (30, 27, 24), card.w - 90, 75)
            for i, line in enumerate(lines):
                blit_text(surface, line, size, INK, (card.centerx, card.y + 600 + i * size))
        else:
            blit_text(surface, world.name, 42, darken(GOLD_DARK, .2),
                      (card.centerx, card.y + 540))
        for button in self.buttons.values():
            button.draw(surface, self.t)

    def draw(self):
        if self.state == "select":
            self.draw_select(self.canvas)
        elif self.state == "world":
            self.draw_world(self.canvas)
        elif self.state == "question_list":
            self.draw_question_list(self.canvas)
        elif self.state == "intro":
            self.draw_intro(self.canvas)
        elif self.state == "play":
            self.draw_play(self.canvas)
        elif self.state == "complete":
            self.draw_complete(self.canvas)
        if self.notice:
            blit_text(self.canvas, self.notice, 28, RED if "could" in self.notice else INK,
                      (960, 1040), outline=2)

    def present(self):
        scale = min(self.window.get_width() / W, self.window.get_height() / H)
        scaled = pygame.transform.smoothscale(self.canvas,
                                              (int(W * scale), int(H * scale)))
        self.window.fill((10, 8, 30))
        self.window.blit(scaled, ((self.window.get_width() - scaled.get_width()) // 2,
                                  (self.window.get_height() - scaled.get_height()) // 2))
        pygame.display.flip()

    def loop(self):
        running = True
        while running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            for event in pygame.event.get():
                if self.handle_event(event) is False:
                    running = False
            self.update(dt)
            self.draw()
            self.present()
        self.persist()
        pygame.quit()


RED = (153, 43, 43)


def run():
    Game().loop()


if __name__ == "__main__":
    run()
