"""Display-independent game rules for Tony's Science Special."""
from dataclasses import dataclass, field, replace
from functools import lru_cache
from hashlib import sha256
import json
from random import Random

from curriculum import Question, Lesson, World, WORLDS
from learning import LearnerProfile


QUESTIONS_PER_ACTIVITY = 5
QUESTIONS_PER_STORY = 10
STORY_GOAL = 5


def story_chapter(clue_count: int) -> tuple[str, str]:
    """Return the mission's current chapter and next objective."""
    if clue_count >= STORY_GOAL:
        return ("Beacon restored", "The beacon is shining again. Keep exploring and collecting discoveries!")
    if clue_count >= 3:
        return ("Chapter 3: Light the beacon", f"Find {STORY_GOAL - clue_count} more to power the beacon.")
    if clue_count >= 1:
        return ("Chapter 2: Trace the signal", "Collect more discoveries to follow the signal to the beacon.")
    return ("Chapter 1: A signal in the dark", "Find a science discovery to locate the lost signal.")


def story_scene(clue_count: int, world_name: str, lesson_title: str) -> str:
    if clue_count >= STORY_GOAL:
        return (f"The beacon in {world_name} is shining again! Tony and the field team "
                f"can explore safely. Join them for another investigation into {lesson_title}.")
    if clue_count >= 3:
        return (f"Tony has followed the signal to the silent beacon in {world_name}. "
                f"Its battery is empty. Investigate {lesson_title} and collect discoveries "
                "to power it up.")
    if clue_count >= 1:
        return (f"Tony found a faint signal in {world_name}! The field team needs more "
                f"discoveries to trace it. Investigate {lesson_title} to help find the beacon.")
    return (f"The discovery beacon in {world_name} has gone dark, and Tony's field team "
            f"has lost its signal. Investigate {lesson_title} and collect science "
            "discoveries to find it and bring it back online.")


def story_update(previous: int, current: int) -> str:
    if current == previous:
        if previous >= STORY_GOAL:
            return "Already in the field journal. The beacon is still shining!"
        return "Already in the field journal. Find a new discovery to charge the beacon."
    if previous >= STORY_GOAL:
        return "The beacon is shining. Your new discovery is in the field journal!"
    if previous < STORY_GOAL <= current:
        return "The beacon lights up! Tony's team can find its way again."
    if previous < 3 <= current:
        return "Signal traced! Tony has found the beacon, but its battery is empty."
    if previous < 1 <= current:
        return "A signal! Tony's field team can start tracing it."
    return "New discovery recorded! The beacon is one step closer."


def skill_id(lesson_id: str, question: Question) -> str:
    """Keep distinct skill practice separate within each lesson."""
    return f"{lesson_id}:{question.skill}"


def question_id(question: Question, target: str = "") -> str:
    """Generate a unique ID for a question based on its content."""
    if question.generator:
        fields = ("generated", question.generator, question.pattern, target or question.answer)
    else:
        prompt, answer = question.legacy_identity or (question.prompt, question.answer)
        fields = (question.kind, prompt, answer, question.passage)
    return sha256(json.dumps(fields, ensure_ascii=True).encode("utf-8")).hexdigest()


def retired_question_id(question: Question) -> str | None:
    if question.retired_identity is None:
        return None
    prompt, answer = question.retired_identity
    return question_id(replace(question, prompt=prompt, answer=answer,
                               legacy_identity=None, retired_identity=None))


@lru_cache(maxsize=None)
def lesson_items(lesson: Lesson) -> tuple[tuple[Question, str, str], ...]:
    """Get all items for a lesson (used by the engine to track progress)."""
    return tuple((q, "", question_id(q)) for q in lesson.questions)


