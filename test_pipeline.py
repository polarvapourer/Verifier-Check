# @Author: Ibrahim Bashir
# @Date: 7 December 2026
# @Version: 1.0.0
# This script does the automatic checks. Run with: python -m unittest -v 

import unittest

from checker import distance_column_looks_wrong, find_alerts
from repair import repair_until_clear, walking_share
from trips import apply_zone_bug, make_trips


class PipelineTests(unittest.TestCase):

    def test_clean_data_has_no_alerts(self):
        # Honest distances and times should never break the speed limits.
        trips = make_trips(200, seed=1)
        self.assertEqual(find_alerts(trips), [])

    def test_twenty_walks_half_with_wrong_distance(self):
        # The briefing's "next action": 20 five-minute walks, 10 of them
        # carrying the 21.7 km zone value. Only those 10 should be flagged.
        walks = []
        for number in range(20):
            distance = 21.7 if number < 10 else 0.4
            walks.append({"id": number, "origin_zone": "Z1", "mode": "walk",
                          "distance_km": distance, "duration_min": 5})
        self.assertEqual(len(find_alerts(walks)), 10)

    def test_repair_clears_every_alert(self):
        # The loop's one job is to leave no alerts, whatever it does to the data.
        broken = apply_zone_bug(make_trips(200, seed=1))
        repaired, changed, _ = repair_until_clear(broken)
        self.assertEqual(find_alerts(repaired), [])
        self.assertGreater(changed, 0)

    def test_blind_repair_erases_walking(self):
        # The paper's finding in miniature: repairing a broken checker's alerts removes walks.
        broken = apply_zone_bug(make_trips(200, seed=1))
        repaired, _, _ = repair_until_clear(broken)
        self.assertLess(walking_share(repaired), walking_share(broken))

    def test_input_check_catches_bug_but_not_clean_data(self):
        # The guard must stay quiet on good data and speak up on broken data.
        clean = make_trips(200, seed=1)
        self.assertFalse(distance_column_looks_wrong(clean)[0])
        self.assertTrue(distance_column_looks_wrong(apply_zone_bug(clean))[0])


if __name__ == "__main__":
    unittest.main()