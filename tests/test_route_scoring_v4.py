from pathlib import Path
import sys
import unittest


ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.data_access.edge_predictor import EdgeCongestionPredictor
from app.domain.route_recommender import RouteRecommender
from app.routing.demo_routes import get_candidate_routes


class RouteScoringV4Tests(unittest.TestCase):
    def test_edge_predictor_can_predict_known_sumo_edge(self):
        recommender = RouteRecommender()
        predictor = EdgeCongestionPredictor(recommender.model)

        prediction = predictor.predict_edge("-456780522#3")

        self.assertIn(prediction, [0, 1, 2])

    def test_route_score_uses_real_sumo_edges_when_available(self):
        routes = get_candidate_routes("Gare Rabat-Agdal", "Arribat Center")
        recommender = RouteRecommender()
        evaluation = recommender.evaluate_route(routes[0])

        self.assertGreater(evaluation.segment_count, 2)
        self.assertTrue(all(segment.segment_id for segment in evaluation.segments))
        self.assertTrue(all(segment.length_km > 0 for segment in evaluation.segments))
        self.assertTrue(all(segment.predicted_congestion_level in [0, 1, 2] for segment in evaluation.segments))


if __name__ == "__main__":
    unittest.main()
