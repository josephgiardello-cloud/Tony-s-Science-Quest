"""A hands-on K-2 scene over the existing guided sunlight investigation."""
from __future__ import annotations

import math
from typing import Literal, Protocol

import pygame

from inquiry import InvestigationSession, Trial, comparable


INK = (49, 53, 78)
CREAM = (255, 249, 222)
CORAL = (245, 121, 105)
TEAL = (32, 132, 133)
GOLD = (255, 208, 86)
WHITE = (255, 255, 255)
ROOF_SPOTS = (1050, 770, 1500)
RUN_SECONDS = 2.8
PHOTO_NAMES = ("Shade", "Some sun", "Sun")
MODEL_NAMES = ("Sunlight", "Energy goes in", "Tile warms")


class SceneText(Protocol):
    def font(self, size: int) -> pygame.font.Font: ...

    def fit(self, text: str, sizes: tuple[int, ...], max_width: int,
            max_height: int) -> tuple[int, list[str]]: ...


class ShadeShelter:
    renderer: SceneText

    def __init__(self, lab: InvestigationSession, model_order: tuple[int, ...]):
        if lab.definition.id != "sunlight":
            raise ValueError("Shade Shelter needs the sunlight investigation.")
        if sorted(model_order) != [0, 1, 2]:
            raise ValueError("The picture story needs all three model parts.")
        self.lab = lab
        self.model_order = model_order
        self.elapsed = 0.0
        self.time = 0.0
        self.feedback = ""
        self.drag: Literal["roof", "tool", "model", "pip"] | None = None
        self.drag_node: int | None = None
        self.pointer = pygame.Vector2(1050, 650)
        self.drag_position = pygame.Vector2()
        self.drag_offset = pygame.Vector2()
        self.drag_start = pygame.Vector2()
        self.tool_position = pygame.Vector2(350, 745)
        self.tool_placed = False
        self.photo_focus = 0
        self.home: int | None = None
        self.navigation: Literal["back", "finish"] | None = None
        self.sound_cue: Literal["click", "correct"] | None = None
        self.background: pygame.Surface | None = None
        self.keyboard_help = False
        self.hop = 0.0
        self.photo_flight = 0.0

    @property
    def running(self) -> bool:
        return self.lab.stage == "observation" and self.elapsed < RUN_SECONDS

    @property
    def roof_x(self) -> float:
        if self.drag == "roof":
            return self.drag_position.x
        setting = 2 if self.lab.stage == "prediction" else self.lab.settings[0]
        if self.home is not None and self.lab.stage == "complete":
            setting = self.home
        return float(ROOF_SPOTS[setting])

    @staticmethod
    def photo_rect(index: int) -> pygame.Rect:
        return pygame.Rect(260 + index * 182, 906, 166, 140)

    @staticmethod
    def source_rect(index: int) -> pygame.Rect:
        return pygame.Rect(500 + index * 345, 906, 300, 140)

    @staticmethod
    def model_rect(index: int) -> pygame.Rect:
        return pygame.Rect(500 + index * 345, 495, 300, 225)

    @staticmethod
    def home_rect(index: int) -> pygame.Rect:
        return pygame.Rect(565 + index * 560, 470, 410, 355)

    @property
    def pip_position(self) -> tuple[float, float]:
        if self.drag == "pip":
            return self.drag_position.x, self.drag_position.y
        if self.lab.stage == "model":
            return 320, 675
        if self.lab.stage == "conclusion" and len(self.lab.evidence_indices) == 2:
            return 1050, 750
        if self.lab.stage == "complete" and self.home == 1:
            return 960, 645
        return 1050, 645

    def cancel_drag(self) -> None:
        self.drag = None
        self.drag_node = None

    def update(self, dt: float) -> None:
        self.time += dt
        self.hop = max(0.0, self.hop - dt)
        self.photo_flight = max(0.0, self.photo_flight - dt)
        if self.lab.stage == "observation":
            self.elapsed = min(RUN_SECONDS, self.elapsed + dt)

    def _set_roof(self, setting: int) -> None:
        self.lab.require("setup", "experiment")
        if setting not in range(3):
            raise ValueError("Choose one of the three roof spots.")
        while self.lab.settings[0] != setting:
            self.lab.change_setting(0, 1)

    def act(self, name: str) -> None:
        self.feedback = ""
        try:
            action, _, value = name.partition(":")
            if action == "back":
                self.navigation = "back"
            elif action == "help":
                self.keyboard_help = not self.keyboard_help
            elif action == "finish":
                self.lab.require("complete")
                self.navigation = "finish"
            elif action == "predict":
                self.lab.predict(int(value))
                self.lab.finish_setup()
                self._set_roof(2)
            elif action == "roof":
                self._set_roof(int(value))
            elif action == "run":
                if self.lab.stage == "setup":
                    self.lab.finish_setup()
                self.lab.run()
                self.elapsed = 0.0
                self.tool_placed = False
                self.tool_position.update(350, 745)
            elif action == "observe":
                if self.running:
                    raise ValueError("Watch the light for a moment first.")
                index = int(value)
                if index not in range(3):
                    raise ValueError("Tap a picture of what you watched.")
                self.lab.observe(self.lab.definition.observations[index])
            elif action == "measure":
                self.lab.require("measurement")
                self.lab.measure(self.lab.reading, assisted=True)
                self.tool_placed = True
                self.tool_position.update(1210, 725)
            elif action == "record":
                self.lab.record()
                self.feedback = ("Photos ready! Tap Use our clues, or try a new spot."
                                 if len(self.lab.trials) >= 2 else
                                 "Photo saved! Move the roof and try again.")
                self.sound_cue = "correct"
                self.photo_flight = .65
            elif action == "compare":
                self.lab.build_model()
            elif action == "node":
                self.lab.add_model_node(int(value))
                if len(self.lab.model) == 3 and not self.lab.check_model():
                    self.feedback = "Try another picture story. Start with sunlight."
            elif action == "rebuild":
                self.lab.clear_model()
            elif action == "photo":
                self.lab.select_evidence(int(value))
                if len(self.lab.evidence_indices) == 2:
                    first, second = (self.lab.trials[i] for i in self.lab.evidence_indices)
                    if not comparable(first, second):
                        self.feedback = "Pick photos with two different roof spots."
            elif action == "home":
                self.lab.require("conclusion")
                if len(self.lab.evidence_indices) != 2:
                    raise ValueError("Pick two photos first.")
                index = int(value)
                if index not in range(2):
                    raise ValueError("Choose one of the two tested spots.")
                first, second = (self.lab.trials[i] for i in self.lab.evidence_indices)
                if not comparable(first, second):
                    raise ValueError("Pick photos with two different roof spots.")
                chosen = (first, second)[index]
                claim = (self.lab.definition.conclusion if chosen.measurement < max(
                    first.measurement, second.measurement) else self.lab.definition.alternatives[0])
                if self.lab.conclude(claim):
                    self.home = chosen.settings[0]
                    self.cancel_drag()
                else:
                    self.feedback = "Look at your two readings. Which tile warmed less?"
            else:
                raise ValueError(f"Unknown shelter action: {name}")
            if self.sound_cue is None:
                self.sound_cue = "click"
        except ValueError as exc:
            self.feedback = str(exc)

    def controls(self) -> dict[str, pygame.Rect]:
        stage = self.lab.stage
        controls = {"back": pygame.Rect(32, 26, 150, 66),
                    "help": pygame.Rect(1170, 32, 190, 75)}
        if stage == "prediction":
            controls.update({f"predict:{i}": self.source_rect(i) for i in range(3)})
        elif stage in ("setup", "experiment"):
            if len(self.lab.trials) < 6:
                controls["run"] = pygame.Rect(1515, 650, 230, 220)
            if len(self.lab.trials) >= 2:
                controls["compare"] = pygame.Rect(1485, 930, 390, 105)
        elif stage == "observation" and not self.running:
            controls.update({f"observe:{i}": self.source_rect(i) for i in range(3)})
        elif stage == "measurement":
            controls["measure"] = pygame.Rect(255, 520, 200, 300)
        elif stage == "recording":
            controls["record"] = pygame.Rect(1515, 650, 230, 220)
        elif stage == "model":
            if len(self.lab.model) == 3:
                controls["rebuild"] = pygame.Rect(1505, 930, 350, 105)
        elif stage == "conclusion":
            controls.update({f"photo:{i}": self.photo_rect(i) for i in range(len(self.lab.trials))})
            if len(self.lab.evidence_indices) == 2:
                controls.update({f"home:{i}": self.home_rect(i) for i in range(2)})
        elif stage == "complete":
            controls["finish"] = pygame.Rect(1485, 930, 390, 105)
        return controls

    def pointer_down(self, pos: tuple[int, int]) -> None:
        self.pointer.update(pos)
        self.drag_start.update(pos)
        stage = self.lab.stage
        if stage in ("setup", "experiment") and pygame.Rect(
                self.roof_x - 290, 310, 580, 190).collidepoint(pos):
            self.drag_position.update(self.roof_x, 410)
            self.drag = "roof"
            self.drag_offset = pygame.Vector2(pos) - self.drag_position
            return
        if stage == "measurement" and pygame.Rect(255, 520, 200, 300).collidepoint(pos):
            self.drag = "tool"
            self.drag_position.update(self.tool_position)
            self.drag_offset = pygame.Vector2(pos) - self.drag_position
            return
        if stage == "model":
            for position, node in enumerate(self.model_order):
                if node not in self.lab.model and self.source_rect(position).collidepoint(pos):
                    self.drag = "model"
                    self.drag_node = node
                    self.drag_position.update(pos)
                    self.drag_offset.update(0, 0)
                    return
        if stage == "conclusion" and len(self.lab.evidence_indices) == 2:
            x, y = self.pip_position
            if pygame.Rect(x - 105, y - 150, 210, 250).collidepoint(pos):
                self.drag = "pip"
                self.drag_position.update(x, y)
                self.drag_offset = pygame.Vector2(pos) - self.drag_position
                return
        for action, rect in self.controls().items():
            if rect.collidepoint(pos):
                self.act(action)
                return
        x, y = self.pip_position
        if pygame.Rect(x - 110, y - 150, 220, 260).collidepoint(pos):
            self.hop = .6
            self.sound_cue = "click"

    def pointer_move(self, pos: tuple[int, int]) -> None:
        self.pointer.update(pos)
        if self.drag is not None:
            self.drag_position = pygame.Vector2(pos) - self.drag_offset
            self.drag_position.x = max(80, min(1840, self.drag_position.x))
            self.drag_position.y = max(150, min(1040 if self.drag == "model" else 840,
                                              self.drag_position.y))
            if self.drag == "roof":
                self.drag_position.x = max(620, min(1560, self.drag_position.x))
                self.drag_position.y = 410

    def pointer_up(self, pos: tuple[int, int]) -> None:
        if self.drag is None:
            return
        self.pointer_move(pos)
        kind, node = self.drag, self.drag_node
        point = self.drag_position.x, self.drag_position.y
        tapped = self.pointer.distance_to(self.drag_start) < 12
        self.cancel_drag()
        if kind == "roof":
            nearest = min(range(3), key=lambda index: abs(ROOF_SPOTS[index] - point[0]))
            self.act(f"roof:{nearest}")
        elif kind == "tool":
            if tapped or pygame.Rect(875, 620, 365, 185).collidepoint(point):
                self.act("measure")
            else:
                self.feedback = "Bring the red bulb to the glowing tile."
        elif kind == "model" and node is not None:
            slot = len(self.lab.model)
            if slot < 3 and (tapped or self.model_rect(slot).collidepoint(point)):
                self.act(f"node:{node}")
            else:
                self.feedback = "Start at the left. Drop the next picture into the glowing space."
        elif kind == "pip":
            for index in range(2):
                if self.home_rect(index).collidepoint(point):
                    self.act(f"home:{index}")
                    break
            else:
                self.feedback = "Move Pip onto one of your two tested tiles."

    def key(self, key: int) -> None:
        self.cancel_drag()
        stage = self.lab.stage
        if key == pygame.K_F1:
            self.act("help")
            return
        numbers = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2,
                   pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2}
        enter = key in (pygame.K_RETURN, pygame.K_KP_ENTER)
        if stage in ("setup", "experiment") and key in (pygame.K_LEFT, pygame.K_RIGHT):
            step = -1 if key == pygame.K_LEFT else 1
            self.act(f"roof:{(self.lab.settings[0] + step) % 3}")
        elif stage == "experiment" and key == pygame.K_m:
            self.act("compare")
        elif stage == "model" and key == pygame.K_r:
            self.act("rebuild")
        elif stage == "conclusion" and key in (pygame.K_LEFT, pygame.K_RIGHT):
            self.photo_focus = (self.photo_focus + (-1 if key == pygame.K_LEFT else 1)) % len(self.lab.trials)
        elif stage == "conclusion" and key == pygame.K_SPACE:
            self.act(f"photo:{self.photo_focus}")
        elif key in numbers:
            index = numbers[key]
            if stage == "prediction":
                self.act(f"predict:{index}")
            elif stage == "observation":
                self.act(f"observe:{index}")
            elif stage == "model":
                self.act(f"node:{self.model_order[index]}")
            elif stage == "conclusion" and index < 2:
                self.act(f"home:{index}")
        elif stage == "measurement" and (enter or key == pygame.K_h):
            self.act("measure")
        elif enter or key == pygame.K_SPACE:
            action = {"setup": "run", "experiment": "run", "recording": "record",
                      "complete": "finish"}.get(stage)
            if action is not None:
                self.act(action)

    def prompt(self) -> str:
        if self.feedback:
            return self.feedback
        stage = self.lab.stage
        if self.keyboard_help:
            return {
                "prediction": "Keys: 1 warmer, 2 cooler, 3 same.",
                "setup": "Keys: Left/Right moves the roof. Enter tests it.",
                "experiment": "Keys: Left/Right moves the roof. Enter tests. M uses photos.",
                "observation": "Keys: 1 light, 2 shadow, 3 tile. Watch the trial first.",
                "measurement": "Keys: Enter brings the tool over to read the tile.",
                "recording": "Keys: Enter keeps a photo of this trial.",
                "model": "Keys: 1-3 adds a picture. R mixes the pictures again.",
                "conclusion": "Keys: Arrows choose a photo. Space picks it. 1/2 picks a home.",
                "complete": "Keys: Enter continues. Escape goes back.",
            }[stage]
        if stage == "prediction":
            return "Pip wants a shady spot! What will more sun do to the tile?"
        if stage in ("setup", "experiment"):
            return ("Photo saved! Move the roof. Try a different spot." if self.lab.trials
                    else "Slide the striped roof. Tap the sun clock to try it!")
        if stage == "observation":
            return "Watch the light and shadow..." if self.running else "What did you watch? Tap a picture below."
        if stage == "measurement":
            return "Drag or tap the thermometer. It will read the glowing tile with you!"
        if stage == "recording":
            return "That's our tile reading! Tap the camera to keep a photo."
        if stage == "model":
            return "Tell the story of a sunny tile. Drag the pictures from left to right."
        if stage == "conclusion":
            return ("Pick two photos below. Let's compare our clues!" if len(self.lab.evidence_indices) < 2
                    else "Which tile warmed less? Move Pip to that spot!")
        return ("Your clues changed your first idea. That's good science!" if self.lab.prediction != 0
                else "A shady spot for Pip! Your photos helped you choose.")

    def _label(self, surface: pygame.Surface, text: str, size: int,
               center: tuple[float, float], color: tuple[int, int, int] = INK) -> None:
        image = self.renderer.font(size).render(text, True, color)
        surface.blit(image, image.get_rect(center=(round(center[0]), round(center[1]))))

    def _paragraph(self, surface: pygame.Surface, text: str, rect: pygame.Rect) -> None:
        size, lines = self.renderer.fit(text, (34, 31, 28, 25), rect.w, rect.h)
        for index, line in enumerate(lines):
            self._label(surface, line, size, (rect.centerx, rect.y + size / 2 + index * int(size * 1.18)))

    def _make_background(self) -> pygame.Surface:
        surface = pygame.Surface((1920, 1080))
        for y in range(1080):
            fraction = min(1.0, y / 850)
            pygame.draw.line(surface, (int(100 + 103 * fraction), int(207 + 33 * fraction), 229),
                             (0, y), (1920, y))
        for rect, color in (
            ((-250, 480, 1050, 470), (119, 191, 157)),
            ((850, 455, 1370, 490), (101, 184, 152)),
            ((-450, 610, 1900, 610), (126, 202, 126)),
            ((900, 600, 1500, 600), (91, 178, 129)),
        ):
            pygame.draw.ellipse(surface, color, rect)
        pygame.draw.ellipse(surface, (74, 175, 184), (-300, 825, 2500, 400))
        pygame.draw.rect(surface, (129, 83, 64), (440, 735, 1270, 115), border_radius=50)
        for x in range(480, 1710, 95):
            pygame.draw.line(surface, (163, 106, 73), (x, 770), (x - 30, 835), 5)
        pygame.draw.ellipse(surface, (84, 150, 98), (420, 685, 1310, 112))
        pygame.draw.ellipse(surface, (181, 221, 110), (425, 672, 1300, 100))
        for x, y, scale in ((60, 810, 1.5), (1810, 795, 1.8), (170, 660, .8)):
            pygame.draw.line(surface, (128, 103, 73), (x, y), (x + 25, y - 340 * scale), round(36 * scale))
            for dx, dy, radius in ((-75, -280, 100), (40, -350, 130), (125, -260, 100)):
                pygame.draw.circle(surface, (52, 141, 118),
                                   (round(x + dx * scale), round(y + dy * scale)), round(radius * scale))
                pygame.draw.circle(surface, (83, 171, 120),
                                   (round(x + (dx - 15) * scale), round(y + (dy - 20) * scale)), round(radius * .72 * scale))
        return surface

    def _canopy(self, surface: pygame.Surface, x: float, y: float, scale: float = 1.0) -> None:
        def point(dx: float, dy: float) -> tuple[int, int]:
            return round(x + dx * scale), round(y + dy * scale)

        for dx in (-245, 245):
            pygame.draw.line(surface, (112, 78, 70), point(dx, 20), point(dx, 305), max(2, round(16 * scale)))
            pygame.draw.line(surface, (239, 191, 126), point(dx - 3, 25), point(dx - 3, 295), max(1, round(5 * scale)))
        pygame.draw.polygon(surface, (177, 69, 84),
                            [point(-280, 25), point(-215, -50), point(215, -50), point(280, 25)])
        for stripe in range(8):
            left = -280 + stripe * 70
            top = -215 + stripe * 53.75
            color = CREAM if stripe % 2 else CORAL
            pygame.draw.polygon(surface, color, [point(left, 25), point(top, -50),
                                                point(top + 53.75, -50), point(left + 70, 25)])
            pygame.draw.ellipse(surface, color, (round(x + left * scale), round(y + 9 * scale),
                                                max(2, round(70 * scale)), max(2, round(42 * scale))))
        pygame.draw.line(surface, CREAM, point(-215, -50), point(215, -50), max(2, round(5 * scale)))
        if scale == 1:
            pygame.draw.arc(surface, INK, (round(x - 30), round(y - 90), 60, 55), 0, math.pi, 6)
            pygame.draw.line(surface, GOLD, point(-50, -65), point(50, -65), 10)

    def _thermometer(self, surface: pygame.Surface, center: tuple[float, float],
                     value: float | None, scale: float = 1.0) -> None:
        x, y = center
        pygame.draw.rect(surface, INK, (round(x - 27 * scale), round(y - 183 * scale),
                                       round(54 * scale), round(195 * scale)), border_radius=max(2, round(25 * scale)))
        pygame.draw.rect(surface, CREAM, (round(x - 20 * scale), round(y - 176 * scale),
                                         round(40 * scale), round(183 * scale)), border_radius=max(2, round(19 * scale)))
        level = 35 if value is None else 35 + max(0, min(10, value - 18)) * 12
        pygame.draw.rect(surface, CORAL, (round(x - 8 * scale), round(y - level * scale),
                                         max(2, round(16 * scale)), round(level * scale)), border_radius=max(1, round(8 * scale)))
        pygame.draw.circle(surface, INK, (round(x), round(y)), max(3, round(35 * scale)))
        pygame.draw.circle(surface, CORAL, (round(x), round(y)), max(2, round(28 * scale)))
        for dy in (45, 80, 115, 150):
            pygame.draw.line(surface, INK, (round(x + 25 * scale), round(y - dy * scale)),
                             (round(x + 40 * scale), round(y - dy * scale)), max(1, round(3 * scale)))

    def _sun(self, surface: pygame.Surface, center: tuple[float, float], radius: int) -> None:
        x, y = center
        for index in range(12):
            angle = index * math.tau / 12 + self.time * .08
            start = (round(x + math.cos(angle) * radius * 1.17), round(y + math.sin(angle) * radius * 1.17))
            end = (round(x + math.cos(angle) * radius * 1.43), round(y + math.sin(angle) * radius * 1.43))
            pygame.draw.line(surface, (255, 225, 133), start, end, max(3, radius // 10))
        pygame.draw.circle(surface, (241, 172, 65), (round(x), round(y + 6)), radius)
        pygame.draw.circle(surface, GOLD, (round(x), round(y)), radius)
        for dx in (-.28, .28):
            pygame.draw.circle(surface, INK, (round(x + radius * dx), round(y)), max(2, radius // 15))
        pygame.draw.arc(surface, INK, (round(x - radius * .22), round(y + radius * .08),
                                      round(radius * .44), round(radius * .32)), math.pi, math.tau, max(2, radius // 22))

    def _pip(self, surface: pygame.Surface, center: tuple[float, float], scale: float = 1.0) -> None:
        x, y = center
        y += math.sin(self.time * 2.7) * 5 if self.drag != "pip" else -10
        if self.hop:
            y -= math.sin((.6 - self.hop) / .6 * math.pi) * 38

        def ellipse(color: tuple[int, int, int], rect: tuple[float, float, float, float]) -> None:
            dx, dy, width, height = rect
            pygame.draw.ellipse(surface, color, (round(x + dx * scale), round(y + dy * scale),
                                                round(width * scale), round(height * scale)))

        ellipse((113, 153, 99), (-93, 82, 186, 30))
        ellipse((56, 141, 113), (-80, -151, 60, 115))
        ellipse((124, 188, 107), (21, -151, 61, 110))
        ellipse((238, 140, 101), (-93, -76, 186, 177))
        ellipse((255, 194, 136), (-88, -88, 176, 175))
        ellipse((255, 221, 163), (-58, -63, 117, 129))
        ellipse((239, 146, 104), (-91, 68, 79, 37))
        ellipse((239, 146, 104), (12, 68, 79, 37))
        ellipse((255, 191, 133), (-120, -8, 52, 43))
        ellipse((255, 191, 133), (72, -28 + math.sin(self.time * 4) * 8, 50, 42))
        blink = self.time % 4.8 > 4.62
        for dx in (-35, 35):
            if blink:
                pygame.draw.line(surface, INK, (round(x + (dx - 12) * scale), round(y - 18 * scale)),
                                 (round(x + (dx + 12) * scale), round(y - 18 * scale)), max(2, round(6 * scale)))
            else:
                ellipse(WHITE, (dx - 18, -44, 36, 46))
                offset = max(-5, min(5, (self.pointer.x - x) / 100))
                ellipse(INK, (dx - 10 + offset, -34, 22, 31))
                ellipse(WHITE, (dx - 5 + offset, -31, 8, 10))
        ellipse((247, 143, 125), (-64, 4, 33, 17))
        ellipse((247, 143, 125), (31, 4, 33, 17))
        pygame.draw.arc(surface, INK, (round(x - 19 * scale), round(y - 3 * scale),
                                      round(38 * scale), round(30 * scale)), math.pi, math.tau, max(2, round(5 * scale)))
        if self.lab.stage == "complete":
            self._label(surface, "Pip", 26, (x, y + 130), CREAM)

    def _symbol(self, surface: pygame.Surface, kind: int, center: tuple[float, float]) -> None:
        x, y = center
        if kind == 0:
            self._sun(surface, (x, y - 5), 33)
        elif kind == 1:
            pygame.draw.ellipse(surface, (224, 152, 100), (round(x - 57), round(y + 13), 114, 30))
            for dx in (-30, 0, 30):
                pygame.draw.line(surface, (238, 158, 53), (round(x + dx), round(y - 40)),
                                 (round(x + dx), round(y + 8)), 7)
                pygame.draw.polygon(surface, (238, 158, 53), [(x + dx - 10, y - 2), (x + dx + 10, y - 2), (x + dx, y + 12)])
        elif kind == 2:
            self._thermometer(surface, (x, y + 40), 26, .52)
        elif kind == 3:
            self._canopy(surface, x, y - 10, .22)
        elif kind == 4:
            self._thermometer(surface, (x, y + 40), 18, .52)
        elif kind == 6:
            pygame.draw.ellipse(surface, (213, 144, 99), (round(x - 60), round(y - 12), 120, 45))
            pygame.draw.ellipse(surface, (246, 184, 126), (round(x - 60), round(y - 22), 120, 45))
        else:
            pygame.draw.line(surface, TEAL, (x - 30, y - 9), (x + 30, y - 9), 7)
            pygame.draw.line(surface, TEAL, (x - 30, y + 9), (x + 30, y + 9), 7)

    def _photo(self, surface: pygame.Surface, rect: pygame.Rect, trial: Trial, index: int) -> None:
        selected = index in self.lab.evidence_indices
        pygame.draw.rect(surface, (89, 61, 67), rect.move(0, 7), border_radius=12)
        pygame.draw.rect(surface, GOLD if selected else CREAM, rect, border_radius=12)
        picture = rect.inflate(-16, -16)
        picture.h = 83
        pygame.draw.rect(surface, (165, 223, 229), picture, border_radius=7)
        pygame.draw.ellipse(surface, (143, 192, 106), (picture.x, picture.y + 52, picture.w, 33))
        pygame.draw.circle(surface, GOLD, (picture.centerx, picture.y + 18), 13)
        setting = trial.settings[0]
        roof = picture.centerx + (ROOF_SPOTS[setting] - 1050) * .12
        self._canopy(surface, roof, picture.y + 34, .12)
        self._label(surface, f"{trial.measurement:g} C", 28, (rect.centerx, rect.y + 108))
        self._label(surface, PHOTO_NAMES[setting], 20, (rect.centerx, rect.y + 130))
        if self.lab.stage == "conclusion" and index == self.photo_focus:
            pygame.draw.rect(surface, (102, 223, 212), rect.inflate(6, 6), 3, border_radius=13)

    def draw(self, surface: pygame.Surface, text: SceneText) -> None:
        self.renderer = text
        if self.background is None:
            self.background = self._make_background()
        surface.blit(self.background, (0, 0))
        stage = self.lab.stage
        self._draw_life(surface)
        for index in range(3):
            x = 170 + index * 200 + math.sin(self.time * .12 + index) * 50
            y = 300 + index * 50
            for dx, dy, radius in ((-45, 0, 38), (0, -15, 55), (48, 0, 38)):
                pygame.draw.circle(surface, (235, 250, 241), (round(x + dx), y + dy), radius)
        self._sun(surface, (1080, 230), 77)
        if stage != "model" and not (stage == "conclusion" and len(self.lab.evidence_indices) == 2):
            for index in range(7):
                x = 900 + index * 50
                blocked = self.roof_x - 280 < x < self.roof_x + 280
                end = 365 if blocked else 705
                for y in range(335 + round(self.time * 55) % 34, end, 34):
                    pygame.draw.line(surface, (255, 233, 142), (x, y), (x, min(y + 18, end)), 5)
            pygame.draw.ellipse(surface, (112, 162, 137), (round(self.roof_x - 280), 705, 560, 65))
            progress = min(1.0, self.elapsed / RUN_SECONDS) if stage == "observation" else 1.0
            start = self.lab.definition.controls[1].values[self.lab.settings[2]]
            value = start + (self.lab.reading - start) * progress
            color = (245, round(195 - (value - start) * 8), 133)
            pygame.draw.ellipse(surface, (178, 118, 89), (875, 698, 350, 98))
            pygame.draw.ellipse(surface, color, (875, 680, 350, 98))
            covered_left = max(875, self.roof_x - 280)
            covered_right = min(1225, self.roof_x + 280)
            if covered_right > covered_left:
                shade = pygame.Surface((350, 98), pygame.SRCALPHA)
                pygame.draw.ellipse(shade, (80, 126, 154, 95), (0, 0, 350, 98))
                shade.set_clip(pygame.Rect(round(covered_left - 875), 0, round(covered_right - covered_left), 98))
                clip = shade.get_clip()
                surface.blit(shade, (875 + clip.x, 680), clip)
            self._canopy(surface, self.roof_x, 410)
            if stage in ("setup", "experiment"):
                pygame.draw.line(surface, CREAM, (round(self.roof_x - 76), 324), (round(self.roof_x + 76), 324), 5)
                for sign in (-1, 1):
                    x = self.roof_x + sign * 88
                    pygame.draw.polygon(surface, CREAM, [(x, 324), (x - sign * 20, 313), (x - sign * 20, 335)])
        if stage == "model":
            self._draw_model(surface)
        if stage == "conclusion" and len(self.lab.evidence_indices) == 2:
            self._draw_homes(surface)
        self._pip(surface, self.pip_position)
        if stage in ("measurement", "recording"):
            if stage == "measurement":
                pulse = round(9 + math.sin(self.time * 5) * 3)
                pygame.draw.ellipse(surface, CREAM, (875, 680, 350, 98), pulse)
            position = ((self.drag_position.x, self.drag_position.y) if self.drag == "tool"
                        else (self.tool_position.x, self.tool_position.y))
            self._thermometer(surface, position, self.lab.reading if self.tool_placed else None)
            if self.tool_placed:
                pygame.draw.rect(surface, CREAM, (1120, 470, 200, 75), border_radius=24)
                self._label(surface, f"{self.lab.reading:g} C", 44, (1220, 505))
            else:
                self._label(surface, "Bring me over!", 27, (350, 495))
        if stage in ("setup", "experiment", "recording"):
            self._draw_world_action(surface, stage == "recording")
        if stage == "observation" and self.running:
            pygame.draw.circle(surface, CREAM, (1625, 710), 71)
            progress = self.elapsed / RUN_SECONDS
            angle = progress * math.tau - math.pi / 2
            pygame.draw.line(surface, TEAL, (1625, 710),
                             (round(1625 + math.cos(angle) * 49), round(710 + math.sin(angle) * 49)), 8)
            minutes = self.lab.definition.controls[0].values[self.lab.settings[1]]
            self._label(surface, f"{minutes:g} pretend minutes", 27, (1610, 805))
        self._draw_header(surface)
        self._draw_pocket(surface)
        if self.photo_flight and self.lab.trials:
            progress = 1 - self.photo_flight / .65
            target = self.photo_rect(len(self.lab.trials) - 1).center
            x = 1630 + (target[0] - 1630) * progress
            y = 727 + (target[1] - 727) * progress - math.sin(progress * math.pi) * 170
            photo = pygame.Rect(round(x - 45), round(y - 45), 90, 90)
            pygame.draw.rect(surface, CREAM, photo, border_radius=10)
            pygame.draw.rect(surface, (141, 211, 218), photo.inflate(-14, -25).move(0, -6), border_radius=5)
            pygame.draw.circle(surface, GOLD, (photo.centerx, photo.y + 28), 12)
        if self.drag == "model" and self.drag_node is not None:
            self._symbol(surface, self.drag_node, (self.drag_position.x, self.drag_position.y))

    def _draw_header(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, CREAM, (32, 26, 150, 66), border_radius=25)
        self._label(surface, "< Back", 28, (107, 58))
        self._label(surface, "SHADE SHELTER", 46, (455, 55), INK)
        self._label(surface, "A little shade. A big help.", 26, (455, 102), TEAL)
        pygame.draw.rect(surface, CREAM, (1170, 32, 190, 75), border_radius=27)
        self._label(surface, "Keys  F1", 27, (1265, 69), TEAL)
        pygame.draw.rect(surface, CREAM, (55, 144, 695, 139), border_radius=34)
        pygame.draw.polygon(surface, CREAM, [(640, 275), (687, 275), (712, 310)])
        self._paragraph(surface, self.prompt(), pygame.Rect(82, 161, 640, 108))
        minutes = self.lab.definition.controls[0].values[self.lab.settings[1]]
        start = self.lab.definition.controls[1].values[self.lab.settings[2]]
        pygame.draw.rect(surface, (218, 243, 224), (1390, 32, 480, 80), border_radius=28)
        self._label(surface, "SAME TILE + SAME TIME", 25, (1630, 57), TEAL)
        self._label(surface, f"{minutes:g} min  |  starts at {start:g} C", 24, (1630, 89))

    def _draw_world_action(self, surface: pygame.Surface, camera: bool) -> None:
        if not camera and len(self.lab.trials) >= 6:
            return
        center = (1630, 727)
        pygame.draw.circle(surface, (156, 122, 64), (center[0], center[1] + 9), 76)
        pygame.draw.circle(surface, GOLD, center, 76)
        pygame.draw.circle(surface, CREAM, center, 66, 4)
        if camera:
            pygame.draw.rect(surface, INK, (1582, 699, 96, 65), border_radius=14)
            pygame.draw.rect(surface, INK, (1595, 687, 35, 25), border_radius=7)
            pygame.draw.circle(surface, CREAM, (1630, 731), 22)
            pygame.draw.circle(surface, TEAL, (1630, 731), 14)
        else:
            pygame.draw.circle(surface, INK, center, 38, 6)
            pygame.draw.line(surface, INK, center, (1630, 697), 6)
            pygame.draw.line(surface, INK, center, (1655, 737), 6)
        pygame.draw.rect(surface, CREAM, (1515, 810, 230, 58), border_radius=24)
        self._label(surface, "Keep photo" if camera else "Try it!", 31, (1630, 839))

    def _draw_model(self, surface: pygame.Surface) -> None:
        self._label(surface, "Make a picture story", 40, (1000, 410))
        for index in range(3):
            rect = self.model_rect(index)
            pygame.draw.rect(surface, (149, 109, 80), rect.move(0, 9), border_radius=25)
            pygame.draw.rect(surface, CREAM, rect, border_radius=25)
            if index < len(self.lab.model):
                node = self.lab.model[index]
                self._symbol(surface, node, (rect.centerx, rect.y + 87))
                self._label(surface, MODEL_NAMES[node], 28, (rect.centerx, rect.bottom - 42))
            else:
                pygame.draw.rect(surface, TEAL if index == len(self.lab.model) else (195, 199, 171),
                                 rect.inflate(-22, -22), 5, border_radius=22)
                self._label(surface, "Drop here" if index == len(self.lab.model) else "...",
                            26, rect.center, TEAL)
            if index < 2:
                pygame.draw.polygon(surface, TEAL, [(rect.right + 7, rect.centery - 14),
                                                   (rect.right + 34, rect.centery),
                                                   (rect.right + 7, rect.centery + 14)])

    def _draw_homes(self, surface: pygame.Surface) -> None:
        for index, trial_index in enumerate(self.lab.evidence_indices):
            trial = self.lab.trials[trial_index]
            rect = self.home_rect(index)
            x = rect.centerx
            pygame.draw.ellipse(surface, (88, 149, 117), (x - 195, 710, 390, 100))
            pygame.draw.ellipse(surface, (242, 187, 127), (x - 165, 700, 330, 90))
            roof = x + (ROOF_SPOTS[trial.settings[0]] - 1050) * .55
            if trial.settings[0] < 2:
                pygame.draw.ellipse(surface, (128, 160, 157), (x - 165, 700, 330 if trial.settings[0] == 0 else 165, 90))
            self._canopy(surface, roof, 530, .6)
            pygame.draw.rect(surface, CREAM, (x - 105, 378, 210, 76), border_radius=28)
            self._label(surface, f"{trial.measurement:g} C", 40, (x, 415))
            pygame.draw.rect(surface, CREAM, (x - 120, 800, 240, 52), border_radius=22)
            self._label(surface, f"{index + 1}. {PHOTO_NAMES[trial.settings[0]]}", 30, (x, 824))

    def _draw_pocket(self, surface: pygame.Surface) -> None:
        stage = self.lab.stage
        pygame.draw.rect(surface, (105, 81, 80), (0, 885, 1920, 195))
        pygame.draw.line(surface, (212, 163, 114), (0, 888), (1920, 888), 9)
        if stage in ("prediction", "observation", "model"):
            heading = "Your idea" if stage == "prediction" else "I watched" if stage == "observation" else "Picture pieces"
            self._label(surface, heading, 29, (210, 942), CREAM)
            self._label(surface, "Tap or use 1-3", 23, (210, 985), (235, 211, 179))
            if stage == "observation" and self.running:
                self._label(surface, "No rush. Watch what happens.", 35, (1000, 965), CREAM)
            else:
                for position in range(3):
                    if stage == "model" and self.model_order[position] in self.lab.model:
                        continue
                    rect = self.source_rect(position)
                    pygame.draw.rect(surface, (70, 64, 74), rect.move(0, 7), border_radius=20)
                    pygame.draw.rect(surface, CREAM, rect, border_radius=20)
                    kind = ((2, 4, 5)[position] if stage == "prediction" else
                            (0, 3, 6)[position] if stage == "observation" else self.model_order[position])
                    self._symbol(surface, kind, (rect.centerx - 70, rect.centery))
                    label = (("Warmer", "Cooler", "Same")[position] if stage == "prediction" else
                             ("Light", "Shadow", "The tile")[position] if stage == "observation" else MODEL_NAMES[kind])
                    size, lines = self.renderer.fit(label, (29, 25, 22), 170, 85)
                    for line_index, line in enumerate(lines):
                        self._label(surface, line, size,
                                    (rect.centerx + 53, rect.centery + (line_index - (len(lines) - 1) / 2) * size * 1.18))
                    self._label(surface, str(position + 1), 22, (rect.right - 17, rect.y + 18), TEAL)
        else:
            self._label(surface, "My photos", 29, (125, 943), CREAM)
            self._label(surface, f"{len(self.lab.trials)} / 6", 27, (125, 982), (235, 211, 179))
            for index, trial in enumerate(self.lab.trials):
                self._photo(surface, self.photo_rect(index), trial, index)
            if not self.lab.trials:
                self._label(surface, "Try a spot. Keep a photo. Try another!", 32, (860, 969), CREAM)
        for action, rect in self.controls().items():
            if action in ("compare", "finish", "rebuild"):
                pygame.draw.rect(surface, (12, 83, 92), rect.move(0, 7), border_radius=30)
                pygame.draw.rect(surface, TEAL, rect, border_radius=30)
                label = {"compare": "Use our clues!  M", "finish": "On with the story!", "rebuild": "Mix again  R"}[action]
                self._label(surface, label, 30, rect.center, WHITE)
        self._label(surface, "Play lab: model temperatures, not real measurements.", 20, (960, 1064), (240, 218, 193))

    def _draw_life(self, surface: pygame.Surface) -> None:
        for index in range(8):
            x = 480 + index * 165
            y = 845 + math.sin(index * 2.8) * 13
            sway = math.sin(self.time * 2 + index) * 5
            pygame.draw.line(surface, (67, 133, 95), (x, round(y + 20)), (round(x + sway), round(y - 3)), 4)
            color = ((255, 211, 106), (251, 153, 142), (217, 180, 224))[index % 3]
            for dx, dy in ((-9, 0), (9, 0), (0, -9), (0, 9)):
                pygame.draw.circle(surface, color, (round(x + sway + dx), round(y + dy)), 9)
            pygame.draw.circle(surface, CREAM, (round(x + sway), round(y)), 5)
        for index in range(2):
            x = 140 + (math.sin(self.time * .35 + index * 2) + 1) * 170
            y = 390 + math.cos(self.time * .7 + index * 3) * 65
            wing = round(7 + abs(math.sin(self.time * 10)) * 9)
            for sign in (-1, 1):
                pygame.draw.ellipse(surface, (255, 222, 130), (round(x + sign * wing - 10), round(y - 12), wing, 24))
            pygame.draw.line(surface, INK, (round(x), round(y - 5)), (round(x), round(y + 10)), 3)
        if self.lab.stage == "complete":
            for index in range(24):
                angle = index * 2.4 + self.time
                radius = 145 + math.sin(self.time * 2 + index) * 30
                x = 1050 + math.cos(angle) * radius * 1.65
                y = 610 + math.sin(angle) * radius
                pygame.draw.circle(surface, (GOLD, CREAM, CORAL)[index % 3], (round(x), round(y)), 5)
