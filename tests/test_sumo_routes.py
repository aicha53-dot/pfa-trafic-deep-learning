from pathlib import Path
import sys
import unittest


ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.routing.demo_routes import get_candidate_routes
from app.routing.sumo_routes import MAX_SNAP_DISTANCE_M, get_snap_diagnostics


class SumoRoutesTests(unittest.TestCase):
    def test_candidate_routes_receive_sumo_geometry_when_available(self):
        routes = get_candidate_routes("Gare Rabat-Agdal", "Arribat Center")

        self.assertGreaterEqual(len(routes), 2)
        self.assertEqual(routes[0].get("geometry_source"), "SUMO network")
        self.assertGreater(len(routes[0].get("geometry", [])), 10)
        self.assertGreater(routes[0].get("sumo_length_km", 0), 0)
        self.assertLessEqual(routes[0].get("snap_start_m"), MAX_SNAP_DISTANCE_M)
        self.assertLessEqual(routes[0].get("snap_destination_m"), MAX_SNAP_DISTANCE_M)

    def test_far_destination_uses_demo_fallback_instead_of_forced_sumo_route(self):
        routes = get_candidate_routes("Gare Rabat-Agdal", "Hay Riad")
        diagnostics = get_snap_diagnostics("Gare Rabat-Agdal", "Hay Riad")

        self.assertGreater(diagnostics["max_distance_m"], diagnostics["threshold_m"])
        self.assertGreaterEqual(len(routes), 2)
        self.assertEqual(routes[0].get("geometry_source"), "demo fallback")
        self.assertIn("snap_warning", routes[0])
        self.assertNotIn("sumo_segments", routes[0])


if __name__ == "__main__":
    unittest.main()
