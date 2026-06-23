from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

import joblib
import numpy as np
import pandas as pd

from app.config.context_builder import RoutingContext
from app.config.model_paths import MODEL_PATH
from app.data_access.edge_predictor import (
    EdgeCongestionPredictor,
    patch_sklearn_model_compatibility,
)


DEFAULT_MODEL_PATH = MODEL_PATH


@dataclass(frozen=True)
class RouteScoreConfig:
    congestion_weight: float = 0.50
    time_loss_weight: float = 0.25
    density_weight: float = 0.15
    speed_weight: float = 0.10
    default_segment_length_km: float = 1.0
    reference_time_loss: float = 120.0
    reference_density: float = 30.0
    reference_speed: float = 16.67


@dataclass(frozen=True)
class SegmentEvaluation:
    segment_id: str
    length_km: float
    predicted_congestion_level: int
    congestion_component: float
    time_loss_component: float
    density_component: float
    speed_component: float
    segment_score: float
    reliability_score: float | None = None
    intersection_stress_index: float | None = None
    near_traffic_light: int = 0


@dataclass(frozen=True)
class RouteEvaluation:
    route_id: str
    score: float
    total_length_km: float
    average_congestion_level: float
    segment_count: int
    explanation: str
    segments: list[SegmentEvaluation]
    average_reliability_score: float | None = None
    average_intersection_stress_index: float | None = None
    traffic_light_segment_count: int = 0


