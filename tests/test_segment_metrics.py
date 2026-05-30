from pathlib import Path
import sys
import unittest


ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.data_access.segment_metrics import load_segment_metrics
from app.routing.demo_routes import get_candidate_routes


class SegmentMetricsTests(unittest.TestCase):
    def test_metrics_are_loaded_by_edge_id(self):
        metrics = load_segment_metrics()

        self.assertIn("-1056990347", metrics)
        self.assertIn(metrics["-1056990347"].congestion_level, [0, 1, 2])

    def test_sumo_segments_receive_metric_payload(self):
        routes = get_candidate_routes("Gare Rabat-Agdal", "Arribat Center")
        segments = routes[0].get("sumo_segments", [])

        self.assertGreater(len(segments), 0)
        self.assertIn("congestion_level", segments[0])
        self.assertIn("metrics_source", segments[0])
        self.assertIn(segments[0]["congestion_level"], [0, 1, 2])


if __name__ == "__main__":
    unittest.main()
