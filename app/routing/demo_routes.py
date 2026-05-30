from __future__ import annotations

from copy import deepcopy

from app.config.context_builder import RoutingContext
from app.config.geo_points import get_location_coordinates
from app.routing.sumo_routes import enrich_routes_with_sumo_geometry


LOCATIONS = [
    "Gare Rabat-Agdal",
    "Avenue de France",
    "Universite Mohammed V",
    "Arribat Center",
    "Hay Riad",
]


def _path(*points: str | tuple[float, float]) -> list[tuple[float, float]]:
    geometry = []
    for point in points:
        geometry.append(get_location_coordinates(point) if isinstance(point, str) else point)
    return geometry


DEMO_ROUTES = {
    ("Gare Rabat-Agdal", "Hay Riad"): [
        {
            "route_id": "Route A - Avenue de France",
            "summary": "Trajet principal, plus fluide mais legerement plus long.",
            "geometry": _path(
                "Gare Rabat-Agdal",
                "Avenue de France",
                "Arribat Center",
                (33.9768, -6.8562),
                "Hay Riad",
            ),
            "segments": [
                {
                    "segment_id": "A1",
                    "label": "Gare Agdal -> Avenue de France",
                    "length_km": 1.1,
                    "density": 6,
                    "timeLoss": 10,
                    "speed": 14.8,
                },
                {
                    "segment_id": "A2",
                    "label": "Avenue de France -> Arribat Center",
                    "length_km": 1.0,
                    "density": 8,
                    "timeLoss": 14,
                    "speed": 13.5,
                },
                {
                    "segment_id": "A3",
                    "label": "Arribat Center -> Hay Riad",
                    "length_km": 2.4,
                    "density": 10,
                    "timeLoss": 18,
                    "speed": 13.0,
                },
            ],
        },
        {
            "route_id": "Route B - Axe court charge",
            "summary": "Trajet plus court mais avec ralentissement important.",
            "geometry": _path(
                "Gare Rabat-Agdal",
                (33.9898, -6.8610),
                (33.9730, -6.8648),
                "Hay Riad",
            ),
            "segments": [
                {
                    "segment_id": "B1",
                    "label": "Gare Agdal -> Carrefour dense",
                    "length_km": 1.2,
                    "density": 24,
                    "timeLoss": 95,
                    "speed": 5.5,
                },
                {
                    "segment_id": "B2",
                    "label": "Carrefour dense -> Hay Riad",
                    "length_km": 1.7,
                    "density": 28,
                    "timeLoss": 115,
                    "speed": 4.2,
                },
            ],
        },
        {
            "route_id": "Route C - Compromis",
            "summary": "Trajet intermediaire avec congestion moderee.",
            "geometry": _path(
                "Gare Rabat-Agdal",
                "Universite Mohammed V",
                (33.9725, -6.8585),
                (33.9652, -6.8622),
                "Hay Riad",
            ),
            "segments": [
                {
                    "segment_id": "C1",
                    "label": "Gare Agdal -> Universite",
                    "length_km": 1.0,
                    "density": 13,
                    "timeLoss": 34,
                    "speed": 10.7,
                },
                {
                    "segment_id": "C2",
                    "label": "Universite -> Avenue Annakhil",
                    "length_km": 1.6,
                    "density": 15,
                    "timeLoss": 42,
                    "speed": 9.8,
                },
                {
                    "segment_id": "C3",
                    "label": "Avenue Annakhil -> Hay Riad",
                    "length_km": 1.4,
                    "density": 12,
                    "timeLoss": 30,
                    "speed": 11.2,
                },
            ],
        },
    ],
    ("Gare Rabat-Agdal", "Arribat Center"): [
        {
            "route_id": "Route A - Directe",
            "summary": "Route directe depuis la gare vers Arribat Center.",
            "geometry": _path(
                "Gare Rabat-Agdal",
                "Avenue de France",
                "Arribat Center",
            ),
            "segments": [
                {
                    "segment_id": "A1",
                    "label": "Gare Agdal -> Avenue de France",
                    "length_km": 1.1,
                    "density": 7,
                    "timeLoss": 11,
                    "speed": 14.0,
                },
                {
                    "segment_id": "A2",
                    "label": "Avenue de France -> Arribat Center",
                    "length_km": 1.0,
                    "density": 9,
                    "timeLoss": 16,
                    "speed": 13.2,
                },
            ],
        },
        {
            "route_id": "Route B - Boulevard charge",
            "summary": "Alternative courte, plus sensible aux bouchons.",
            "geometry": _path(
                "Gare Rabat-Agdal",
                (33.9962, -6.8526),
                (33.9940, -6.8497),
                "Arribat Center",
            ),
            "segments": [
                {
                    "segment_id": "B1",
                    "label": "Gare Agdal -> Rond-point",
                    "length_km": 0.8,
                    "density": 22,
                    "timeLoss": 80,
                    "speed": 6.2,
                },
                {
                    "segment_id": "B2",
                    "label": "Rond-point -> Arribat Center",
                    "length_km": 0.9,
                    "density": 25,
                    "timeLoss": 88,
                    "speed": 5.8,
                },
            ],
        },
    ],
}


