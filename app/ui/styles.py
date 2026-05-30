from __future__ import annotations


CONGESTION_LABELS = {
    0: "Fluide",
    1: "Moderee",
    2: "Forte",
}

STATUS_STYLES = {
    "Recommandee": {"color": "#16803c", "background": "#e8f5ee"},
    "Alternative": {"color": "#b15f00", "background": "#fff3df"},
    "Congestion elevee": {"color": "#b42318", "background": "#fdecec"},
}

ROUTE_LINE_STYLES = {
    "Recommandee": {"color": "#16803c", "weight": 7, "opacity": 0.95},
    "Alternative": {"color": "#f59e0b", "weight": 5, "opacity": 0.82},
    "Congestion elevee": {"color": "#dc2626", "weight": 5, "opacity": 0.85},
}

SEGMENT_COLORS = {
    0: "#16a34a",
    1: "#f59e0b",
    2: "#dc2626",
}


def get_route_status(rank: int, total_routes: int) -> str:
    if rank == 1:
        return "Recommandee"
    if rank == total_routes and total_routes > 2:
        return "Congestion elevee"
    return "Alternative"


def style_route_rows(row):
    status = row["Statut"]
    style = STATUS_STYLES[status]
    return [
        f"background-color: {style['background']}; color: {style['color']};"
        if column in ["Rang", "Statut", "Route", "Score"]
        else ""
        for column in row.index
    ]


def format_metric(value):
    if value is None:
        return "non disponible"
    return f"{float(value):.2f}"
