"""Curated starter lessons and worlds for Tony's Science Special."""
from dataclasses import dataclass
from hashlib import sha256
import json


@dataclass(frozen=True)
class Question:
    skill: str
    prompt: str
    choices: tuple[str, ...]
    answer: str
    hint: str
    tiles: tuple[str, ...] = ()
    passage: str = ""
    kind: str = "choice"
    pattern: str = ""
    generator: str = ""
    legacy_identity: tuple[str, str] | None = None
    retired_identity: tuple[str, str] | None = None
    concept_id: str = ""


@dataclass(frozen=True)
class Lesson:
    title: str
    skill: str
    teaching: str
    questions: tuple[Question, ...]


@dataclass(frozen=True)
class World:
    grade: str
    name: str
    description: str
    lessons: tuple[Lesson, ...]


def question_identity(question: Question, target: str = "") -> str:
    """Keep content identity independent of assessed-skill metadata."""
    if question.generator:
        fields = ("generated", question.generator, question.pattern, target or question.answer)
    else:
        prompt, answer = question.legacy_identity or (question.prompt, question.answer)
        fields = (question.kind, prompt, answer, question.passage)
    return sha256(json.dumps(fields, ensure_ascii=True).encode("utf-8")).hexdigest()


def _load(module):
    """Load a grade module into a World.

    Each grade module has GRADE, NAME, DESCRIPTION, and LESSONS attributes.
    The LESSONS attribute is a list of (title, skill, teaching, questions) tuples.
    Questions are already Question objects in the loaded modules.
    """
    lessons = tuple(Lesson(title, skill, teaching, tuple(questions)) for title, skill, teaching, questions in module.LESSONS)
    return World(module.GRADE, module.NAME, module.DESCRIPTION, lessons)


# Import grade modules using relative imports (matching the reading repo pattern)
from . import kindergarten
from . import grade1
from . import grade2
from . import grade3
from . import grade4
from . import grade5
from . import grade6

WORLDS = tuple(_load(m) for m in (kindergarten, grade1, grade2, grade3, grade4, grade5, grade6))

# Add starter lessons with related standards identifiers; these do not
# constitute complete or independently verified standards coverage.
from .standards import build_standard_lessons
from .expanded import build_lesson
from .practice import build_lessons
from .investigations import build_lesson as build_investigation
from .science_labs import build_lessons as build_science_labs
from .science_challenges import build_lesson as build_challenge

_GRADE_MODULES = (kindergarten, grade1, grade2, grade3, grade4, grade5, grade6)
WORLDS = tuple(
    World(
        world.grade,
        world.name,
        world.description,
        world.lessons + build_standard_lessons(world.grade) + (build_lesson(world.grade),)
        + build_lessons(world.grade) + (build_investigation(world.grade),)
        + build_science_labs(world.grade) + (build_challenge(world.grade),),
    )
    for world in WORLDS
)

from .concept_map import assign_question_targets

WORLDS = assign_question_targets(WORLDS)
