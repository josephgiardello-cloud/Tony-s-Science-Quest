import json
import math
import unittest
from copy import deepcopy
from dataclasses import asdict, replace

from inquiry import INVESTIGATIONS, InvestigationResult, InvestigationSession
from learning import LearnerProfile
from shade_shelter import RUN_SECONDS, ShadeShelter


def record_trial(lab, observation="I watched what changed.", assisted=False):
    lab.run()
    lab.observe(observation)
    if not lab.measure(lab.reading, assisted=assisted):
        raise AssertionError("The instrument's reading should be accepted.")
    lab.record()


def complete_lab(grade="K", prediction=1):
    lab = InvestigationSession(grade)
    lab.predict(prediction)
    lab.finish_setup()
    record_trial(lab)
    lab.change_setting(0, 1)
    record_trial(lab, assisted=True)
    lab.build_model()
    for index in range(3):
        lab.add_model_node(index)
    lab.check_model()
    lab.select_evidence(0)
    lab.select_evidence(1)
    if not lab.conclude(lab.definition.conclusion) or lab.result is None:
        raise AssertionError("A completed investigation needs its result.")
    return lab


class InvestigationTests(unittest.TestCase):
    def test_shelter_dragging_requires_observation_and_measures_only_on_the_tile(self):
        scene = ShadeShelter(InvestigationSession("K"), (2, 0, 1))
        scene.act("predict:1")
        controls = tuple(scene.lab.settings[1:])
        scene.pointer_down((1500, 365))
        scene.pointer_move((1050, 365))
        scene.pointer_up((1050, 365))
        self.assertEqual(scene.lab.settings[0], 0)
        scene.act("run")
        scene.act("observe:1")
        self.assertEqual(scene.lab.stage, "observation")
        self.assertIn("Watch", scene.feedback)
        scene.update(RUN_SECONDS)
        scene.act("observe:1")
        scene.pointer_down((350, 680))
        scene.pointer_up((500, 500))
        self.assertEqual(scene.lab.stage, "measurement")
        self.assertEqual(scene.lab.support_count, 0)
        scene.pointer_down((350, 680))
        scene.pointer_move((1050, 670))
        scene.pointer_up((1050, 670))
        self.assertEqual(scene.lab.stage, "recording")
        self.assertEqual(scene.lab.support_count, 1)
        scene.act("record")
        self.assertEqual(scene.lab.trials[0].settings[1:], controls)
        self.assertEqual(scene.lab.trials[0].observation, "I looked for a shadow.")
        scene.act("run")
        self.assertEqual(scene.lab.stage, "experiment")
        self.assertIn("Change", scene.feedback)

    def test_shelter_requires_a_model_and_cited_comparison_before_a_home(self):
        scene = ShadeShelter(InvestigationSession("2"), (2, 0, 1))
        scene.act("predict:1")
        for setting in (2, 0):
            scene.act(f"roof:{setting}")
            scene.act("run")
            scene.update(RUN_SECONDS)
            scene.act("observe:2")
            if setting == 2:
                scene.pointer_down((350, 680))
                scene.pointer_up((350, 680))
            else:
                scene.act("measure")
            scene.act("record")
        scene.act("compare")
        for node in (2, 0, 1):
            scene.act(f"node:{node}")
        self.assertEqual(scene.lab.stage, "model")
        self.assertEqual(scene.lab.revisions, 1)
        scene.act("rebuild")
        for node in range(3):
            rect = scene.source_rect(scene.model_order.index(node))
            target = scene.model_rect(node)
            scene.pointer_down(rect.center)
            if node == 0:
                scene.pointer_up(rect.center)
            else:
                scene.pointer_move(rect.center)
                self.assertEqual(scene.drag_position.y, rect.centery)
                scene.pointer_up(target.center)
        self.assertEqual(scene.lab.stage, "conclusion")
        scene.act("home:1")
        self.assertIsNone(scene.lab.result)
        scene.act("photo:0")
        scene.act("photo:1")
        scene.act("home:0")
        self.assertIsNone(scene.lab.result)
        scene.pointer_down((1050, 750))
        scene.pointer_up(scene.home_rect(1).center)
        self.assertEqual(scene.lab.stage, "complete")
        self.assertIsNotNone(scene.lab.result)
        result = scene.lab.result
        if result is None:
            self.fail("A shelter needs a saved investigation result.")
        self.assertEqual(result.prediction, 1)
        self.assertEqual(result.support_count, 2)
        self.assertEqual(result.evidence_indices, (0, 1))
        self.assertEqual(InvestigationResult.from_dict(json.loads(json.dumps(asdict(result)))), result)
        self.assertTrue(all(not evidence.independent for evidence in result.evidence))

    def test_shelter_does_not_accept_two_photos_of_the_same_roof_setting(self):
        scene = ShadeShelter(InvestigationSession("1"), (1, 2, 0))
        scene.act("predict:0")
        for setting in (2, 0, 2):
            scene.act(f"roof:{setting}")
            scene.act("run")
            scene.update(RUN_SECONDS)
            scene.act("observe:0")
            scene.act("measure")
            scene.act("record")
        scene.act("compare")
        for node in range(3):
            scene.act(f"node:{node}")
        scene.act("photo:0")
        scene.act("photo:2")
        scene.act("home:0")
        self.assertEqual(scene.lab.stage, "conclusion")
        self.assertIsNone(scene.lab.result)
        self.assertIn("different roof", scene.feedback)

    def test_simulations_produce_measurable_effects_with_fixed_controls(self):
        sunlight = INVESTIGATIONS["sunlight"]
        self.assertEqual(sunlight.simulate((0, 1, 1)), 25)
        self.assertEqual(sunlight.simulate((2, 1, 1)), 33)
        ramps = INVESTIGATIONS["ramps"]
        self.assertEqual(ramps.simulate((0, 0, 0)), 50)
        self.assertEqual(ramps.simulate((2, 0, 0)), 150)
        self.assertEqual(ramps.simulate((2, 2, 0)), 75)
        self.assertEqual(ramps.simulate((2, 0, 2)), 150)
        cooling = INVESTIGATIONS["cooling"]
        self.assertEqual(cooling.simulate((0, 0, 0)), 38.2)
        self.assertEqual(cooling.simulate((2, 0, 0)), 45.1)
        for definition in INVESTIGATIONS.values():
            with self.assertRaises(ValueError):
                definition.simulate((True, 0, 0))
            with self.assertRaises(ValueError):
                definition.simulate((3, 0, 0))

    def test_wrong_prediction_can_be_revised_without_losing_evidence(self):
        for grade in ("K", "4", "8"):
            with self.subTest(grade=grade):
                lab = complete_lab(grade)
                self.assertEqual(lab.stage, "complete")
                self.assertIn("changed your first idea", lab.feedback)
                result = lab.result
                self.assertIsNotNone(result)
                self.assertEqual(result.support_count, 1)
                self.assertTrue(all(not evidence.independent for evidence in result.evidence))
                restored = InvestigationResult.from_dict(json.loads(json.dumps(asdict(result))))
                self.assertEqual(restored, result)
                with self.assertRaises(ValueError):
                    lab.conclude(lab.definition.conclusion)

    def test_comparison_requires_two_different_settings_with_locked_controls(self):
        lab = InvestigationSession("3")
        with self.assertRaises(ValueError):
            lab.run()
        lab.predict(0)
        lab.change_setting(1, 1)
        lab.finish_setup()
        with self.assertRaises(ValueError):
            lab.build_model()
        record_trial(lab)
        with self.assertRaisesRegex(ValueError, "control"):
            lab.change_setting(1, 1)
        with self.assertRaisesRegex(ValueError, "Change the test"):
            lab.run()
        with self.assertRaises(ValueError):
            lab.build_model()
        lab.change_setting(0, 1)
        record_trial(lab)
        lab.change_setting(0, -1)
        record_trial(lab)
        lab.build_model()
        for index in (2, 1, 0):
            lab.add_model_node(index)
        self.assertFalse(lab.check_model())
        self.assertEqual(lab.stage, "model")
        lab.clear_model()
        for index in (0, 1, 2):
            lab.add_model_node(index)
        self.assertTrue(lab.check_model())
        lab.select_evidence(0)
        lab.select_evidence(2)
        self.assertFalse(lab.conclude(lab.definition.conclusion))
        lab.select_evidence(1)
        self.assertFalse(lab.conclude(lab.definition.alternatives[0]))
        self.assertTrue(lab.conclude(lab.definition.conclusion))
        self.assertEqual(lab.result.revisions, 2)

    def test_observation_and_measurement_are_required_before_recording(self):
        lab = InvestigationSession("6")
        lab.predict(0)
        lab.finish_setup()
        lab.run()
        with self.assertRaises(ValueError):
            lab.observe(" ")
        with self.assertRaises(ValueError):
            lab.record()
        lab.observe("The thermometer reading fell.")
        for value in (math.nan, math.inf, -math.inf):
            with self.assertRaises(ValueError):
                lab.measure(value)
        self.assertFalse(lab.measure(lab.reading + 1))
        self.assertEqual(lab.stage, "measurement")
        self.assertFalse(lab.trials)
        self.assertTrue(lab.measure(lab.reading))
        self.assertEqual(lab.stage, "recording")
        lab.record()
        self.assertEqual(lab.trials[0].observation, "The thermometer reading fell.")
        self.assertEqual(lab.result, None)

    def test_trial_limit_still_allows_comparison_and_support_is_not_mastery(self):
        lab = InvestigationSession("2")
        lab.predict(0)
        lab.finish_setup()
        for trial in range(6):
            if trial:
                lab.change_setting(0, 1)
            record_trial(lab, assisted=True)
        with self.assertRaisesRegex(ValueError, "6 trials"):
            lab.run()
        self.assertEqual(lab.stage, "experiment")
        lab.build_model()
        self.assertEqual(lab.stage, "model")
        self.assertEqual(lab.support_count, 6)

    def test_bad_saved_results_are_rejected_instead_of_granting_evidence(self):
        result = complete_lab().result
        data = json.loads(json.dumps(asdict(result)))
        for key, value in (("prediction", True), ("version", 2), ("grade", "9"),
                           ("completed_at", "2026-01-01"), ("model", [2, 1, 0]),
                           ("evidence_indices", [0, 0]), ("conclusion", "A guess")):
            broken = deepcopy(data)
            broken[key] = value
            with self.subTest(field=key), self.assertRaises(ValueError):
                InvestigationResult.from_dict(broken)
        for field, value in (("measurement", math.nan), ("measurement", 999),
                             ("measurement", 10 ** 400), ("settings", [False, 0, 0]),
                             ("observation", "")):
            broken = deepcopy(data)
            broken["trials"][0][field] = value
            with self.subTest(field=field, value=repr(value)[:20]), self.assertRaises(ValueError):
                InvestigationResult.from_dict(broken)

    def test_concept_evidence_is_cross_grade_but_not_quiz_or_independent_mastery(self):
        profile = LearnerProfile()
        profile.record("K:0:old_broad_skill", "old-question", True, False, "story")
        self.assertFalse(profile.evidence_for("ps.sunlight.warming"))
        first = complete_lab("K").result
        profile.record_investigation(first)
        profile.record_investigation(first)
        profile.record_investigation(complete_lab("2").result)
        profile.record_investigation(complete_lab("8").result)
        self.assertEqual(len(profile.evidence_for("ps.sunlight.warming")), 2)
        self.assertEqual(len(profile.evidence_for("ps.energy.insulation")), 1)
        self.assertEqual(profile.practice_mastery("ps.sunlight.warming"), (False, 0, 0))
        with self.assertRaises(ValueError):
            profile.record_investigation(replace(first, prediction=0))
        with self.assertRaises(ValueError):
            profile.evidence_for("not-a-science-skill")


if __name__ == "__main__":
    unittest.main()
