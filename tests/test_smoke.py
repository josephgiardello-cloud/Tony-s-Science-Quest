import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from curriculum import WORLDS
from learning import LearnerProfile
from science_adventure import make_activity, question_id, story_chapter, story_scene, story_update


class ScienceProjectSmokeTests(unittest.TestCase):
    def finish_investigation(self, game):
        self.assertEqual(game.state, "investigation")
        lab = game.investigation
        def act(name):
            game.investigation_action(name)
            game.draw()

        game.draw()
        act("predict:1")
        act("setup")
        for trial in range(2):
            if trial:
                act("setting:0")
            act("run")
            act("observe:0")
            act("read")
            act("record")
        act("compare")
        for index in range(3):
            act(f"node:{index}")
        act("check_model")
        act("evidence:0")
        act("evidence:1")
        claim = game.lab_claims.index(lab.definition.conclusion)
        act(f"claim:{claim}")
        self.assertEqual(lab.stage, "complete")
        game.investigation_action("finish_lab")

    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_curriculum_questions_have_valid_choices(self):
        self.assertEqual(len(WORLDS), 7)
        for world in WORLDS:
            self.assertTrue(world.lessons)
            for lesson in world.lessons:
                self.assertTrue(lesson.title)
                self.assertTrue(lesson.teaching)
                self.assertTrue(lesson.questions)
                for question in lesson.questions:
                    self.assertTrue(question.prompt)
                    self.assertEqual(len(question.choices), 3)
                    self.assertEqual(len(set(question.choices)), len(question.choices))
                    self.assertEqual(question.choices.count(question.answer), 1)

    def test_activity_answer_and_advance_for_every_lesson(self):
        profile = LearnerProfile()
        for world_index, world in enumerate(WORLDS):
            for lesson_index, lesson in enumerate(world.lessons):
                activity = make_activity(profile, world_index, lesson_index, "story")
                while activity.stage != "complete":
                    if activity.stage == "question":
                        question = activity.question
                        choices = activity.display_choices or question.choices
                        self.assertTrue(activity.answer(question.answer))
                        self.assertIn(question.answer, choices)
                        self.assertEqual(activity.stage, "feedback")
                    activity.advance()
                self.assertEqual(activity.stage, "complete")

    def test_pygame_canvas_can_draw_core_states(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory, patch("game_ui.SAVE_PATH", str(Path(directory) / "progress.json")):
            game = Game()
            game.open_world(0)
            game.show_questions(0)
            game.draw()
            game.open_lesson(0)
            game.draw()
            game.go("play")
            game.draw()
            self.assertEqual(game.canvas.get_at((770, 95))[:3], (255, 255, 255))
            question = game.activity.question
            game.choose(game.activity.display_choices.index(question.answer))
            game.draw()
            self.assertEqual(game.canvas.get_at((770, 95))[:3], (150, 152, 160))
            game.advance()
            game.draw()

    def test_completion_is_saved_and_rendered_without_marking_misses(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory, patch("game_ui.SAVE_PATH", str(Path(directory) / "progress.json")):
            game = Game()
            game.open_world(0)
            game.open_lesson(8)
            activity = game.activity
            first = activity.question
            wrong = next(choice for choice in activity.display_choices if choice != first.answer)
            game.choose(activity.display_choices.index(wrong))
            self.assertNotIn(question_id(first), game.profile.completed_items.get(activity.lesson_id, set()))
            game.advance()
            correct = activity.question
            game.choose(activity.display_choices.index(correct.answer))
            self.assertIn(question_id(correct), game.profile.completed_items[activity.lesson_id])
            self.assertIn(question_id(first), game.profile.retry_items[activity.lesson_id])

            restored = Game()
            self.assertIn(question_id(correct), restored.profile.completed_items[activity.lesson_id])
            restored.open_world(0)
            restored.show_questions(8)
            restored.draw()
            index = WORLDS[0].lessons[8].questions.index(correct)
            restored.question_page = index // restored.QUESTIONS_PER_PAGE
            restored.go("question_list")
            restored.draw()
            y = 300 + (index % restored.QUESTIONS_PER_PAGE) * 92 + 20
            self.assertEqual(restored.canvas.get_at((110, y))[:3], (211, 213, 218))

            restored.open_lesson(8)
            while restored.activity.question != first:
                restored.choose(restored.activity.display_choices.index(restored.activity.question.answer))
                restored.advance()
            restored.choose(restored.activity.display_choices.index(first.answer))
            self.assertNotIn(question_id(first), restored.profile.retry_items.get(activity.lesson_id, set()))

    def test_world_pagination_reaches_later_lessons(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory, patch("game_ui.SAVE_PATH", str(Path(directory) / "progress.json")):
            game = Game()
            game.mode = "academy"
            for index, world in enumerate(WORLDS):
                game.open_world(index)
                seen = set()
                while True:
                    seen.update(int(name.split(":")[1]) for name in game.buttons if name.startswith("lesson:"))
                    if "next" not in game.buttons:
                        break
                    game.change_page(1)
                    game.draw()
                self.assertEqual(seen, set(range(len(world.lessons))))

    def test_invalid_save_is_not_overwritten(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            path.write_text("{bad json", encoding="utf-8")
            with patch("game_ui.SAVE_PATH", str(path)):
                game = Game()
                game.persist()
                self.assertTrue(game.persistence_failed)
                self.assertEqual(path.read_text(encoding="utf-8"), "{bad json")

    def test_investigations_render_across_bands_and_new_grade_pilots_persist(self):
        from game_ui import Game, WORLDS as PATHWAYS

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            with patch("game_ui.SAVE_PATH", str(path)):
                game = Game()
                game.draw()
                for world_index in (3, 7, 8):
                    game.open_world(world_index)
                    game.draw()
                    game.handle_key(pygame.K_RETURN)
                    self.finish_investigation(game)
                    self.assertEqual(game.state, "play" if world_index == 3 else "select")
                restored = Game()
                self.assertEqual(restored.profile.investigation_results,
                                 game.profile.investigation_results)
                self.assertEqual(len(restored.profile.investigation_results), 3)
                self.assertEqual(PATHWAYS[-2].grade, "7")
                self.assertEqual(PATHWAYS[-1].grade, "8")
                self.assertFalse(PATHWAYS[-1].lessons)
                restored.mode = "academy"
                restored.open_world(8)
                restored.handle_key(pygame.K_RETURN)
                self.assertEqual(restored.state, "investigation")
                self.assertIsNone(restored.activity)

    def test_invalid_investigation_save_disables_saving(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            content = '{"completed":{"K:0":["old"]},"investigations":[{}]}'
            path.write_text(content, encoding="utf-8")
            with patch("game_ui.SAVE_PATH", str(path)):
                game = Game()
                self.assertTrue(game.persistence_failed)
                self.assertIn("could not be loaded", game.notice)
                game.persist()
                self.assertEqual(path.read_text(encoding="utf-8"), content)

    def test_investigation_accepts_keyboard_measurement_and_keeps_wrong_prediction(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory, patch("game_ui.SAVE_PATH", str(Path(directory) / "progress.json")):
            game = Game()
            game.open_world(3)
            game.click(game.buttons["go"].rect.center)
            game.handle_key(pygame.K_2)
            game.handle_key(pygame.K_RETURN)
            game.handle_key(pygame.K_RETURN)
            game.handle_event(pygame.event.Event(pygame.TEXTINPUT, text="I watched the cart."))
            game.handle_key(pygame.K_RETURN)
            game.handle_event(pygame.event.Event(pygame.TEXTINPUT, text="999"))
            game.handle_key(pygame.K_RETURN)
            self.assertEqual(game.investigation.stage, "measurement")
            self.assertIn("again", game.investigation.feedback)
            for _ in range(3):
                game.handle_key(pygame.K_BACKSPACE)
            game.handle_event(pygame.event.Event(
                pygame.TEXTINPUT, text=str(game.investigation.reading)))
            game.handle_key(pygame.K_RETURN)
            self.assertEqual(game.investigation.stage, "recording")
            game.handle_key(pygame.K_RETURN)
            self.assertEqual(game.investigation.prediction, 1)
            self.assertEqual(game.investigation.trials[0].observation, "I watched the cart.")

    def test_shelter_keyboard_story_saves_once_and_keeps_guided_evidence_separate(self):
        from game_ui import Game
        from shade_shelter import RUN_SECONDS

        with tempfile.TemporaryDirectory() as directory:
            with patch("game_ui.SAVE_PATH", str(Path(directory) / "progress.json")):
                game = Game()
                game.open_world(0)
                game.handle_key(pygame.K_RETURN)
                self.assertIsNotNone(game.shelter)
                game.handle_key(pygame.K_F1)
                self.assertIn("Keys:", game.shelter.prompt())
                game.click(game.shelter.controls()["help"].center)
                self.assertFalse(game.shelter.keyboard_help)
                game.handle_key(pygame.K_2)
                for trial in range(2):
                    if trial:
                        game.handle_key(pygame.K_RIGHT)
                    game.handle_key(pygame.K_RETURN)
                    game.update(RUN_SECONDS)
                    game.handle_key(pygame.K_2)
                    game.handle_key(pygame.K_RETURN)
                    game.handle_key(pygame.K_RETURN)
                    game.draw()
                game.handle_key(pygame.K_m)
                for node in range(3):
                    game.handle_key(pygame.K_1 + game.shelter.model_order.index(node))
                game.draw()
                game.handle_key(pygame.K_SPACE)
                game.handle_key(pygame.K_RIGHT)
                game.handle_key(pygame.K_SPACE)
                game.draw()
                game.handle_key(pygame.K_2)
                self.assertEqual(game.investigation.stage, "complete")
                game.draw()
                game.update(.1)
                game.update(.1)
                self.assertEqual(len(game.profile.investigation_results), 1)
                self.assertFalse(game.profile.completed_items)
                restored = Game()
                self.assertEqual(restored.profile.investigation_results, game.profile.investigation_results)
                self.assertEqual(restored.profile.investigation_results[0].support_count, 2)
                game.handle_key(pygame.K_RETURN)
                self.assertEqual(game.state, "play")

    def test_shelter_dragging_uses_scaled_window_coordinates_and_cancels_on_focus_loss(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory:
            with patch("game_ui.SAVE_PATH", str(Path(directory) / "progress.json")):
                game = Game()
                game.open_world(1)
                game.handle_key(pygame.K_RETURN)
                game.handle_key(pygame.K_1)
                game.handle_event(pygame.event.Event(pygame.VIDEORESIZE, size=(1000, 800)))

                def send(kind, point):
                    width, height = game.window.get_size()
                    scale = min(width / 1920, height / 1080)
                    position = (round(point[0] * scale + (width - 1920 * scale) / 2),
                                round(point[1] * scale + (height - 1080 * scale) / 2))
                    game.handle_event(pygame.event.Event(kind, pos=position, button=1))

                send(pygame.MOUSEBUTTONDOWN, (1500, 345))
                send(pygame.MOUSEMOTION, (1050, 345))
                send(pygame.MOUSEBUTTONUP, (1050, 345))
                self.assertEqual(game.investigation.settings[0], 0)
                send(pygame.MOUSEBUTTONDOWN, (1050, 365))
                self.assertEqual(game.shelter.drag, "roof")
                game.handle_event(pygame.event.Event(pygame.WINDOWFOCUSLOST))
                self.assertIsNone(game.shelter.drag)
                game.open_world(3)
                self.assertIsNone(game.shelter)

    def test_story_chapters_follow_discoveries(self):
        self.assertIn("Chapter 1", story_chapter(0)[0])
        self.assertIn("Chapter 2", story_chapter(1)[0])
        self.assertIn("Chapter 3", story_chapter(3)[0])
        self.assertIn("1 more", story_chapter(4)[1])
        self.assertIn("restored", story_chapter(5)[0])
        self.assertIn("battery", story_scene(3, "Forest", "Plants"))
        self.assertIn("lights up", story_update(4, 5))
        self.assertIn("Already", story_update(1, 1))
        self.assertIn("shining", story_update(5, 6))

    def test_story_progress_requires_new_correct_answers_and_survives_reload(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory, patch("game_ui.SAVE_PATH", str(Path(directory) / "progress.json")):
            game = Game()
            game.open_world(0)
            game.open_lesson(0)
            question = game.activity.question
            wrong = next(choice for choice in game.activity.display_choices if choice != question.answer)
            game.choose(game.activity.display_choices.index(wrong))
            self.assertFalse(game.profile.story_clues)

            game.open_lesson(0)
            game.activity.questions = (question,)
            game.activity._shuffle_choices()
            game.choose(game.activity.display_choices.index(question.answer))
            self.assertEqual(game.profile.story_clues["K"], {question_id(question)})

            game.open_lesson(0)
            game.activity.questions = (question,)
            game.activity._shuffle_choices()
            game.choose(game.activity.display_choices.index(question.answer))
            self.assertEqual(len(game.profile.story_clues["K"]), 1)
            self.assertIn("Already", game.story_feedback)

            restored = Game()
            self.assertEqual(restored.profile.story_clues["K"], {question_id(question)})
            restored.mode = "academy"
            restored.open_world(0)
            restored.open_lesson(0)
            restored.activity.begin()
            restored.build_answers()
            restored.choose(restored.activity.display_choices.index(restored.activity.question.answer))
            self.assertEqual(restored.profile.story_clues["K"], {question_id(question)})

    def test_question_keyboard_selection_and_feedback_render(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory, patch("game_ui.SAVE_PATH", str(Path(directory) / "progress.json")):
            game = Game()
            game.open_world(0)
            game.open_lesson(0)
            game.go("play")
            game.handle_key(pygame.K_DOWN)
            self.assertEqual(game.answer_focus, 1)
            game.handle_key(pygame.K_h)
            game.draw()
            game.handle_key(pygame.K_RETURN)
            self.assertEqual(game.activity.stage, "feedback")
            game.draw()

    def test_story_runs_directly_from_grade_to_ending_and_replays(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory, patch("game_ui.SAVE_PATH", str(Path(directory) / "progress.json")):
            game = Game()
            game.open_world(0)
            self.assertEqual(game.state, "intro")
            self.assertEqual(game.activity.question_count, 10)
            game.handle_key(pygame.K_RETURN)
            self.finish_investigation(game)
            self.assertEqual(game.state, "play")
            sources = set()
            for index in range(10):
                lesson_id = game.activity.lesson_id
                question = game.activity.question
                sources.add(lesson_id)
                game.choose(game.activity.display_choices.index(game.activity.question.answer))
                if index == 4:
                    self.assertIn("lights up", game.story_feedback)
                self.assertIn(question_id(question), game.profile.completed_items[lesson_id])
                game.advance()
                self.assertEqual(game.state, "complete" if index == 9 else "play")
                game.draw()
            self.assertEqual(len(sources), 10)
            self.assertEqual(len(game.profile.story_clues["K"]), 10)
            self.assertEqual(Game().profile.story_clues["K"], game.profile.story_clues["K"])
            game.handle_key(pygame.K_RETURN)
            self.assertEqual(game.state, "intro")
            self.assertEqual(game.activity.question_count, 10)

    def test_story_wrong_answer_continues_and_tracks_original_lesson(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory, patch("game_ui.SAVE_PATH", str(Path(directory) / "progress.json")):
            game = Game()
            game.open_world(0)
            game.handle_key(pygame.K_RETURN)
            self.finish_investigation(game)
            question = game.activity.question
            lesson_id = game.activity.lesson_id
            wrong = next(choice for choice in game.activity.display_choices if choice != question.answer)
            game.choose(game.activity.display_choices.index(wrong))
            self.assertEqual(game.activity.stage, "feedback")
            self.assertIn(question_id(question), game.profile.retry_items[lesson_id])
            self.assertNotIn(question_id(question), game.profile.story_clues.get("K", set()))
            game.draw()
            game.handle_key(pygame.K_RETURN)
            self.assertEqual(game.activity.index, 1)
            self.assertEqual(game.activity.stage, "question")
            restored = Game()
            self.assertIn(question_id(question), restored.profile.retry_items[lesson_id])

    def test_grade_selection_back_and_mode_toggle(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory, patch("game_ui.SAVE_PATH", str(Path(directory) / "progress.json")):
            game = Game()
            game.open_world(6)
            game.click(game.buttons["back"].rect.center)
            self.assertEqual(game.state, "select")
            game.handle_key(pygame.K_TAB)
            self.assertEqual(game.mode, "academy")
            game.open_world(6)
            self.assertEqual(game.state, "world")

    def test_buddy_streak_and_feedback_button(self):
        from game_ui import Game

        with tempfile.TemporaryDirectory() as directory, patch("game_ui.SAVE_PATH", str(Path(directory) / "progress.json")):
            game = Game()
            game.open_world(0)
            game.handle_key(pygame.K_RETURN)
            self.finish_investigation(game)
            game.handle_key(pygame.K_c)
            self.assertTrue(game.buddy_message)
            self.assertGreater(game.buddy_time, 0)
            game.draw()
            for expected in (1, 2):
                game.choose(game.activity.display_choices.index(game.activity.question.answer))
                self.assertEqual(game.streak, expected)
                self.assertGreater(game.celebrate_time, 0)
                game.draw()
                game.click(game.buttons["next"].rect.center)
                self.assertEqual(game.activity.stage, "question")
            wrong = next(choice for choice in game.activity.display_choices
                         if choice != game.activity.question.answer)
            game.choose(game.activity.display_choices.index(wrong))
            self.assertEqual(game.streak, 0)
            self.assertEqual(game.best_streak, 2)
            self.assertEqual(game.celebrate_time, 0)
            game.open_world(0)
            self.assertEqual(game.best_streak, 0)
            self.assertEqual(game.buddy_time, 0)


if __name__ == "__main__":
    unittest.main()
