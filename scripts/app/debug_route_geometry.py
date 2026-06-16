from __future__ import annotations

from pathlib import Path
import sys


ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from app.config.context_builder import build_routing_context  # noqa: E402
from app.domain.route_recommender import RouteRecommender  # noqa: E402
from app.routing.demo_routes import get_candidate_routes  # noqa: E402
from app.ui.map_view import clean_geometry, detect_coordinate_format, route_bounds  # noqa: E402
from app.ui.results_view import get_ranked_routes  # noqa: E402


def main():
    start = "Gare Rabat-Agdal"
    destination = "Arribat Center"
    context = build_routing_context("moyen", 8)

    candidate_routes = get_candidate_routes(start, destination, context)
    result = RouteRecommender().recommend(candidate_routes, context)
    ranked_routes = get_ranked_routes(result)

    print(f"Start: {start}")
    print(f"Destination: {destination}")
    print(f"Context: {context.label}")
    print(f"Candidate routes: {len(candidate_routes)}")
    print(f"Ranked routes: {len(ranked_routes)}")
    print(f"Best route: {result['best_route'].route_id if result['best_route'] else 'N/A'}")
    print()

    for route in candidate_routes:
        geometry = clean_geometry(route.get("geometry", []))
        bounds = route_bounds(geometry) if geometry else None
        print(route.get("route_id", "N/A"))
        print(f"  source: {route.get('geometry_source', 'N/A')}")
        print(f"  segments: {len(route.get('sumo_segments', route.get('segments', [])))}")
        print(f"  geometry points: {len(geometry)}")
        print(f"  first point: {geometry[0] if geometry else 'N/A'}")
        print(f"  last point: {geometry[-1] if geometry else 'N/A'}")
        print(f"  coordinate format: {detect_coordinate_format(geometry)}")
        if bounds:
            print(
                "  bounds: "
                f"lat {bounds['lat_min']:.6f} -> {bounds['lat_max']:.6f}, "
                f"lon {bounds['lon_min']:.6f} -> {bounds['lon_max']:.6f}"
            )
        print()


if __name__ == "__main__":
    main()
