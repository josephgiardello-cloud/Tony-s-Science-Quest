import re
import unittest
from collections import Counter
from dataclasses import replace
from random import Random

from curriculum import WORLDS
from curriculum.concept_map import assign_question_targets
from learning import LearnerProfile
from science_adventure import Activity, question_id, skill_id
from science_skills import SKILLS


class AdditionalPracticeTests(unittest.TestCase):
    def test_questions_assess_specific_content_or_practices_not_the_lesson_label(self):
        examples = (
            ("A plant is growing in a small pot. Which part usually holds it in the soil?",
             "ls.plants.root_anchor"),
            ("One plant has four leaves; another has six. How many more leaves does the second have?",
             "practice.data.difference"),
            ("Two seedlings are the same size. One gets light; one stays in a dark closet. What is different?",
             "practice.plan.independent_variable"),
        )
        for prompt, expected in examples:
            question = next(q for lesson in WORLDS[0].lessons
                            for q in lesson.questions if q.prompt == prompt)
            self.assertEqual(question.concept_id, expected)
        root = WORLDS[1].lessons[2].questions[0]
        self.assertEqual(root.concept_id, "ls.plants.root_uptake")
        for world in WORLDS:
            for lesson in world.lessons:
                for question in lesson.questions:
                    self.assertIn(question.concept_id, SKILLS)

    def test_question_map_rejects_insertions_reordering_and_unreviewed_replacements(self):
        world = WORLDS[0]
        index = 8
        lesson = world.lessons[index]
        variants = (
            lesson.questions + (lesson.questions[0],),
            tuple(reversed(lesson.questions)),
            (replace(lesson.questions[0], prompt="A different science question"),) + lesson.questions[1:],
        )
        for questions in variants:
            lessons = world.lessons[:index] + (replace(lesson, questions=questions),) + world.lessons[index + 1:]
            changed = (replace(world, lessons=lessons),) + WORLDS[1:]
            with self.subTest(questions=questions), self.assertRaises(ValueError):
                assign_question_targets(changed)

    def test_reworded_questions_reuse_saved_attempts_retries_and_completions(self):
        cases = (
            (1, "A turtle pulls its head inside its shell. How can this behavior help?",
             "89fc9a2e66a95de5c556613339061c57fa10e513419d3f28332d35cf1b61f6f6"),
            (2, "Why test two designs more than once?",
             "edc8eff5154e7962fd8a624d7ff7063aeb2a52d20788bc74bf8c735bbacd132d"),
        )
        for world_index, prompt, saved_id in cases:
            world = WORLDS[world_index]
            lesson_index, lesson, question = next(
                (index, lesson, question)
                for index, lesson in enumerate(world.lessons)
                for question in lesson.questions if question.prompt == prompt
            )
            lesson_key = f"{world.grade}:{lesson_index}"
            key = skill_id(lesson_key, question)
            with self.subTest(grade=world.grade, prompt=prompt):
                profile = LearnerProfile()
                profile.record(key, saved_id, False, False, "story")
                profile.retry_item(lesson_key, saved_id)
                activity = Activity(replace(lesson, questions=(question,)),
                                    lesson_key, "story", profile)
                self.assertTrue(activity.answer(question.answer))
                self.assertNotIn(lesson_key, profile.retry_items)
                self.assertEqual(profile.completed_items[lesson_key], {saved_id})
                self.assertEqual(profile.practice_mastery(key), (False, 1, 1))
                resumed = Activity(lesson, lesson_key, "story", profile, rng=Random(3))
                self.assertNotIn(question, resumed.questions)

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
                    count = sum(item.concept_id == question.concept_id for item in lesson.questions)
                    recent = min(count, 5)
                    self.assertEqual(profile.practice_mastery(skill_id(lesson_key, question)),
                                     (count >= 5, recent, recent))


if __name__ == "__main__":
    unittest.main()
