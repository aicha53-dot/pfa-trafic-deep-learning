from pathlib import Path
import csv
import shutil
import subprocess
import textwrap
import xml.etree.ElementTree as ET

import pandas as pd
import sumolib


ROOT_DIR = Path(__file__).resolve().parents[2]
RAW_RUNS_DIR = ROOT_DIR / "data" / "raw" / "sumo_runs"
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"
DOCS_DIR = ROOT_DIR / "docs"

PLAN_A_RUN_DIR = RAW_RUNS_DIR / "phase1_07_faible"
PLAN_B_RUN_DIR = RAW_RUNS_DIR / "phase4_tls_plan_b_07_faible"
PLAN_A_CSV = PLAN_A_RUN_DIR / "edgeData_faible_07.csv"
PLAN_B_XML = PLAN_B_RUN_DIR / "edgeData_phase4_plan_b_07_faible.xml"
PLAN_B_CSV = PLAN_B_RUN_DIR / "edgeData_phase4_plan_b_07_faible.csv"
PLAN_B_TLS_FILE = PLAN_B_RUN_DIR / "tls_plan_b.add.xml"
COMPARISON_CSV = PROCESSED_DATA_DIR / "traffic_light_plan_ab_comparison.csv"
PLAN_B_SUMMARY = DOCS_DIR / "phase4_tls_plan_b_summary.md"

FILES_TO_COPY = (
    "osm.net.xml.gz",
    "osm.poly.xml.gz",
    "osm.view.xml",
    "osm.passenger.trips.xml",
)


def build_plan_b_tls_file():
    net = sumolib.net.readNet(
        str(PLAN_A_RUN_DIR / "osm.net.xml.gz"),
        withPrograms=True,
        withConnections=True,
    )
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<additional xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/additional_file.xsd">',
    ]

    for traffic_light in net.getTrafficLights():
        programs = traffic_light.getPrograms()
        if not programs:
            continue
        _, program = next(iter(programs.items()))
        lines.append(
            f'    <tlLogic id="{traffic_light.getID()}" type="static" programID="phase4_plan_b" offset="0">'
        )
        for phase in program.getPhases():
            state = phase.state
            has_green = "G" in state or "g" in state
            has_yellow = "y" in state
            duration = float(phase.duration)
            if has_green and not has_yellow:
                duration = max(3.0, round(duration * 1.10, 1))
            lines.append(f'        <phase duration="{duration:g}" state="{state}"/>')
        lines.append("    </tlLogic>")

    lines.append("</additional>")
    PLAN_B_TLS_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_output_add():
    content = textwrap.dedent(
        """\
        <?xml version="1.0" encoding="UTF-8"?>
        <additional xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/additional_file.xsd">
           <edgeData id="phase4_plan_b_07_faible" period="60" file="edgeData_phase4_plan_b_07_faible.xml"/>
        </additional>
        """
    )
    (PLAN_B_RUN_DIR / "output.add.xml").write_text(content, encoding="utf-8")


def write_sumocfg():
    content = textwrap.dedent(
        """\
        <?xml version="1.0" encoding="UTF-8"?>
        <sumoConfiguration xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/sumoConfiguration.xsd">
            <input>
                <net-file value="osm.net.xml.gz"/>
                <route-files value="osm.passenger.trips.xml"/>
                <additional-files value="osm.poly.xml.gz,output.add.xml,tls_plan_b.add.xml"/>
            </input>
            <output>
                <tripinfo-output value="tripinfos.xml"/>
                <statistic-output value="stats.xml"/>
            </output>
            <processing>
                <ignore-route-errors value="true"/>
                <tls.actuated.jam-threshold value="30"/>
            </processing>
            <routing>
                <device.rerouting.adaptation-steps value="18"/>
                <device.rerouting.adaptation-interval value="10"/>
            </routing>
            <report>
                <verbose value="true"/>
                <duration-log.statistics value="true"/>
                <no-step-log value="true"/>
            </report>
            <gui_only>
                <gui-settings-file value="osm.view.xml"/>
            </gui_only>
        </sumoConfiguration>
        """
    )
    (PLAN_B_RUN_DIR / "osm.sumocfg").write_text(content, encoding="utf-8")


def prepare_plan_b_run():
    PLAN_B_RUN_DIR.mkdir(parents=True, exist_ok=True)
    for filename in FILES_TO_COPY:
        source = PLAN_A_RUN_DIR / filename
        if not source.exists():
            raise FileNotFoundError(f"Fichier introuvable pour Plan B : {source}")
        shutil.copy2(source, PLAN_B_RUN_DIR / filename)
    write_output_add()
    write_sumocfg()
    build_plan_b_tls_file()


