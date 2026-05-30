from __future__ import annotations

from dataclasses import dataclass


SCENARIO_LABELS = {
    "faible": "Trafic faible",
    "moyen": "Trafic moyen",
    "fort": "Trafic fort",
}

SCENARIO_DAY_TYPE = {
    "faible": "weekend_or_lightday",
    "moyen": "weekday",
    "fort": "weekday_peak",
}

SUPPORTED_HOURS = (0, 1)

SUPPORTED_HOUR_LABELS = {
    0: "00:00",
    1: "01:00",
}


@dataclass(frozen=True)
class RoutingContext:
    scenario_type: str
    hour_of_day: int

    @property
    def day_type(self) -> str:
        return SCENARIO_DAY_TYPE.get(self.scenario_type, "weekday")

    @property
    def is_weekend(self) -> int:
        return 1 if self.day_type == "weekend_or_lightday" else 0

    @property
    def label(self) -> str:
        scenario_label = SCENARIO_LABELS.get(self.scenario_type, self.scenario_type)
        return f"{scenario_label} | départ à {self.hour_of_day:02d}:00 | {self.day_type}"


def build_routing_context(scenario_type: str, hour_of_day: int) -> RoutingContext:
    if int(hour_of_day) not in SUPPORTED_HOURS:
        raise ValueError(
            "Unsupported hour for the current dataset. "
            f"Available hours: {', '.join(SUPPORTED_HOUR_LABELS.values())}."
        )
    return RoutingContext(scenario_type=scenario_type, hour_of_day=int(hour_of_day))
