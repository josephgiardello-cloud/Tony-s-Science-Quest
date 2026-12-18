import re
import unittest
from collections import Counter
from dataclasses import replace
from random import Random

from curriculum import WORLDS
from learning import LearnerProfile
from science_adventure import Activity, question_id, skill_id


class AdditionalPracticeTests(unittest.TestCase):
    def test_clarified_questions_keep_existing_progress_identity(self):
        clarified = [question for world in WORLDS for lesson in world.lessons
                     for question in lesson.questions if question.legacy_identity]
        self.assertTrue(clarified)
        for question in clarified:
            self.assertIsNotNone(question.legacy_identity)
            if question.legacy_identity is None:
                continue
            prompt, answer = question.legacy_identity
            previous = replace(question, prompt=prompt, answer=answer, legacy_identity=None)
            self.assertEqual(question_id(question), question_id(previous))

    def test_corrected_science_does_not_count_conflicting_answers(self):
        grade5, grade6 = WORLDS[5], WORLDS[6]
        plate = grade5.lessons[4].questions[0]
        self.assertEqual(plate.answer, "Rift valleys form")
        self.assertNotIn("Volcanoes erupt", plate.choices)
        inertia = next(question for lesson in grade6.lessons for question in lesson.questions
                       if question.skill == "MS-PS2-1:inertia")
        self.assertEqual(inertia.answer, "An unbalanced net force acts")
        self.assertIn("Balanced forces act", inertia.choices)
        old = replace(inertia, answer="A force acts")
        self.assertNotEqual(question_id(inertia), question_id(old))

    def test_questions_are_distinct_and_well_formed(self):
        for world in WORLDS:
            ids = [question_id(question) for lesson in world.lessons for question in lesson.questions]
            self.assertEqual(len(ids), len(set(ids)), world.grade)
            for lesson in world.lessons[-3:]:
                self.assertGreaterEqual(len(lesson.questions), 5)
                self.assertEqual(Counter(question.skill for question in lesson.questions),
                                 {lesson.skill: len(lesson.questions)})
            for lesson in world.lessons:
                for question in lesson.questions:
                    with self.subTest(grade=world.grade, prompt=question.prompt):
                        self.assertTrue(question.hint)
                        self.assertEqual(len(question.choices), len(set(question.choices)))
                        self.assertEqual(question.choices.count(question.answer), 1)
                        self.assertIsNone(re.search(
                            r"(?<!\w)" + re.escape(question.answer) + r"(?!\w)",
                            question.hint, re.IGNORECASE))

    def test_every_question_can_be_answered_and_hinted(self):
        for world in WORLDS:
            for index in range(len(world.lessons)):
                lesson = world.lessons[index]
                profile = LearnerProfile()
                lesson_key = f"{world.grade}:{index}"
                while len(profile.completed_items.get(lesson_key, set())) < len(lesson.questions):
                    activity = Activity(lesson, lesson_key, "story", profile, rng=Random(3))
                    while activity.stage != "complete":
                        question = activity.question
                        key = question_id(question)
                        self.assertEqual(activity.hint(), question.hint)
                        self.assertTrue(activity.answer(question.answer))
                        self.assertIn(key, profile.completed_items[lesson_key])
                        self.assertTrue(profile.attempts[skill_id(lesson_key, question)][-1].hint_used)
                        activity.advance()
                for question in lesson.questions:
                    count = sum(item.skill == question.skill for item in lesson.questions)
                    recent = min(count, 5)
                    self.assertEqual(profile.practice_mastery(skill_id(lesson_key, question)),
                                     (count >= 5, recent, recent))


if __name__ == "__main__":
    unittest.main()
