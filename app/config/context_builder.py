from __future__ import annotations

from dataclasses import dataclass
from datetime import date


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

DAY_TYPE_LABELS = {
    "weekend_or_lightday": "Trafic calme",
    "weekday": "Jour ouvrable",
    "weekday_peak": "Jour ouvrable - pointe",
}

SUPPORTED_HOURS = (7, 8, 12, 17, 18, 22)

SUPPORTED_HOUR_LABELS = {
    7: "07:00",
    8: "08:00",
    12: "12:00",
    17: "17:00",
    18: "18:00",
    22: "22:00",
}

WEATHER_BY_HOUR = {
    7: "clear",
    8: "rain",
    12: "clear",
    17: "fog",
    18: "rain",
    22: "fog",
}

SERVICE_DATE_BY_HOUR = {
    7: date(2026, 1, 11),
    8: date(2026, 1, 12),
    12: date(2026, 5, 1),
    17: date(2026, 6, 16),
    18: date(2026, 7, 30),
    22: date(2026, 11, 18),
}

PUBLIC_HOLIDAY_BY_HOUR = {
    7: 1,
    8: 0,
    12: 1,
    17: 0,
    18: 1,
    22: 1,
}


@dataclass(frozen=True)
class RoutingContext:
    scenario_type: str
    hour_of_day: int

    @property
    def day_type(self) -> str:
        return SCENARIO_DAY_TYPE.get(self.scenario_type, "weekday")

    @property
    def day_type_label(self) -> str:
        return DAY_TYPE_LABELS.get(self.day_type, self.day_type)

    @property
    def calendar_day_label(self) -> str:
        if self.is_public_holiday:
            return "Jour férié"
        if self.is_weekend:
            return "Week-end"
        return "Jour ouvrable"

    @property
    def weather_condition(self) -> str:
        return WEATHER_BY_HOUR.get(self.hour_of_day, "clear")

    @property
    def service_date(self) -> date:
        return SERVICE_DATE_BY_HOUR[self.hour_of_day]

    @property
    def is_peak_hour(self) -> int:
        return 1 if self.hour_of_day in {7, 8, 17, 18} else 0

    @property
    def is_public_holiday(self) -> int:
        return PUBLIC_HOLIDAY_BY_HOUR.get(self.hour_of_day, 0)

    @property
    def is_weekend(self) -> int:
        return 1 if self.service_date.weekday() >= 5 else 0

    @property
    def label(self) -> str:
        scenario_label = SCENARIO_LABELS.get(self.scenario_type, self.scenario_type)
        return (
            f"{scenario_label} | depart a {self.hour_of_day:02d}:00 | "
            f"meteo {self.weather_condition} | {self.calendar_day_label}"
        )

    def as_display_dict(self) -> dict[str, str]:
        return {
            "Heure": SUPPORTED_HOUR_LABELS[self.hour_of_day],
            "Meteo": self.weather_condition,
            "Jour": self.calendar_day_label,
            "Profil trafic": self.calendar_day_label,
            "Date": self.service_date.isoformat(),
            "Heure de pointe": "oui" if self.is_peak_hour else "non",
            "Jour ferie": "oui" if self.is_public_holiday else "non",
            "Weekend": "oui" if self.is_weekend else "non",
        }


def build_routing_context(scenario_type: str, hour_of_day: int) -> RoutingContext:
    if int(hour_of_day) not in SUPPORTED_HOURS:
        raise ValueError(
            "Unsupported hour for the current dataset. "
            f"Available hours: {', '.join(SUPPORTED_HOUR_LABELS.values())}."
        )
    return RoutingContext(scenario_type=scenario_type, hour_of_day=int(hour_of_day))