def get_available_locations() -> list[str]:
    return LOCATIONS


def get_candidate_routes(
    start: str,
    destination: str,
    context: RoutingContext | None = None,
) -> list[dict]:
    if start == destination:
        return []

    direct_key = (start, destination)
    if direct_key in DEMO_ROUTES:
        return enrich_routes_with_sumo_geometry(deepcopy(DEMO_ROUTES[direct_key]), start, destination, context)

    reverse_key = (destination, start)
    if reverse_key in DEMO_ROUTES:
        routes = deepcopy(DEMO_ROUTES[reverse_key])
        for route in routes:
            route["route_id"] = route["route_id"].replace("Route", "Route retour")
            route["segments"] = list(reversed(route["segments"]))
            route["geometry"] = list(reversed(route["geometry"]))
        return enrich_routes_with_sumo_geometry(routes, start, destination, context)

    return enrich_routes_with_sumo_geometry(_generic_routes(start, destination), start, destination, context)


def _generic_routes(start: str, destination: str) -> list[dict]:
    start_point = get_location_coordinates(start)
    destination_point = get_location_coordinates(destination)
    mid_lat = (start_point[0] + destination_point[0]) / 2
    mid_lon = (start_point[1] + destination_point[1]) / 2

    return [
        {
            "route_id": "Route A - Demonstration fluide",
            "summary": f"Trajet demonstratif fluide entre {start} et {destination}.",
            "geometry": [start_point, (mid_lat + 0.004, mid_lon + 0.003), destination_point],
            "segments": [
                {
                    "segment_id": "A1",
                    "label": start,
                    "length_km": 1.0,
                    "density": 7,
                    "timeLoss": 12,
                    "speed": 14.0,
                },
                {
                    "segment_id": "A2",
                    "label": destination,
                    "length_km": 1.2,
                    "density": 9,
                    "timeLoss": 16,
                    "speed": 13.0,
                },
            ],
        },
        {
            "route_id": "Route B - Demonstration chargee",
            "summary": f"Trajet demonstratif plus charge entre {start} et {destination}.",
            "geometry": [start_point, (mid_lat - 0.004, mid_lon - 0.003), destination_point],
            "segments": [
                {
                    "segment_id": "B1",
                    "label": start,
                    "length_km": 0.9,
                    "density": 21,
                    "timeLoss": 75,
                    "speed": 6.5,
                },
                {
                    "segment_id": "B2",
                    "label": destination,
                    "length_km": 1.0,
                    "density": 24,
                    "timeLoss": 90,
                    "speed": 5.8,
                },
            ],
        },
    ]
