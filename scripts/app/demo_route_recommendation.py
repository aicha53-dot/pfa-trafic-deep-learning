import json
from pathlib import Path
import sys


ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from app.domain.route_recommender import RouteRecommender, route_evaluation_to_dict


def build_demo_routes():
    return [
        {
            "route_id": "route_A_fluide",
            "segments": [
                {"segment_id": "A1", "length_km": 1.2, "density": 5, "timeLoss": 8, "speed": 14.5},
                {"segment_id": "A2", "length_km": 0.9, "density": 8, "timeLoss": 12, "speed": 13.8},
                {"segment_id": "A3", "length_km": 1.1, "density": 6, "timeLoss": 10, "speed": 15.2},
            ],
        },
        {
            "route_id": "route_B_plus_courte_mais_chargee",
            "segments": [
                {"segment_id": "B1", "length_km": 0.8, "density": 22, "timeLoss": 85, "speed": 7.0},
                {"segment_id": "B2", "length_km": 0.7, "density": 28, "timeLoss": 110, "speed": 4.5},
            ],
        },
        {
            "route_id": "route_C_intermediaire",
            "segments": [
                {"segment_id": "C1", "length_km": 1.0, "density": 13, "timeLoss": 35, "speed": 10.5},
                {"segment_id": "C2", "length_km": 1.0, "density": 15, "timeLoss": 40, "speed": 10.0},
                {"segment_id": "C3", "length_km": 0.8, "density": 12, "timeLoss": 30, "speed": 11.0},
            ],
        },
    ]


def main():
    recommender = RouteRecommender()
    result = recommender.recommend(build_demo_routes())

    output = {
        "best_route": route_evaluation_to_dict(result["best_route"])
        if result["best_route"]
        else None,
        "alternatives": [route_evaluation_to_dict(route) for route in result["alternatives"]],
        "explanation": result["explanation"],
    }

    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