@dataclass
class Activity:
    """Represents an active game session with a lesson."""

    lesson: Lesson
    lesson_id: str
    mode: str
    profile: LearnerProfile
    index: int = 0
    stage: str = "question"
    aided: bool = False
    hint_used: bool = False
    attempted: bool = False
    earned: int = 0
    feedback: str = ""
    rng: Random = field(default_factory=Random, repr=False, compare=False)
    questions: tuple[Question, ...] = field(init=False, default=())
    display_choices: tuple[str, ...] = field(init=False, default=())

    def __post_init__(self):
        if self.mode not in ("story", "academy"):
            raise ValueError("Unknown game mode")
        if self.mode == "academy":
            self.stage = "teaching"
        self.questions = self._select_questions()
        self._shuffle_choices()

    def _select_questions(self) -> tuple[Question, ...]:
        completed = self.profile.completed_items.get(self.lesson_id, set())
        available = tuple(
            question for question in self.lesson.questions
            if question_id(question) not in completed
        )
        if not available:
            available = self.lesson.questions
        limit = min(QUESTIONS_PER_ACTIVITY, len(available))
        retries = self.profile.retry_items.get(self.lesson_id, set())
        prioritized = tuple(
            question for question in available
            if question_id(question) in retries
        )
        selected = list(prioritized[:limit])
        remaining = [question for question in available if question not in selected]
        if len(selected) < limit:
            selected.extend(
                self.rng.sample(remaining, min(limit - len(selected), len(remaining)))
            )
        self.rng.shuffle(selected)
        return tuple(selected)

    def _shuffle_choices(self) -> None:
        choices = list(self.question.choices)
        self.rng.shuffle(choices)
        self.display_choices = tuple(choices)

    @property
    def question(self) -> Question:
        """Get the question for the current activity index."""
        if self.index >= len(self.questions):
            raise IndexError("Activity is complete")
        return self.questions[self.index]

    @property
    def question_count(self) -> int:
        """Number of questions in this lesson."""
        return len(self.questions)

    def begin(self) -> None:
        if self.stage != "teaching":
            raise ValueError("Not in teaching stage")
        self.stage = "question"
        self.aided = True

    def hint(self) -> str:
        if self.stage != "question":
            raise ValueError("Hints are available during questions")
        self.aided = True
        self.hint_used = True
        return self.question.hint

    def answer(self, choice: str) -> bool:
        """Record an answer and move the activity into feedback state."""
        if self.stage != "question":
            return False

        question = self.question
        correct = choice == question.answer
        key = question_id(question)
        self.profile.record(skill_id(self.lesson_id, question), key, correct, self.hint_used, self.mode)
        if correct and not self.attempted:
            self.earned += 1
            self.profile.complete_item(self.lesson_id, key)
        elif not correct:
            self.profile.retry_item(self.lesson_id, key)
            self.feedback = f"Not quite. Hint: {question.hint}"

        self.attempted = True
        if correct:
            self.feedback = "Correct! Great science thinking."
        self.stage = "feedback"
        return correct

    def advance(self) -> None:
        """Advance to the next question or finish the activity."""
        if self.stage != "feedback":
            return
        if self.index + 1 >= self.question_count:
            self._award_stars()
            self.stage = "complete"
            return
        self.index += 1
        self._shuffle_choices()
        self.hint_used = False
        self.aided = self.mode == "academy"
        self.attempted = False
        self.feedback = ""
        self.stage = "question"

    def _award_stars(self) -> None:
        self.profile.award_stars(self.lesson_id, self.earned)


@dataclass
class StoryActivity(Activity):
    """A grade-wide adventure with questions attributed to their original lessons."""

    world: World | None = None
    sources: list[tuple[Lesson, str]] = field(init=False, default_factory=list)
    lesson_earned: dict[str, int] = field(init=False, default_factory=dict)

    def _select_questions(self) -> tuple[Question, ...]:
        if self.world is None:
            raise ValueError("A story activity needs a world")
        selected = []
        seen = set()
        while len(selected) < QUESTIONS_PER_STORY:
            indices = list(range(len(self.world.lessons)))
            self.rng.shuffle(indices)
            added = False
            for index in indices:
                lesson = self.world.lessons[index]
                lesson_id = f"{self.world.grade}:{index}"
                available = [q for q in lesson.questions if question_id(q) not in seen]
                if not available:
                    continue
                retry = self.profile.retry_items.get(lesson_id, set())
                completed = self.profile.completed_items.get(lesson_id, set())
                pending = [q for q in available if question_id(q) in retry]
                unseen = [q for q in available if question_id(q) not in completed]
                question = self.rng.choice(pending or unseen or available)
                selected.append(question)
                self.sources.append((lesson, lesson_id))
                seen.add(question_id(question))
                added = True
                if len(selected) == QUESTIONS_PER_STORY:
                    break
            if not added:
                break
        if not selected:
            raise ValueError("A story world needs at least one question")
        return tuple(selected)

    def _shuffle_choices(self) -> None:
        self.lesson, self.lesson_id = self.sources[self.index]
        super()._shuffle_choices()

    def answer(self, choice: str) -> bool:
        correct = super().answer(choice)
        if correct:
            self.lesson_earned[self.lesson_id] = self.lesson_earned.get(self.lesson_id, 0) + 1
        return correct

    def _award_stars(self) -> None:
        for lesson_id, earned in self.lesson_earned.items():
            self.profile.award_stars(lesson_id, earned)


def make_story_activity(profile: LearnerProfile, world_index: int,
                        rng: Random | None = None) -> StoryActivity:
    world = WORLDS[world_index]
    return StoryActivity(world.lessons[0], f"{world.grade}:0", "story", profile,
                         rng=rng if rng is not None else Random(), world=world)


def make_activity(profile: LearnerProfile, world_index: int, lesson_index: int,
                  mode: str, rng: Random | None = None) -> Activity:
    """Create a new activity from the given profile and world/lesson index."""
    if rng is not None:
        return Activity(WORLDS[world_index].lessons[lesson_index],
                        f"{WORLDS[world_index].grade}:{lesson_index}", mode, profile, rng=rng)
    # Fallback when no RNG provided — use the cached lesson items directly.
    world = WORLDS[world_index]
    return Activity(world.lessons[lesson_index],
                    f"{world.grade}:{lesson_index}", mode, profile)


def main() -> None:
    """Entry point for running the game."""
    from game_ui import run
    run()


if __name__ == "__main__":
    main()
