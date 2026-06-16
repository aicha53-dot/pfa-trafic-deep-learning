from pathlib import Path
import json

import numpy as np
import pandas as pd
import sumolib


ROOT_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"
RAW_RUNS_DIR = ROOT_DIR / "data" / "raw" / "sumo_runs"
DOCS_DIR = ROOT_DIR / "docs"

SUMO_NET_FILE = RAW_RUNS_DIR / "2026-04-25-09-15-50" / "osm.net.xml.gz"
TRAFFIC_DATASET = PROCESSED_DATA_DIR / "dataset_traffic_phase2_v3_lag_clean.csv"

EDGE_TLS_FILE = PROCESSED_DATA_DIR / "edge_traffic_light_features.csv"
EDGE_MANAGEMENT_FILE = PROCESSED_DATA_DIR / "edge_traffic_management_metrics.csv"
INTERSECTION_ISI_FILE = PROCESSED_DATA_DIR / "intersection_stress_index.csv"
TOP_CRITICAL_FILE = PROCESSED_DATA_DIR / "top_critical_traffic_segments.csv"
SUMMARY_FILE = DOCS_DIR / "phase4_traffic_management_summary.json"

CHUNK_SIZE = 1_000_000
METRIC_COLS = ["edge_id", "traveltime", "waitingTime", "timeLoss", "density"]


def build_traffic_light_features():
    net = sumolib.net.readNet(
        str(SUMO_NET_FILE),
        withPrograms=True,
        withConnections=True,
    )
    edge_to_tls: dict[str, set[str]] = {}
    for traffic_light in net.getTrafficLights():
        traffic_light_id = traffic_light.getID()
        for incoming_lane, outgoing_lane, _ in traffic_light.getConnections():
            for lane in (incoming_lane, outgoing_lane):
                if lane is None:
                    continue
                edge = lane.getEdge()
                if edge is None:
                    continue
                edge_to_tls.setdefault(edge.getID(), set()).add(traffic_light_id)

    rows = []
    for edge in net.getEdges():
        edge_id = edge.getID()
        tls_ids = sorted(edge_to_tls.get(edge_id, set()))
        rows.append(
            {
                "edge_id": edge_id,
                "near_traffic_light": int(bool(tls_ids)),
                "traffic_light_ids": ";".join(tls_ids),
                "traffic_light_count": len(tls_ids),
            }
        )

    edge_tls = pd.DataFrame(rows)
    edge_tls.to_csv(EDGE_TLS_FILE, index=False, encoding="utf-8")
    return edge_tls


def estimate_global_scale():
    sampled = []
    for chunk in pd.read_csv(
        TRAFFIC_DATASET,
        usecols=["waitingTime", "timeLoss", "density"],
        chunksize=CHUNK_SIZE,
        dtype=str,
    ):
        for col in ["waitingTime", "timeLoss", "density"]:
            chunk[col] = pd.to_numeric(chunk[col], errors="coerce")
        sampled.append(chunk.sample(frac=0.02, random_state=42))
    sample = pd.concat(sampled, ignore_index=True).fillna(0)
    scales = sample.quantile(0.95).replace(0, 1)
    return {
        "waitingTime": float(scales["waitingTime"]),
        "timeLoss": float(scales["timeLoss"]),
        "density": float(scales["density"]),
    }


def aggregate_edge_metrics():
    sums = None
    counts = None
    squared_traveltime_sums = None

    for chunk in pd.read_csv(
        TRAFFIC_DATASET,
        usecols=METRIC_COLS,
        chunksize=CHUNK_SIZE,
        dtype=str,
    ):
        chunk["edge_id"] = chunk["edge_id"].astype(str)
        for col in ["traveltime", "waitingTime", "timeLoss", "density"]:
            chunk[col] = pd.to_numeric(chunk[col], errors="coerce")
        chunk[["traveltime", "waitingTime", "timeLoss", "density"]] = chunk[
            ["traveltime", "waitingTime", "timeLoss", "density"]
        ].fillna(0)
        chunk["traveltime_squared"] = chunk["traveltime"] ** 2

        grouped_sum = chunk.groupby("edge_id")[
            ["traveltime", "waitingTime", "timeLoss", "density", "traveltime_squared"]
        ].sum()
        grouped_count = chunk.groupby("edge_id").size().rename("count")

        sums = grouped_sum if sums is None else sums.add(grouped_sum, fill_value=0)
        counts = grouped_count if counts is None else counts.add(grouped_count, fill_value=0)

    aggregated = sums.join(counts)
    for col in ["traveltime", "waitingTime", "timeLoss", "density"]:
        aggregated[f"{col}_mean"] = aggregated[col] / aggregated["count"]

    variance = (
        aggregated["traveltime_squared"] / aggregated["count"]
        - aggregated["traveltime_mean"] ** 2
    ).clip(lower=0)
    aggregated["traveltime_std"] = np.sqrt(variance)
    aggregated["traveltime_cv"] = (
        aggregated["traveltime_std"] / aggregated["traveltime_mean"].replace(0, np.nan)
    ).fillna(0)
    return aggregated.reset_index()


