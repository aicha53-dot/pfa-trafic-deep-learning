from pathlib import Path
import sys
import unittest


ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.domain.route_recommender import RouteRecommender


class RouteRecommenderTests(unittest.TestCase):
    def setUp(self):
        self.recommender = RouteRecommender(model_path=None)

    def test_more_congested_route_has_worse_score(self):
        fluid_route = {
            "route_id": "fluid",
            "segments": [{"length_km": 1.0, "density": 4, "timeLoss": 5, "speed": 15}],
        }
        congested_route = {
            "route_id": "congested",
            "segments": [{"length_km": 1.0, "density": 28, "timeLoss": 110, "speed": 3}],
        }

        fluid_score = self.recommender.evaluate_route(fluid_route).score
        congested_score = self.recommender.evaluate_route(congested_route).score

        self.assertGreater(congested_score, fluid_score)

    def test_recommendation_ranks_simple_routes(self):
        result = self.recommender.recommend(
            [
                {
                    "route_id": "bad",
                    "segments": [
                        {"length_km": 1.0, "density": 25, "timeLoss": 100, "speed": 4}
                    ],
                },
                {
                    "route_id": "good",
                    "segments": [
                        {"length_km": 1.0, "density": 5, "timeLoss": 8, "speed": 14}
                    ],
                },
            ]
        )

        self.assertEqual(result["best_route"].route_id, "good")
        self.assertEqual(result["alternatives"][0].route_id, "bad")

    def test_empty_route_does_not_crash(self):
        route = self.recommender.evaluate_route({"route_id": "empty", "segments": []})

        self.assertEqual(route.segment_count, 0)
        self.assertEqual(route.score, float("inf"))

    def test_minimal_segment_input_is_supported(self):
        route = self.recommender.evaluate_route({"route_id": "minimal", "segments": [{}]})

        self.assertEqual(route.segment_count, 1)
        self.assertEqual(route.total_length_km, 1.0)
        self.assertGreaterEqual(route.score, 0.0)


if __name__ == "__main__":
    unittest.main()
