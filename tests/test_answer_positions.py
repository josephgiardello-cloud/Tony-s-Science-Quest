import unittest
from collections import Counter, defaultdict
from random import Random

from curriculum import WORLDS
from learning import LearnerProfile
from science_adventure import Activity, make_story_activity, question_id


class AnswerPositionTests(unittest.TestCase):
    def test_story_samples_distinct_lessons_and_randomizes_across_grades(self):
        for world_index, world in enumerate(WORLDS):
            sequences = set()
            seen_lessons = set()
            for seed in range(40):
                activity = make_story_activity(LearnerProfile(), world_index, Random(seed))
                ids = [question_id(question) for question in activity.questions]
                sources = [lesson_id for _, lesson_id in activity.sources]
                self.assertEqual(len(ids), 10)
                self.assertEqual(len(set(ids)), 10)
                self.assertEqual(len(set(sources)), 10)
                self.assertTrue(all(source.startswith(f"{world.grade}:") for source in sources))
                sequences.add(tuple(ids))
                seen_lessons.update(sources)
            self.assertGreater(len(sequences), 1)
            self.assertEqual(len(seen_lessons), len(world.lessons))

    def test_story_prioritizes_retry_within_each_selected_lesson(self):
        profile = LearnerProfile()
        lesson = WORLDS[0].lessons[8]
        retry = lesson.questions[-1]
        profile.retry_item("K:8", question_id(retry))
        for seed in range(40):
            activity = make_story_activity(profile, 0, Random(seed))
            for question, (_, lesson_id) in zip(activity.questions, activity.sources):
                if lesson_id == "K:8":
                    self.assertEqual(question, retry)

    def test_story_lesson_sampling_is_even_over_many_seeds(self):
        samples = 600
        for world_index, world in enumerate(WORLDS):
            counts = Counter()
            for seed in range(samples):
                activity = make_story_activity(LearnerProfile(), world_index, Random(seed))
                counts.update(lesson_id for _, lesson_id in activity.sources)
            expected = 10 / len(world.lessons)
            self.assertEqual(len(counts), len(world.lessons))
            for count in counts.values():
                self.assertLess(abs(count / samples - expected), .08)

    def test_longest_choice_is_not_an_extreme_answer_cue(self):
        counts = Counter()
        for world in WORLDS:
            for lesson in world.lessons:
                for question in lesson.questions:
                    lengths = [len(choice) for choice in question.choices]
                    longest = max(lengths)
                    if lengths.count(longest) == 1:
                        counts[len(question.answer) == longest] += 1
        self.assertLess(counts[True] / sum(counts.values()), .40)

    def test_choice_positions_are_randomized_without_fixed_patterns(self):
        lesson = WORLDS[0].lessons[-1]
        totals = Counter()
        per_question = defaultdict(Counter)
        sequences = set()
        seed_count = 6000
        for seed in range(seed_count):
            activity = Activity(lesson, "K:distribution", "story",
                                LearnerProfile(), rng=Random(seed))
            sequence = []
            while activity.stage != "complete":
                question = activity.question
                position = activity.display_choices.index(question.answer)
                self.assertCountEqual(activity.display_choices, question.choices)
                totals[position] += 1
                per_question[question_id(question)][position] += 1
                sequence.append(position)
                activity.answer(question.answer)
                activity.advance()
            sequences.add(tuple(sequence))

        self.assertEqual(set(totals), {0, 1, 2})
        for count in totals.values():
            self.assertGreater(count, seed_count * 5 * .30)
            self.assertLess(count, seed_count * 5 * .37)
        self.assertEqual(len(per_question), len(lesson.questions))
        for positions in per_question.values():
            self.assertEqual(set(positions), {0, 1, 2})
            for count in positions.values():
                self.assertGreater(count / sum(positions.values()), .27)
                self.assertLess(count / sum(positions.values()), .40)
        self.assertGreater(len(sequences), 200)


if __name__ == "__main__":
    unittest.main()
