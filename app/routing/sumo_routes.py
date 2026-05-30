from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import gzip
import math
from pathlib import Path
import xml.etree.ElementTree as ET

import networkx as nx

from app.config.context_builder import RoutingContext
from app.config.geo_points import get_location_coordinates
from app.data_access.segment_metrics import (
    get_segment_metrics,
    load_segment_metrics_for_context,
    metrics_to_dict,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SUMO_NET = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "sumo_runs"
    / "2026-04-25-09-15-50"
    / "osm.net.xml.gz"
)

MAX_SNAP_DISTANCE_M = 600.0
MAX_ROUTE_LENGTH_FACTOR = 1.8
MIN_ROUTE_LENGTH_DIFFERENCE_M = 20.0


@dataclass(frozen=True)
class BoundaryTransform:
    conv_min_x: float
    conv_min_y: float
    conv_max_x: float
    conv_max_y: float
    lon_min: float
    lat_min: float
    lon_max: float
    lat_max: float

    def conv_to_latlon(self, x: float, y: float) -> tuple[float, float]:
        lon_ratio = (x - self.conv_min_x) / (self.conv_max_x - self.conv_min_x)
        lat_ratio = (y - self.conv_min_y) / (self.conv_max_y - self.conv_min_y)
        lon = self.lon_min + lon_ratio * (self.lon_max - self.lon_min)
        lat = self.lat_min + lat_ratio * (self.lat_max - self.lat_min)
        return lat, lon

    def latlon_to_conv(self, lat: float, lon: float) -> tuple[float, float]:
        x_ratio = (lon - self.lon_min) / (self.lon_max - self.lon_min)
        y_ratio = (lat - self.lat_min) / (self.lat_max - self.lat_min)
        x = self.conv_min_x + x_ratio * (self.conv_max_x - self.conv_min_x)
        y = self.conv_min_y + y_ratio * (self.conv_max_y - self.conv_min_y)
        return x, y


@dataclass(frozen=True)
class SnappedNode:
    node: object
    distance_m: float
    latlon: tuple[float, float]


@dataclass
class SumoRouteCandidate:
    route_id: str
    geometry: list[tuple[float, float]]
    length_km: float
    segments: list[dict]
    start_snap_m: float
    destination_snap_m: float


@lru_cache(maxsize=1)
def load_sumo_graph(net_path: str = str(DEFAULT_SUMO_NET)):
    path = Path(net_path)
    if not path.exists():
        raise FileNotFoundError(f"SUMO network not found: {path}")

    graph = nx.DiGraph()
    transform = None

    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as file:
        for _, elem in ET.iterparse(file, events=("end",)):
            if elem.tag == "location":
                transform = _parse_transform(elem.attrib)
                elem.clear()
                continue

            if elem.tag == "lane":
                continue

            if elem.tag != "edge" or elem.attrib.get("function"):
                elem.clear()
                continue

            lanes = elem.findall("lane")
            if not lanes or transform is None:
                elem.clear()
                continue

            shape = lanes[0].attrib.get("shape")
            if not shape:
                elem.clear()
                continue

            conv_points = _parse_shape(shape)
            if len(conv_points) < 2:
                elem.clear()
                continue

            start = elem.attrib.get("from") or _node_key(conv_points[0])
            end = elem.attrib.get("to") or _node_key(conv_points[-1])
            length = _shape_length(conv_points)
            geometry = [transform.conv_to_latlon(x, y) for x, y in conv_points]

            if start not in graph:
                graph.add_node(start, xy=conv_points[0])
            if end not in graph:
                graph.add_node(end, xy=conv_points[-1])
            graph.add_edge(
                start,
                end,
                weight=length,
                edge_id=elem.attrib.get("id", ""),
                geometry=geometry,
                length_m=length,
            )
            elem.clear()

    if transform is None:
        raise ValueError("SUMO network location metadata could not be read.")

    return graph, transform