class RouteRecommender:
    """Rank candidate routes using traffic predictions and interpretable penalties."""

    def __init__(
        self,
        model_path: str | Path | None = DEFAULT_MODEL_PATH,
        config: RouteScoreConfig | None = None,
        context: RoutingContext | None = None,
    ):
        self.config = config or RouteScoreConfig()
        self.context = context
        self.model_path = Path(model_path) if model_path else None
        self.model = self._load_model(self.model_path) if self.model_path else None
        self.edge_predictor = EdgeCongestionPredictor(self.model)

    def recommend(
        self,
        routes: Sequence[Mapping[str, Any]],
        context: RoutingContext | None = None,
    ) -> dict[str, Any]:
        if context is not None:
            self.context = context
        evaluations = [self.evaluate_route(route) for route in routes]
        valid_routes = [route for route in evaluations if route.segment_count > 0]

        if not valid_routes:
            return {
                "best_route": None,
                "alternatives": [],
                "routes": evaluations,
                "explanation": "Aucune route exploitable: toutes les routes sont vides.",
            }

        ranked_routes = sorted(valid_routes, key=lambda route: route.score)
        best_route = ranked_routes[0]

        return {
            "best_route": best_route,
            "alternatives": ranked_routes[1:],
            "routes": evaluations,
            "context": self.context,
            "explanation": (
                f"La route {best_route.route_id} est recommandee car elle a le score "
                f"global le plus faible ({best_route.score:.3f})."
            ),
        }

    def evaluate_route(self, route: Mapping[str, Any]) -> RouteEvaluation:
        route_id = str(route.get("route_id", "unknown_route"))
        segments = list(route.get("sumo_segments") or route.get("segments", []))

        if not segments:
            return RouteEvaluation(
                route_id=route_id,
                score=float("inf"),
                total_length_km=0.0,
                average_congestion_level=0.0,
                segment_count=0,
                explanation="Route vide: aucun segment a evaluer.",
                segments=[],
                average_reliability_score=None,
                average_intersection_stress_index=None,
                traffic_light_segment_count=0,
            )

        if route.get("sumo_segments"):
            evaluated_segments = [self.evaluate_sumo_segment(segment) for segment in segments]
        else:
            evaluated_segments = [self.evaluate_segment(segment) for segment in segments]
        total_length = sum(segment.length_km for segment in evaluated_segments)
        weighted_score = sum(
            segment.segment_score * segment.length_km for segment in evaluated_segments
        ) / total_length
        weighted_congestion = sum(
            segment.predicted_congestion_level * segment.length_km
            for segment in evaluated_segments
        ) / total_length
        weighted_reliability = self._weighted_optional_average(
            evaluated_segments,
            "reliability_score",
        )
        weighted_isi = self._weighted_optional_average(
            evaluated_segments,
            "intersection_stress_index",
        )
        traffic_light_segment_count = sum(
            int(segment.near_traffic_light) for segment in evaluated_segments
        )

        return RouteEvaluation(
            route_id=route_id,
            score=weighted_score,
            total_length_km=total_length,
            average_congestion_level=weighted_congestion,
            segment_count=len(evaluated_segments),
            explanation=(
                f"Score {weighted_score:.3f} calcule sur {len(evaluated_segments)} "
                f"segments et {total_length:.2f} km."
            ),
            segments=evaluated_segments,
            average_reliability_score=weighted_reliability,
            average_intersection_stress_index=weighted_isi,
            traffic_light_segment_count=traffic_light_segment_count,
        )

    def evaluate_segment(self, segment: Mapping[str, Any]) -> SegmentEvaluation:
        length_km = self._positive_float(
            segment.get("length_km", self.config.default_segment_length_km),
            fallback=self.config.default_segment_length_km,
        )
        congestion_level = self.predict_congestion_level(segment)

        congestion_component = congestion_level / 2.0
        time_loss_component = self._bounded_ratio(
            segment.get("timeLoss", 0.0), self.config.reference_time_loss
        )
        density_component = self._bounded_ratio(
            segment.get("density", 0.0), self.config.reference_density
        )
        speed_component = self._speed_penalty(segment.get("speed", 0.0))

        cfg = self.config
        segment_score = (
            cfg.congestion_weight * congestion_component
            + cfg.time_loss_weight * time_loss_component
            + cfg.density_weight * density_component
            + cfg.speed_weight * speed_component
        )

        return SegmentEvaluation(
            segment_id=str(segment.get("segment_id", segment.get("edge_id", "unknown_segment"))),
            length_km=length_km,
            predicted_congestion_level=congestion_level,
            congestion_component=congestion_component,
            time_loss_component=time_loss_component,
            density_component=density_component,
            speed_component=speed_component,
            segment_score=segment_score,
            reliability_score=self._optional_float(segment.get("reliability_score")),
            intersection_stress_index=self._optional_float(
                segment.get("intersection_stress_index")
            ),
            near_traffic_light=int(segment.get("near_traffic_light") or 0),
        )

    def evaluate_sumo_segment(self, segment: Mapping[str, Any]) -> SegmentEvaluation:
        length_km = self._positive_float(
            segment.get("length_km", self.config.default_segment_length_km),
            fallback=self.config.default_segment_length_km,
        )
        edge_id = str(segment.get("edge_id", "unknown_edge"))
        congestion_level = self.predict_edge_congestion_level(edge_id, segment)

        congestion_component = congestion_level / 2.0
        time_loss_component = self._bounded_ratio(
            segment.get("time_loss", 0.0), self.config.reference_time_loss
        )
        density_component = self._bounded_ratio(
            segment.get("density", 0.0), self.config.reference_density
        )
        speed_component = self._speed_penalty(segment.get("speed", 0.0))

        cfg = self.config
        segment_score = (
            cfg.congestion_weight * congestion_component
            + cfg.time_loss_weight * time_loss_component
            + cfg.density_weight * density_component
            + cfg.speed_weight * speed_component
        )

        return SegmentEvaluation(
            segment_id=edge_id,
            length_km=length_km,
            predicted_congestion_level=congestion_level,
            congestion_component=congestion_component,
            time_loss_component=time_loss_component,
            density_component=density_component,
            speed_component=speed_component,
            segment_score=segment_score,
            reliability_score=self._optional_float(segment.get("reliability_score")),
            intersection_stress_index=self._optional_float(
                segment.get("intersection_stress_index")
            ),
            near_traffic_light=int(segment.get("near_traffic_light") or 0),
        )

    def predict_congestion_level(self, segment: Mapping[str, Any]) -> int:
        feature_order = self.edge_predictor.feature_order
        if self.model is not None and self._has_model_features(segment, feature_order):
            features = pd.DataFrame(
                [[float(segment.get(col, 0.0)) for col in feature_order]],
                columns=feature_order,
            )
            return int(self.model.predict(features)[0])

        return self._rule_based_congestion_level(segment)

    def predict_edge_congestion_level(self, edge_id: str, segment: Mapping[str, Any]) -> int:
        if "congestion_level" in segment:
            return int(segment.get("congestion_level", 1))

        if self.edge_predictor is not None:
            prediction = self.edge_predictor.predict_edge(edge_id, self.context)
            if prediction is not None:
                return prediction

        return self._rule_based_congestion_level(segment)

    @staticmethod
    def _load_model(model_path: Path | None):
        if model_path is None or not model_path.exists():
            return None
        return patch_sklearn_model_compatibility(joblib.load(model_path))

    @staticmethod
    def _has_model_features(segment: Mapping[str, Any], feature_order: Sequence[str]) -> bool:
        return all(feature in segment for feature in feature_order)

    def _rule_based_congestion_level(self, segment: Mapping[str, Any]) -> int:
        density = self._bounded_ratio(segment.get("density", 0.0), self.config.reference_density)
        time_loss = self._bounded_ratio(
            segment.get("timeLoss", segment.get("time_loss", 0.0)),
            self.config.reference_time_loss,
        )
        speed_penalty = self._speed_penalty(segment.get("speed", 0.0))
        congestion_proxy = 0.45 * density + 0.35 * time_loss + 0.20 * speed_penalty

        if congestion_proxy >= 0.66:
            return 2
        if congestion_proxy >= 0.33:
            return 1
        return 0

    def _speed_penalty(self, value: Any) -> float:
        speed = max(float(value or 0.0), 0.0)
        if speed <= 0.0:
            return 1.0
        return float(np.clip(1.0 - (speed / self.config.reference_speed), 0.0, 1.0))

    @staticmethod
    def _bounded_ratio(value: Any, reference: float) -> float:
        if reference <= 0:
            raise ValueError("La valeur de reference doit etre strictement positive.")
        return float(np.clip(float(value or 0.0) / reference, 0.0, 1.0))

    @staticmethod
    def _positive_float(value: Any, fallback: float) -> float:
        numeric_value = float(value or fallback)
        return numeric_value if numeric_value > 0 else fallback

    @staticmethod
    def _optional_float(value: Any) -> float | None:
        if value is None:
            return None
        try:
            numeric_value = float(value)
        except (TypeError, ValueError):
            return None
        if np.isnan(numeric_value):
            return None
        return numeric_value

    @staticmethod
    def _weighted_optional_average(
        segments: Sequence[SegmentEvaluation],
        attribute_name: str,
    ) -> float | None:
        values = [
            (getattr(segment, attribute_name), segment.length_km)
            for segment in segments
            if getattr(segment, attribute_name) is not None
        ]
        total_weight = sum(weight for _, weight in values)
        if total_weight <= 0:
            return None
        return sum(float(value) * weight for value, weight in values) / total_weight


def route_evaluation_to_dict(route: RouteEvaluation) -> dict[str, Any]:
    return {
        "route_id": route.route_id,
        "score": route.score,
        "total_length_km": route.total_length_km,
        "average_congestion_level": route.average_congestion_level,
        "average_reliability_score": route.average_reliability_score,
        "average_intersection_stress_index": route.average_intersection_stress_index,
        "traffic_light_segment_count": route.traffic_light_segment_count,
        "segment_count": route.segment_count,
        "explanation": route.explanation,
        "segments": [segment.__dict__ for segment in route.segments],
    }
