import json
import os
import tempfile
import unittest
from pathlib import Path
from dataclasses import replace
from random import Random
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from curriculum import WORLDS
from learning import LearnerProfile
from science_adventure import Activity, question_id, retired_question_id, skill_id


class MasteryTests(unittest.TestCase):
    def test_four_of_five_latest_distinct_includes_hinted_attempts(self):
        profile = LearnerProfile()
        for index in range(4):
            profile.record("K:0", str(index), True, index == 0, "story")
        self.assertEqual(profile.practice_mastery("K:0"), (False, 4, 4))
        profile.record("K:0", "4", False, False, "story")
        self.assertEqual(profile.practice_mastery("K:0"), (True, 4, 5))
        profile.record("K:0", "0", False, False, "academy")
        self.assertEqual(profile.practice_mastery("K:0"), (False, 3, 5))
        profile.record("K:0", "0", True, True, "story")
        self.assertEqual(profile.practice_mastery("K:0"), (True, 4, 5))
        self.assertEqual(len(profile.attempts["K:0"]), 7)
        self.assertTrue(profile.attempts["K:0"][-1].hint_used)

    def test_hint_tracking_resets_and_correct_answer_counts(self):
        profile = LearnerProfile()
        lesson = WORLDS[0].lessons[-1]
        activity = Activity(lesson, "K:test", "story", profile, rng=Random(1))
        key = skill_id(activity.lesson_id, activity.question)
        activity.hint()
        self.assertTrue(activity.answer(activity.question.answer))
        self.assertTrue(profile.attempts[key][0].hint_used)
        self.assertTrue(profile.attempts[key][0].correct)
        self.assertEqual(len(profile.completed_items["K:test"]), 1)
        activity.advance()
        next_key = skill_id(activity.lesson_id, activity.question)
        self.assertTrue(activity.answer(activity.question.answer))
        self.assertFalse(profile.attempts[next_key][-1].hint_used)

    def test_academy_teaching_is_not_recorded_as_a_hint(self):
        profile = LearnerProfile()
        activity = Activity(WORLDS[0].lessons[-1], "K:test", "academy", profile, rng=Random(1))
        activity.begin()
        key = skill_id(activity.lesson_id, activity.question)
        activity.answer(activity.question.answer)
        self.assertFalse(profile.attempts[key][0].hint_used)
        self.assertEqual(profile.attempts[key][0].mode, "academy")

    def test_question_skills_do_not_share_practice_evidence(self):
        profile = LearnerProfile()
        lesson = WORLDS[0].lessons[-1]
        activity = Activity(lesson, "K:test", "story", profile, rng=Random(1))
        first = activity.question
        activity.answer(first.answer)
        other = next(question for question in lesson.questions if question.concept_id != first.concept_id)
        self.assertEqual(first.skill, other.skill)
        self.assertEqual(profile.practice_mastery(skill_id("K:test", first)), (False, 1, 1))
        self.assertEqual(profile.practice_mastery(skill_id("K:test", other)), (False, 0, 0))

    def test_matching_science_targets_share_practice_across_lessons_and_grades(self):
        profile = LearnerProfile()
        for world in WORLDS[:2]:
            index, lesson, question = next(
                (index, lesson, question)
                for index, lesson in enumerate(world.lessons) for question in lesson.questions
                if question.concept_id == "ls.plants.root_uptake")
            key = f"{world.grade}:{index}"
            activity = Activity(replace(lesson, questions=(question,)), key, "story", profile)
            self.assertTrue(activity.answer(question.answer))
        self.assertEqual(profile.practice_mastery(skill_id(key, question)), (False, 2, 2))
        self.assertEqual(len(profile.attempts), 1)

    def test_old_saves_have_no_invented_attempts_and_new_attempts_persist(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            path.write_text(json.dumps({"completed": {"K:0": ["old"]},
                                        "retry": {}, "stars": {}}), encoding="utf-8")
            with patch("game_ui.SAVE_PATH", str(path)):
                game = Game()
                self.assertEqual(game.profile.practice_mastery("K:0"), (False, 0, 0))
                question = WORLDS[0].lessons[0].questions[0]
                key = skill_id("K:0", question)
                game.profile.record(key, question_id(question), True, True, "academy")
                game.persist()
                loaded = Game()
                attempt = loaded.profile.attempts[key][0]
                self.assertTrue(attempt.correct)
                self.assertTrue(attempt.hint_used)
                self.assertEqual(attempt.mode, "academy")
                self.assertIn("old", loaded.profile.completed_items["K:0"])

    def test_legacy_attempts_are_preserved_without_inventing_concept_recency(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            question = WORLDS[0].lessons[0].questions[0]
            attempt = {"item_id": question_id(question), "correct": True,
                       "hint_used": True, "mode": "story"}
            broad_key = f"K:0:{question.skill}"
            path.write_text(json.dumps({
                "attempts": {"K:0": [attempt], broad_key: [dict(attempt, correct=False)]},
                "completed": {"K:0": [question_id(question)]},
                "retry": {"K:0": ["a saved retry"]},
                "stars": {"K:0": 3},
                "story_clues": {"K": ["a saved discovery"]},
            }), encoding="utf-8")
            with patch("game_ui.SAVE_PATH", str(path)):
                game = Game()
                key = skill_id("K:0", question)
                self.assertEqual(game.profile.practice_mastery(key), (False, 0, 0))
                self.assertEqual(game.profile.attempts["K:0"][0].item_id, question_id(question))
                self.assertFalse(game.profile.attempts[broad_key][0].correct)
                game.profile.record(key, question_id(question), True, False, "story")
                game.persist()
                saved = json.loads(path.read_text(encoding="utf-8"))
                loaded = Game()
                self.assertEqual(loaded.profile.practice_mastery(key), (False, 1, 1))
                self.assertEqual(loaded.profile.attempts["K:0"], game.profile.attempts["K:0"])
                self.assertEqual(loaded.profile.attempts[broad_key], game.profile.attempts[broad_key])
                self.assertEqual(loaded.profile.completed_items, game.profile.completed_items)
                self.assertEqual(loaded.profile.retry_items, game.profile.retry_items)
                self.assertEqual(loaded.profile.stars, game.profile.stars)
                self.assertEqual(loaded.profile.story_clues, game.profile.story_clues)
                loaded.persist()
                self.assertEqual(json.loads(path.read_text(encoding="utf-8")), saved)

    def test_game_persists_hinted_answer_and_question_pages(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            with patch("game_ui.SAVE_PATH", str(path)):
                game = Game()
                game.open_world(0)
                index = len(WORLDS[0].lessons) - 1
                game.show_questions(index)
                game.change_page(1)
                self.assertEqual(game.question_page, 1)
                game.draw()
                game.open_lesson(index)
                question = game.activity.question
                key = skill_id(game.activity.lesson_id, question)
                game.activity.hint()
                game.choose(game.activity.display_choices.index(question.answer))
                restored = Game()
                self.assertIn(question_id(question), restored.profile.completed_items[game.activity.lesson_id])
                self.assertEqual(restored.profile.practice_mastery(key), (False, 1, 1))
                self.assertTrue(restored.profile.attempts[key][0].hint_used)

    def test_science_focus_reinforces_feedback_without_giving_away_the_answer(self):
        import game_ui
        from science_skills import SKILLS

        with tempfile.TemporaryDirectory() as directory:
            with patch("game_ui.SAVE_PATH", str(Path(directory) / "progress.json")):
                game = game_ui.Game()
                game.mode = "academy"
                game.open_lesson(0)
                game.activity.begin()
                game.go("play")
                question = game.activity.question
                focus = f"Focus: {SKILLS[question.concept_id].title}"
                with patch("game_ui.blit_text", wraps=game_ui.blit_text) as render:
                    game.draw()
                    self.assertNotIn(focus, [call.args[1] for call in render.call_args_list])
                    game.choose(game.activity.display_choices.index(question.answer))
                    render.reset_mock()
                    game.draw()
                    self.assertIn(focus, [call.args[1] for call in render.call_args_list])

    def test_inaccurate_old_answer_is_preserved_but_not_counted(self):
        from game_ui import Game

        world = WORLDS[6]
        index = next(i for i, lesson in enumerate(world.lessons)
                     if any(q.skill == "MS-PS2-1:inertia" for q in lesson.questions))
        question = next(q for q in world.lessons[index].questions if q.skill == "MS-PS2-1:inertia")
        key = skill_id(f"6:{index}", question)
        old_id = retired_question_id(question)
        self.assertIsNotNone(old_id)
        entry = {"item_id": old_id, "correct": True, "hint_used": False, "mode": "story"}
        for saved_key in (key, f"6:{index}"):
            with self.subTest(saved_key=saved_key), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "progress.json"
                path.write_text(json.dumps({"attempts": {saved_key: [entry]}}), encoding="utf-8")
                with patch("game_ui.SAVE_PATH", str(path)):
                    game = Game()
                    self.assertEqual(game.profile.practice_mastery(key), (False, 0, 0))
                    history_key = f"retired:{key}" if saved_key == key else saved_key
                    self.assertEqual(game.profile.attempts[history_key][0].item_id, old_id)
                    game.persist()
                    loaded = Game()
                    self.assertEqual(loaded.profile.practice_mastery(key), (False, 0, 0))
                    self.assertEqual(len(loaded.profile.attempts[history_key]), 1)

    def test_invalid_attempts_do_not_overwrite_save(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            original = json.dumps({"attempts": {"K:0": [{"item_id": "x", "correct": "yes",
                                                          "hint_used": False, "mode": "story"}]}})
            path.write_text(original, encoding="utf-8")
            with patch("game_ui.SAVE_PATH", str(path)):
                game = Game()
                self.assertTrue(game.persistence_failed)
                game.persist()
                self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_unknown_or_misassigned_concept_attempts_do_not_overwrite_save(self):
        from game_ui import Game

        question = WORLDS[0].lessons[0].questions[0]
        cases = (
            (skill_id("K:0", question), "unknown item"),
            ("concept:ls.plants.root_uptake", question_id(question)),
            ("concept:unknown.target", question_id(question)),
        )
        for key, item_id in cases:
            with self.subTest(key=key, item_id=item_id), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "progress.json"
                original = json.dumps({"attempts": {key: [
                    {"item_id": item_id, "correct": True, "hint_used": False, "mode": "story"}]}})
                path.write_text(original, encoding="utf-8")
                with patch("game_ui.SAVE_PATH", str(path)):
                    game = Game()
                    self.assertTrue(game.persistence_failed)
                    self.assertIn("science practice", game.notice)
                    game.persist()
                    self.assertEqual(path.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
