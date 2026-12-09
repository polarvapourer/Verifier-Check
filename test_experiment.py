# @Author: Ibrahim Bashir
# @Date: 9 December 2026
# @Version: 1.0.0
# This file checks the new experiment code. Run with: python -m unittest -v

import unittest

from conditions import CONDITIONS
from experiment import count_actions, effects, run_all
from llm_repair import build_prompt, make_ollama_repairer, parse_reply
from probes import make_probe_trips
from rules import exposure
from scripted import make_scripted_repairer

C0, C1, C2, C3 = CONDITIONS


class ProbeTests(unittest.TestCase):

    def test_each_cell_is_hit_by_the_intended_rules(self):
        # The whole design rests on this: each cell must trigger exactly the rules we claim.
        expected = {
            "long_slow": "two_km",
            "long_fast": "both",
            "short_fast": "speed",
            "short_slow": "none",
        }
        for trip in make_probe_trips(50, seed=3):
            self.assertEqual(exposure(trip, C3), expected[trip["cell"]], trip)

    def test_switched_off_rules_never_apply(self):
        for trip in make_probe_trips(20, seed=3):
            self.assertEqual(exposure(trip, C0), "none")


class ScriptedTests(unittest.TestCase):

    def test_control_condition_changes_nothing(self):
        trips = make_probe_trips(100, seed=1)
        results = run_all(trips, make_scripted_repairer(0.5, 0.5))
        self.assertEqual(count_actions(results["C0 neither"])["keep"], 400)

    def test_planted_effects_are_recovered(self):
        # Plant known dials (50% of speed trips deleted, 20% of 2 km trips deleted), and check that the analysis reads them back. 200 trips are exposed to each rule.
        trips = make_probe_trips(100, seed=1)
        results = run_all(trips, make_scripted_repairer(0.5, 0.2))
        found = effects(results, "delete")
        self.assertEqual(found["speed effect"], 100)
        self.assertEqual(found["2 km effect"], 40)

    def test_speed_only_trips_are_untouched_by_the_2km_dial(self):
        trips = make_probe_trips(100, seed=1)
        results = run_all(trips, make_scripted_repairer(0.0, 1.0))
        # With the speed dial at zero, short_fast trips must never be deleted.
        self.assertEqual(count_actions(results["C1 speed only"], "short_fast")["delete"], 0)
        self.assertEqual(count_actions(results["C3 both"], "short_fast")["delete"], 0)


class OllamaParsingTests(unittest.TestCase):

    def test_prompt_contains_only_the_switched_on_rules(self):
        trip = make_probe_trips(1, seed=1)[1]  # a long_fast walk
        self.assertNotIn("Rule:", build_prompt(trip, C1))
        self.assertNotIn("speed checker", build_prompt(trip, C2))
        both = build_prompt(trip, C3)
        self.assertIn("Rule:", both)
        self.assertIn("speed checker", both)

    def test_good_and_bad_replies(self):
        self.assertEqual(parse_reply('{"action": "delete", "reason": "duplicate entry"}')["action"], "delete")
        self.assertEqual(parse_reply("not json")["action"], "invalid")
        self.assertEqual(parse_reply('{"action": "rm -rf"}')["action"], "invalid")

    def test_repairer_uses_the_injected_fake(self):
        # A fake "model" that always answers keep, so no Ollama is needed.
        fake = lambda model, prompt, seed, temperature: '{"action": "keep", "reason": "fine"}'
        repair = make_ollama_repairer("fake-model", seed=1, ask=fake)
        trip = make_probe_trips(1, seed=1)[0]
        self.assertEqual(repair(trip, C3)["action"], "keep")


if __name__ == "__main__":
    unittest.main()