from pathlib import Path
import sys
import unittest


ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.config.context_builder import build_routing_context
from app.data_access.edge_predictor import load_edge_feature_table
from app.domain.route_recommender import RouteRecommender
from app.routing.demo_routes import get_candidate_routes


class ContextualRoutingTests(unittest.TestCase):
    def test_context_rejects_hour_not_available_in_dataset(self):
        with self.assertRaises(ValueError):
            build_routing_context("moyen", 8)

    def test_context_changes_edge_feature_aggregation(self):
        weak_context = build_routing_context("faible", 0)
        strong_context = build_routing_context("fort", 0)

        weak_features = load_edge_feature_table(
            scenario_type=weak_context.scenario_type,
            hour_of_day=weak_context.hour_of_day,
        )
        strong_features = load_edge_feature_table(
            scenario_type=strong_context.scenario_type,
            hour_of_day=strong_context.hour_of_day,
        )

        edge_id = "-1056990347"
        self.assertIn(edge_id, weak_features.index)
        self.assertIn(edge_id, strong_features.index)
        self.assertNotEqual(
            float(weak_features.loc[edge_id, "density"]),
            float(strong_features.loc[edge_id, "density"]),
        )

    def test_route_score_changes_with_context(self):
        recommender = RouteRecommender()
        weak_context = build_routing_context("faible", 0)
        strong_context = build_routing_context("fort", 0)

        weak_routes = get_candidate_routes("Gare Rabat-Agdal", "Arribat Center", weak_context)
        strong_routes = get_candidate_routes("Gare Rabat-Agdal", "Arribat Center", strong_context)

        weak_score = recommender.recommend(weak_routes, weak_context)["best_route"].score
        strong_score = recommender.recommend(strong_routes, strong_context)["best_route"].score

        self.assertNotEqual(round(weak_score, 4), round(strong_score, 4))


if __name__ == "__main__":
    unittest.main()
