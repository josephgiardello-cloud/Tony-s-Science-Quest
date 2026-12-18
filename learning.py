"""Learning and progress tracking for Tony's Science Special."""
from dataclasses import dataclass, field
from random import Random

from inquiry import InvestigationResult
from science_skills import SKILLS, ScienceEvidence


@dataclass(frozen=True)
class PracticeAttempt:
    """One submitted response; hint use is kept for future analysis."""

    item_id: str
    correct: bool
    hint_used: bool
    mode: str


@dataclass
class LearnerProfile:
    """Tracks learner progress, mastery, and stars earned."""

    completed_items: dict[str, set[str]] = field(default_factory=dict)
    retry_items: dict[str, set[str]] = field(default_factory=dict)
    active_lessons: dict[str, int | None] = field(default_factory=dict)
    placement: dict[str, int | None] = field(default_factory=dict)
    stars: dict[str, int] = field(default_factory=dict)
    attempts: dict[str, list[PracticeAttempt]] = field(default_factory=dict)
    story_clues: dict[str, set[str]] = field(default_factory=dict)
    investigation_results: list[InvestigationResult] = field(default_factory=list[InvestigationResult])

    def record_investigation(self, result: InvestigationResult) -> None:
        """Store one guided occasion without converting it into independent mastery."""
        existing = next((item for item in self.investigation_results
                         if item.session_id == result.session_id), None)
        if existing is not None:
            if existing != result:
                raise ValueError("An investigation session cannot have conflicting results.")
            return
        self.investigation_results.append(result)

    def evidence_for(self, science_skill_id: str) -> tuple[ScienceEvidence, ...]:
        if science_skill_id not in SKILLS:
            raise ValueError(f"Unknown science skill: {science_skill_id}")
        return tuple(evidence for result in self.investigation_results for evidence in result.evidence
                     if evidence.skill_id == science_skill_id)

    def complete_item(self, lesson_id: str, item_id: str) -> None:
        """Record a completed practice item."""
        self.completed_items.setdefault(lesson_id, set()).add(item_id)
        pending = self.retry_items.get(lesson_id)
        if pending is not None:
            pending.discard(item_id)
            if not pending:
                del self.retry_items[lesson_id]

    def retry_item(self, lesson_id: str, item_id: str) -> None:
        """Record an attempted-but-not-yet-mastered item for retry."""
        if item_id not in self.completed_items.get(lesson_id, set()):
            self.retry_items.setdefault(lesson_id, set()).add(item_id)

    def record(self, skill_id: str, item_id: str, correct: bool,
               hint_used: bool, mode: str) -> None:
        """Record an answer without weighting hinted answers differently."""
        self.attempts.setdefault(skill_id, []).append(
            PracticeAttempt(item_id, correct, hint_used, mode)
        )

    def recent_distinct(self, skill_id: str) -> list[PracticeAttempt]:
        """Return the latest response to each of the five most recent items."""
        seen = set()
        recent = []
        for attempt in reversed(self.attempts.get(skill_id, [])):
            if attempt.item_id not in seen:
                seen.add(attempt.item_id)
                recent.append(attempt)
                if len(recent) == 5:
                    break
        return recent

    def practice_mastery(self, skill_id: str) -> tuple[bool, int, int]:
        """Calculate a provisional skill practice indicator, not standards mastery."""
        recent = self.recent_distinct(skill_id)
        correct = sum(attempt.correct for attempt in recent)
        return len(recent) == 5 and correct >= 4, correct, len(recent)

    def award_stars(self, lesson_id: str, earned: int) -> None:
        """Award stars for a completed lesson, keeping the best score."""
        previous = self.stars.get(lesson_id, 0)
        self.stars[lesson_id] = max(previous, earned)


def make_profile(rng: Random | None = None) -> LearnerProfile:
    """Create a new learner profile."""
    return LearnerProfile()