def build_sumo_route_geometries(
    start_name: str,
    destination_name: str,
    max_routes: int = 3,
    context: RoutingContext | None = None,
) -> list[SumoRouteCandidate]:
    directed_graph, transform = load_sumo_graph()
    graph = directed_graph.to_undirected()
    start_snap = _nearest_node_with_distance(
        graph, transform, get_location_coordinates(start_name)
    )
    destination_snap = _nearest_node_with_distance(
        graph, transform, get_location_coordinates(destination_name)
    )

    if not _is_snap_supported(start_snap, destination_snap):
        return []

    start_node = start_snap.node
    destination_node = destination_snap.node
    if start_node == destination_node:
        return []

    candidates = []
    shortest_length_m = None
    accepted_lengths = []
    try:
        path_iter = nx.shortest_simple_paths(
            graph, start_node, destination_node, weight="weight"
        )
        for path in path_iter:
            geometry, length_m, segments = _path_to_geometry(graph, path, context)
            if shortest_length_m is None:
                shortest_length_m = length_m
            if length_m > shortest_length_m * MAX_ROUTE_LENGTH_FACTOR:
                break
            if _is_duplicate_length(length_m, accepted_lengths):
                continue
            if len(geometry) >= 2:
                accepted_lengths.append(length_m)
                candidates.append(
                    SumoRouteCandidate(
                        route_id=f"SUMO route {len(candidates) + 1}",
                        geometry=geometry,
                        length_km=length_m / 1000.0,
                        segments=segments,
                        start_snap_m=start_snap.distance_m,
                        destination_snap_m=destination_snap.distance_m,
                    )
                )
            if len(candidates) >= max_routes:
                break
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return []

    return candidates


def enrich_routes_with_sumo_geometry(
    routes: list[dict],
    start_name: str,
    destination_name: str,
    context: RoutingContext | None = None,
) -> list[dict]:
    sumo_routes = build_sumo_route_geometries(start_name, destination_name, len(routes), context)
    if not sumo_routes:
        snap_diagnostics = get_snap_diagnostics(start_name, destination_name)
        fallback_routes = []
        for route in routes:
            route_copy = dict(route)
            route_copy["geometry_source"] = route_copy.get(
                "geometry_source", "demo fallback"
            )
            route_copy["snap_diagnostics"] = snap_diagnostics
            if not snap_diagnostics.get("is_supported", False):
                route_copy["snap_warning"] = (
                    "Un point est trop eloigne du reseau SUMO local pour produire "
                    "un trace routier fiable."
                )
            fallback_routes.append(route_copy)
        return fallback_routes

    enriched = []
    snap_diagnostics = get_snap_diagnostics(start_name, destination_name)
    for index, route in enumerate(routes):
        route_copy = dict(route)
        if index < len(sumo_routes):
            sumo_route = sumo_routes[index]
            route_copy["geometry"] = sumo_route.geometry
            route_copy["geometry_source"] = "SUMO network"
            route_copy["sumo_length_km"] = round(sumo_route.length_km, 3)
            route_copy["sumo_segments"] = sumo_route.segments
            route_copy["snap_start_m"] = round(sumo_route.start_snap_m, 1)
            route_copy["snap_destination_m"] = round(sumo_route.destination_snap_m, 1)
            route_copy["snap_diagnostics"] = snap_diagnostics
        else:
            route_copy["geometry_source"] = route_copy.get("geometry_source", "demo fallback")
        enriched.append(route_copy)

    return enriched


def get_snap_diagnostics(start_name: str, destination_name: str) -> dict:
    directed_graph, transform = load_sumo_graph()
    graph = directed_graph.to_undirected()
    start_snap = _nearest_node_with_distance(
        graph, transform, get_location_coordinates(start_name)
    )
    destination_snap = _nearest_node_with_distance(
        graph, transform, get_location_coordinates(destination_name)
    )
    max_distance = max(start_snap.distance_m, destination_snap.distance_m)
    return {
        "start_distance_m": round(start_snap.distance_m, 1),
        "destination_distance_m": round(destination_snap.distance_m, 1),
        "max_distance_m": round(max_distance, 1),
        "threshold_m": round(MAX_SNAP_DISTANCE_M, 1),
        "is_supported": max_distance <= MAX_SNAP_DISTANCE_M,
    }