def run_plan_b_if_needed():
    if PLAN_B_XML.exists() and PLAN_B_XML.stat().st_size > 0:
        return
    log_file = PLAN_B_RUN_DIR / "phase4_tls_plan_b.log"
    with log_file.open("w", encoding="utf-8") as log:
        subprocess.run(
            ["sumo", "-c", "osm.sumocfg"],
            cwd=PLAN_B_RUN_DIR,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
        )


def xml_to_csv_if_needed():
    if PLAN_B_CSV.exists() and PLAN_B_CSV.stat().st_size > 0:
        return

    columns = [
        "interval_begin",
        "interval_end",
        "edge_id",
        "traveltime",
        "density",
        "occupancy",
        "waitingTime",
        "timeLoss",
        "speed",
        "speedRelative",
        "entered",
        "left",
        "flow",
    ]
    with PLAN_B_CSV.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        for _, elem in ET.iterparse(PLAN_B_XML, events=("end",)):
            if elem.tag != "interval":
                continue
            begin = elem.attrib.get("begin", "")
            end = elem.attrib.get("end", "")
            for edge in elem.findall("edge"):
                writer.writerow(
                    {
                        "interval_begin": begin,
                        "interval_end": end,
                        "edge_id": edge.attrib.get("id", ""),
                        "traveltime": edge.attrib.get("traveltime", ""),
                        "density": edge.attrib.get("density", ""),
                        "occupancy": edge.attrib.get("occupancy", ""),
                        "waitingTime": edge.attrib.get("waitingTime", ""),
                        "timeLoss": edge.attrib.get("timeLoss", ""),
                        "speed": edge.attrib.get("speed", ""),
                        "speedRelative": edge.attrib.get("speedRelative", ""),
                        "entered": edge.attrib.get("entered", ""),
                        "left": edge.attrib.get("left", ""),
                        "flow": edge.attrib.get("flow", ""),
                    }
                )
            elem.clear()


def summarize_plan(csv_file: Path, plan_name: str):
    df = pd.read_csv(csv_file, usecols=["traveltime", "waitingTime", "timeLoss", "density"])
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    return {
        "plan": plan_name,
        "rows": len(df),
        "traveltime_mean": df["traveltime"].mean(),
        "waitingTime_mean": df["waitingTime"].mean(),
        "timeLoss_mean": df["timeLoss"].mean(),
        "density_mean": df["density"].mean(),
    }


def compare_plans():
    if not PLAN_A_CSV.exists():
        raise FileNotFoundError(f"CSV Plan A introuvable : {PLAN_A_CSV}")
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    rows = [
        summarize_plan(PLAN_A_CSV, "Plan A - actuel"),
        summarize_plan(PLAN_B_CSV, "Plan B - green +10%"),
    ]
    comparison = pd.DataFrame(rows)
    comparison.to_csv(COMPARISON_CSV, index=False, encoding="utf-8")

    delta = comparison.iloc[1][["traveltime_mean", "waitingTime_mean", "timeLoss_mean", "density_mean"]] - comparison.iloc[0][["traveltime_mean", "waitingTime_mean", "timeLoss_mean", "density_mean"]]
    comparison_markdown = _simple_markdown_table(comparison)
    delta_markdown = _simple_markdown_table(delta.reset_index().rename(columns={"index": "metric"}))
    text = [
        "# Phase 4 - Comparaison Plan A / Plan B des feux",
        "",
        "Comparaison exploratoire executee sur le run leger `phase1_07_faible`.",
        "",
        "Plan B : les phases vertes statiques des 34 feux SUMO sont allongees de 10 %, les phases jaunes/rouges restent inchangees.",
        "",
        "Cette comparaison est volontairement limitee : elle prouve la faisabilite technique sans relancer toute la campagne SUMO.",
        "",
        "## Resultats moyens",
        "",
        comparison_markdown,
        "",
        "## Delta Plan B - Plan A",
        "",
        delta_markdown,
        "",
        "Un delta negatif sur `timeLoss_mean` ou `waitingTime_mean` indiquerait une amelioration moyenne sur ce run representatif.",
    ]
    PLAN_B_SUMMARY.write_text("\n".join(text) + "\n", encoding="utf-8")
    return comparison


def _simple_markdown_table(df: pd.DataFrame) -> str:
    columns = list(df.columns)
    lines = [
        "| " + " | ".join(str(col) for col in columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
    ]
    for row in df.itertuples(index=False):
        values = []
        for value in row:
            if isinstance(value, float):
                values.append(f"{value:.6f}")
            else:
                values.append(str(value))
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)


def main():
    prepare_plan_b_run()
    run_plan_b_if_needed()
    xml_to_csv_if_needed()
    comparison = compare_plans()
    print("Plan A / Plan B comparison generated")
    print(comparison)
    print("Output:", COMPARISON_CSV)
    print("Summary:", PLAN_B_SUMMARY)


if __name__ == "__main__":
    main()
