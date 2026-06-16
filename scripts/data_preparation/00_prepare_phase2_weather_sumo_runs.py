from pathlib import Path
import shutil
import textwrap


ROOT_DIR = Path(__file__).resolve().parents[2]
RAW_RUNS_DIR = ROOT_DIR / "data" / "raw" / "sumo_runs"

HOURS = (7, 8, 12, 17, 18, 22)
SCENARIOS = {
    "faible": {
        "template": RAW_RUNS_DIR / "2026-04-25-09-57-47",
        "fringe_factor": 4,
        "insertion_density": 25,
    },
    "moyen": {
        "template": RAW_RUNS_DIR / "2026-04-25-09-45-29",
        "fringe_factor": 6,
        "insertion_density": 40,
    },
    "fort": {
        "template": RAW_RUNS_DIR / "2026-04-25-09-15-50",
        "fringe_factor": 8,
        "insertion_density": 60,
    },
}

WEATHER_SETTINGS = {
    "rain": {"speed_factor": 0.85},
    "fog": {"speed_factor": 0.70},
}
WEATHER_BY_HOUR = {
    7: "clear",
    8: "rain",
    12: "clear",
    17: "fog",
    18: "rain",
    22: "fog",
}

FILES_TO_COPY = (
    "osm.net.xml.gz",
    "osm.poly.xml.gz",
    "osm.view.xml",
    "osm_bbox.osm.xml.gz",
    "osm.netccfg",
    "osm.polycfg",
)


def write_output_add(run_dir: Path, scenario: str, hour: int, weather: str) -> None:
    output_name = f"edgeData_{scenario}_{hour:02d}_{weather}.xml"
    content = textwrap.dedent(
        f"""\
        <?xml version="1.0" encoding="UTF-8"?>
        <additional xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/additional_file.xsd">
           <edgeData id="phase2_{scenario}_{hour:02d}_{weather}" period="60" file="{output_name}"/>
        </additional>
        """
    )
    (run_dir / "output.add.xml").write_text(content, encoding="utf-8")


def write_sumocfg(run_dir: Path) -> None:
    content = textwrap.dedent(
        """\
        <?xml version="1.0" encoding="UTF-8"?>
        <sumoConfiguration xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/sumoConfiguration.xsd">
            <input>
                <net-file value="osm.net.xml.gz"/>
                <route-files value="osm.passenger.trips.xml"/>
                <additional-files value="osm.poly.xml.gz,output.add.xml"/>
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
    (run_dir / "osm.sumocfg").write_text(content, encoding="utf-8")


def write_build_bat(run_dir: Path, scenario_settings: dict, hour: int, speed_factor: float) -> None:
    begin = hour * 3600
    end = (hour + 1) * 3600
    trip_attributes = f'departLane=\\"best\\" speedFactor=\\"{speed_factor:.2f}\\"'
    command = (
        'python "%SUMO_HOME%\\tools\\randomTrips.py" -n osm.net.xml.gz '
        f'--fringe-factor {scenario_settings["fringe_factor"]} '
        f'--insertion-density {scenario_settings["insertion_density"]} '
        f'-o osm.passenger.trips.xml -r osm.passenger.rou.xml -b {begin} -e {end} '
        f'--trip-attributes "{trip_attributes}" '
        '--fringe-start-attributes "departSpeed=\\"max\\"" '
        '--validate --remove-loops '
        '--via-edge-types highway.motorway,highway.motorway_link,highway.trunk_link,'
        'highway.primary_link,highway.secondary_link,highway.tertiary_link '
        '--vehicle-class passenger --vclass passenger --prefix veh --min-distance 300 '
        '--min-distance.fringe 10 --allow-fringe.min-length 1000 --lanes --seed 42'
    )
    (run_dir / "build.bat").write_text(command + "\n", encoding="utf-8")


def write_run_bat(run_dir: Path) -> None:
    (run_dir / "run.bat").write_text("sumo -c osm.sumocfg\n", encoding="utf-8")


def write_xml_to_csv(run_dir: Path, scenario: str, hour: int, weather: str) -> None:
    xml_name = f"edgeData_{scenario}_{hour:02d}_{weather}.xml"
    csv_name = f"edgeData_{scenario}_{hour:02d}_{weather}.csv"
    content = textwrap.dedent(
        f"""\
        import csv
        import xml.etree.ElementTree as ET
        from pathlib import Path

        BASE_DIR = Path(__file__).resolve().parent
        xml_file = BASE_DIR / "{xml_name}"
        csv_file = BASE_DIR / "{csv_name}"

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

        tree = ET.parse(xml_file)
        root = tree.getroot()
        rows = []

        for interval in root.findall("interval"):
            begin = interval.attrib.get("begin", "")
            end = interval.attrib.get("end", "")
            for edge in interval.findall("edge"):
                rows.append({{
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
                }})

        with open(csv_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)

        print(f"Fichier CSV cree : {{csv_file}}")
        print(f"Nombre de lignes : {{len(rows)}}")
        """
    )
    (run_dir / "xml_to_csv.py").write_text(content, encoding="utf-8")


def prepare_run(scenario: str, scenario_settings: dict, hour: int, weather: str, speed_factor: float) -> Path:
    run_dir = RAW_RUNS_DIR / f"phase2_{hour:02d}_{scenario}_{weather}"
    run_dir.mkdir(parents=True, exist_ok=True)

    template_dir = scenario_settings["template"]
    for filename in FILES_TO_COPY:
        source = template_dir / filename
        if not source.exists():
            raise FileNotFoundError(f"Fichier template introuvable : {source}")
        shutil.copy2(source, run_dir / filename)

    write_output_add(run_dir, scenario, hour, weather)
    write_sumocfg(run_dir)
    write_build_bat(run_dir, scenario_settings, hour, speed_factor)
    write_run_bat(run_dir)
    write_xml_to_csv(run_dir, scenario, hour, weather)
    return run_dir


def main() -> None:
    prepared = []
    for hour in HOURS:
        weather = WEATHER_BY_HOUR[hour]
        if weather == "clear":
            continue
        for scenario, scenario_settings in SCENARIOS.items():
            prepared.append(
                prepare_run(
                    scenario=scenario,
                    scenario_settings=scenario_settings,
                    hour=hour,
                    weather=weather,
                    speed_factor=WEATHER_SETTINGS[weather]["speed_factor"],
                )
            )

    print("Runs SUMO Phase 2 meteo prepares :")
    for run_dir in prepared:
        print("-", run_dir.relative_to(ROOT_DIR))
    print("\nLes heures clear reutilisent les CSV Phase 1 deja valides.")
    print("Pour chaque dossier non-clear : lancer build.bat, puis run.bat, puis python xml_to_csv.py.")


if __name__ == "__main__":
    main()