def _parse_transform(attributes: dict[str, str]) -> BoundaryTransform:
    conv_min_x, conv_min_y, conv_max_x, conv_max_y = _parse_bounds(
        attributes["convBoundary"]
    )
    lon_min, lat_min, lon_max, lat_max = _parse_bounds(attributes["origBoundary"])
    return BoundaryTransform(
        conv_min_x=conv_min_x,
        conv_min_y=conv_min_y,
        conv_max_x=conv_max_x,
        conv_max_y=conv_max_y,
        lon_min=lon_min,
        lat_min=lat_min,
        lon_max=lon_max,
        lat_max=lat_max,
    )


def _parse_bounds(value: str) -> tuple[float, float, float, float]:
    return tuple(float(part) for part in value.split(","))  # type: ignore[return-value]


def _parse_shape(shape: str) -> list[tuple[float, float]]:
    points = []
    for point in shape.split():
        x, y = point.split(",")
        points.append((float(x), float(y)))
    return points


def _node_key(point: tuple[float, float]) -> tuple[float, float]:
    return round(point[0], 2), round(point[1], 2)


def _shape_length(points: list[tuple[float, float]]) -> float:
    return sum(
        math.dist(points[index - 1], points[index])
        for index in range(1, len(points))
    )


def _nearest_node(
    graph: nx.DiGraph,
    transform: BoundaryTransform,
    latlon: tuple[float, float],
):
    return _nearest_node_with_distance(graph, transform, latlon).node


def _nearest_node_with_distance(
    graph: nx.DiGraph,
    transform: BoundaryTransform,
    latlon: tuple[float, float],
) -> SnappedNode:
    target_x, target_y = transform.latlon_to_conv(*latlon)
    nearest = min(
        graph.nodes,
        key=lambda node: math.dist(graph.nodes[node]["xy"], (target_x, target_y)),
    )
    distance_m = math.dist(graph.nodes[nearest]["xy"], (target_x, target_y))
    nearest_latlon = transform.conv_to_latlon(*graph.nodes[nearest]["xy"])
    return SnappedNode(node=nearest, distance_m=distance_m, latlon=nearest_latlon)


def _is_snap_supported(start_snap: SnappedNode, destination_snap: SnappedNode) -> bool:
    return (
        start_snap.distance_m <= MAX_SNAP_DISTANCE_M
        and destination_snap.distance_m <= MAX_SNAP_DISTANCE_M
    )


def _is_duplicate_length(length_m: float, accepted_lengths: list[float]) -> bool:
    return any(
        abs(length_m - accepted_length) < MIN_ROUTE_LENGTH_DIFFERENCE_M
        for accepted_length in accepted_lengths
    )


def _path_to_geometry(
    graph: nx.DiGraph,
    path: list,
    context: RoutingContext | None = None,
) -> tuple[list[tuple[float, float]], float, list[dict]]:
    geometry = []
    length_m = 0.0
    segments = []
    metrics_by_edge = load_segment_metrics_for_context(context)

    for start, end in zip(path[:-1], path[1:]):
        edge_data = graph[start][end]
        edge_geometry = edge_data["geometry"]
        edge_id = str(edge_data.get("edge_id", ""))
        if geometry and edge_geometry:
            geometry.extend(edge_geometry[1:])
        else:
            geometry.extend(edge_geometry)
        length_m += edge_data["length_m"]

        metrics = get_segment_metrics(edge_id, metrics_by_edge)
        segments.append(
            {
                "edge_id": edge_id,
                "geometry": edge_geometry,
                "length_km": edge_data["length_m"] / 1000.0,
                "context_label": context.label if context else "global",
                **metrics_to_dict(metrics),
            }
        )

    return geometry, length_m, segments