def build_management_metrics(edge_tls):
    scales = estimate_global_scale()
    edge_metrics = aggregate_edge_metrics()
    df = edge_metrics.merge(edge_tls, on="edge_id", how="left")
    df[["near_traffic_light", "traffic_light_count"]] = df[
        ["near_traffic_light", "traffic_light_count"]
    ].fillna(0)
    df["traffic_light_ids"] = df["traffic_light_ids"].fillna("")

    waiting_norm = (df["waitingTime_mean"] / scales["waitingTime"]).clip(0, 1)
    time_loss_norm = (df["timeLoss_mean"] / scales["timeLoss"]).clip(0, 1)
    density_norm = (df["density_mean"] / scales["density"]).clip(0, 1)
    df["intersection_stress_index"] = (
        100 * (0.40 * waiting_norm + 0.35 * time_loss_norm + 0.25 * density_norm)
    ).round(3)

    cv_scale = max(float(df["traveltime_cv"].quantile(0.95)), 1e-6)
    df["reliability_score"] = (100 * (1 - (df["traveltime_cv"] / cv_scale).clip(0, 1))).round(3)
    df["travel_time_variability"] = df["traveltime_cv"].round(6)

    output_cols = [
        "edge_id",
        "near_traffic_light",
        "traffic_light_ids",
        "traffic_light_count",
        "traveltime_mean",
        "traveltime_std",
        "travel_time_variability",
        "reliability_score",
        "waitingTime_mean",
        "timeLoss_mean",
        "density_mean",
        "intersection_stress_index",
    ]
    df[output_cols].to_csv(EDGE_MANAGEMENT_FILE, index=False, encoding="utf-8")

    top = df.sort_values("intersection_stress_index", ascending=False).head(25)
    top[output_cols].to_csv(TOP_CRITICAL_FILE, index=False, encoding="utf-8")

    tls_rows = []
    exploded = df[df["traffic_light_ids"].astype(bool)].copy()
    for _, row in exploded.iterrows():
        for tls_id in str(row["traffic_light_ids"]).split(";"):
            tls_rows.append(
                {
                    "traffic_light_id": tls_id,
                    "edge_id": row["edge_id"],
                    "intersection_stress_index": row["intersection_stress_index"],
                    "reliability_score": row["reliability_score"],
                    "timeLoss_mean": row["timeLoss_mean"],
                    "waitingTime_mean": row["waitingTime_mean"],
                    "density_mean": row["density_mean"],
                }
            )
    tls_df = pd.DataFrame(tls_rows)
    if not tls_df.empty:
        intersection_df = (
            tls_df.groupby("traffic_light_id", as_index=False)
            .agg(
                connected_edge_count=("edge_id", "nunique"),
                intersection_stress_index=("intersection_stress_index", "mean"),
                max_edge_stress_index=("intersection_stress_index", "max"),
                reliability_score=("reliability_score", "mean"),
                timeLoss_mean=("timeLoss_mean", "mean"),
                waitingTime_mean=("waitingTime_mean", "mean"),
                density_mean=("density_mean", "mean"),
            )
            .sort_values("intersection_stress_index", ascending=False)
        )
    else:
        intersection_df = pd.DataFrame()
    intersection_df.to_csv(INTERSECTION_ISI_FILE, index=False, encoding="utf-8")

    summary = {
        "sumo_net_file": str(SUMO_NET_FILE.relative_to(ROOT_DIR)),
        "traffic_dataset": str(TRAFFIC_DATASET.relative_to(ROOT_DIR)),
        "edge_count": int(len(df)),
        "near_traffic_light_edges": int(df["near_traffic_light"].sum()),
        "traffic_light_count": int(intersection_df["traffic_light_id"].nunique()) if not intersection_df.empty else 0,
        "isi_formula": "100 * (0.40*waitingTime_norm + 0.35*timeLoss_norm + 0.25*density_norm)",
        "isi_scale_quantile": 0.95,
        "reliability_formula": "100 * (1 - clipped(traveltime_cv / p95_traveltime_cv))",
        "scale_values": scales,
        "outputs": {
            "edge_traffic_light_features": str(EDGE_TLS_FILE.relative_to(ROOT_DIR)),
            "edge_traffic_management_metrics": str(EDGE_MANAGEMENT_FILE.relative_to(ROOT_DIR)),
            "intersection_stress_index": str(INTERSECTION_ISI_FILE.relative_to(ROOT_DIR)),
            "top_critical_traffic_segments": str(TOP_CRITICAL_FILE.relative_to(ROOT_DIR)),
        },
    }
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_FILE.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return df, intersection_df, summary


def main():
    if not SUMO_NET_FILE.exists():
        raise FileNotFoundError(f"SUMO network introuvable : {SUMO_NET_FILE}")
    if not TRAFFIC_DATASET.exists():
        raise FileNotFoundError(f"Dataset trafic introuvable : {TRAFFIC_DATASET}")

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    edge_tls = build_traffic_light_features()
    edge_metrics, intersection_metrics, summary = build_management_metrics(edge_tls)

    print("Phase 4 traffic management features generated")
    print("Edges:", len(edge_metrics))
    print("Edges near traffic light:", int(edge_metrics["near_traffic_light"].sum()))
    print("Traffic lights:", summary["traffic_light_count"])
    print("Top ISI edges:")
    print(
        edge_metrics.sort_values("intersection_stress_index", ascending=False)[
            ["edge_id", "near_traffic_light", "intersection_stress_index", "reliability_score"]
        ].head(10)
    )
    print("Outputs:")
    for output in summary["outputs"].values():
        print("-", output)


if __name__ == "__main__":
    main()
