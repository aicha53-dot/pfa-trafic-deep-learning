from __future__ import annotations


RABAT_AGDAL_CENTER = (33.9909, -6.8498)

LOCATION_COORDINATES = {
    "Gare Rabat-Agdal": {
        "lat": 33.9995,
        "lon": -6.8572,
        "description": "Gare ferroviaire Rabat-Agdal",
    },
    "Avenue de France": {
        "lat": 33.9948,
        "lon": -6.8469,
        "description": "Axe urbain central du périmètre Agdal",
    },
    "Universite Mohammed V": {
        "lat": 33.9829,
        "lon": -6.8643,
        "description": "Université Mohammed V - secteur Agdal",
    },
    "Arribat Center": {
        "lat": 33.9921,
        "lon": -6.8472,
        "description": "Pôle commercial Arribat Center",
    },
    "Hay Riad": {
        "lat": 33.9576,
        "lon": -6.8674,
        "description": "Quartier Hay Riad",
    },
}


def get_location_coordinates(location_name: str) -> tuple[float, float]:
    point = LOCATION_COORDINATES[location_name]
    return point["lat"], point["lon"]


def get_location_description(location_name: str) -> str:
    return LOCATION_COORDINATES[location_name]["description"]
