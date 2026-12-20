from __future__ import annotations

import argparse
import csv
import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np


DEFAULT_START_DATE = date(2024, 1, 1)
DEFAULT_END_DATE = date(2025, 12, 31)
DEFAULT_SEED = 42
DEFAULT_LOCATIONS = 100


ZONE_PROFILES = [
    ("Central", 21.1458, 79.0882, 1.20),
    ("West", 21.1494, 79.0605, 1.05),
    ("East", 21.1418, 79.1150, 1.00),
    ("South", 21.1208, 79.0834, 0.98),
    ("North", 21.1754, 79.0950, 0.95),
    ("Northwest", 21.1602, 79.0464, 0.92),
    ("Northeast", 21.1658, 79.1322, 0.94),
    ("Airport Belt", 21.0928, 79.0568, 1.08),
    ("MIDC Belt", 21.1035, 79.1395, 1.12),
    ("Ring Road", 21.1304, 79.1508, 1.15),
]

ROAD_TYPES = {
    "arterial": {"density_bias": 1.18, "speed_limit": (40, 60), "lanes": (4, 8), "capacity": 1.15},
    "collector": {"density_bias": 1.00, "speed_limit": (30, 50), "lanes": (3, 6), "capacity": 1.00},
    "local": {"density_bias": 0.78, "speed_limit": (20, 40), "lanes": (2, 4), "capacity": 0.72},
    "market_road": {"density_bias": 1.22, "speed_limit": (20, 35), "lanes": (2, 4), "capacity": 0.84},
    "ring_road": {"density_bias": 1.15, "speed_limit": (40, 60), "lanes": (4, 8), "capacity": 1.12},
    "flyover_approach": {"density_bias": 1.10, "speed_limit": (30, 50), "lanes": (3, 6), "capacity": 0.98},
}

INTERSECTION_TYPES = ["signalized", "roundabout", "t_junction", "four_way", "merge_ramp", "pedestrian_crossing"]

EVENT_TYPES = ["none", "religious", "sports", "political", "festival", "market_fair", "exam", "parade"]

WEATHER_TYPES = ["clear", "hot", "hazy", "fog", "drizzle", "rain", "heavy_rain", "thunderstorm", "dust_storm"]

WEEKEND_DAYS = {5, 6}


@dataclass(frozen=True)
class LocationProfile:
    location_id: str
    location_name: str
    zone: str
    ward: str
    latitude: float
    longitude: float
    road_type: str
    intersection_type: str
    lanes: int
    speed_limit_kmph: int
    distance_to_police_station_km: float
    distance_to_hospital_km: float
    base_density: float
    base_risk: float
    capacity_factor: float
    event_sensitivity: float
    roadwork_sensitivity: float


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a synthetic MargRakshak traffic-risk dataset."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs") / "margrakshak_synthetic_traffic_risk_dataset.csv",
        help="CSV file to write.",
    )
    parser.add_argument(
        "--locations",
        type=int,
        default=DEFAULT_LOCATIONS,
        help="Number of synthetic locations to generate.",
    )
    parser.add_argument(
        "--start-date",
        type=lambda s: datetime.strptime(s, "%Y-%m-%d").date(),
        default=DEFAULT_START_DATE,
        help="Dataset start date in YYYY-MM-DD.",
    )
    parser.add_argument(
        "--end-date",
        type=lambda s: datetime.strptime(s, "%Y-%m-%d").date(),
        default=DEFAULT_END_DATE,
        help="Dataset end date in YYYY-MM-DD.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_SEED,
        help="Random seed for reproducibility.",
    )
    return parser.parse_args()


def seasonal_weather(month: int, rng: np.random.Generator) -> tuple[str, float, float, float]:
    if month in (11, 12, 1):
        choices = ["clear", "hazy", "fog", "drizzle"]
        weights = [0.52, 0.24, 0.14, 0.10]
        temp = rng.normal(22.0, 4.5)
        visibility = rng.normal(8.5, 1.2)
        rainfall = max(0.0, rng.gamma(0.7, 0.8))
    elif month in (2, 3):
        choices = ["clear", "hot", "hazy", "dust_storm"]
        weights = [0.45, 0.28, 0.22, 0.05]
        temp = rng.normal(31.5, 4.0)
        visibility = rng.normal(8.0, 1.0)
        rainfall = max(0.0, rng.gamma(0.5, 0.6))
    elif month in (4, 5):
        choices = ["hot", "hazy", "dust_storm", "thunderstorm", "clear"]
        weights = [0.44, 0.24, 0.10, 0.12, 0.10]
        temp = rng.normal(38.5, 3.8)
        visibility = rng.normal(7.2, 1.2)
        rainfall = max(0.0, rng.gamma(0.4, 0.5))
    else:
        choices = ["rain", "heavy_rain", "thunderstorm", "drizzle", "clear"]
        weights = [0.42, 0.12, 0.15, 0.16, 0.15]
        temp = rng.normal(29.5, 2.8)
        visibility = rng.normal(6.5, 1.8)
        rainfall = max(0.0, rng.gamma(2.0, 6.0))

    weather = rng.choice(choices, p=np.array(weights) / np.sum(weights))
    if weather == "clear":
        rainfall = min(rainfall, 0.2)
    elif weather == "drizzle":
        rainfall = max(rainfall, rng.uniform(0.3, 2.0))
    elif weather == "rain":
        rainfall = max(rainfall, rng.uniform(3.0, 14.0))
    elif weather == "heavy_rain":
        rainfall = max(rainfall, rng.uniform(15.0, 45.0))
    elif weather == "thunderstorm":
        rainfall = max(rainfall, rng.uniform(6.0, 32.0))
    elif weather == "fog":
        visibility = min(visibility, rng.uniform(1.5, 4.5))
    elif weather == "hazy":
        visibility = min(visibility, rng.uniform(3.5, 7.5))
    elif weather == "dust_storm":
        visibility = min(visibility, rng.uniform(1.5, 5.5))

    visibility = float(np.clip(visibility, 0.5, 10.0))
    temp = float(np.clip(temp, 12.0, 46.0))
    rainfall = float(np.clip(rainfall, 0.0, 60.0))
    return str(weather), temp, rainfall, visibility


def make_locations(rng: np.random.Generator, count: int) -> list[LocationProfile]:
    zone_indices = np.repeat(np.arange(len(ZONE_PROFILES)), math.ceil(count / len(ZONE_PROFILES)))[:count]
    rng.shuffle(zone_indices)

    road_type_names = np.array(list(ROAD_TYPES.keys()))
    intersection_names = np.array(INTERSECTION_TYPES)

    locations: list[LocationProfile] = []
    for i in range(count):
        zone_name, center_lat, center_lon, zone_risk = ZONE_PROFILES[int(zone_indices[i])]
        road_type = str(rng.choice(road_type_names, p=np.array([0.24, 0.22, 0.16, 0.14, 0.16, 0.08])))
        road_meta = ROAD_TYPES[road_type]
        intersection_type = str(rng.choice(intersection_names))
        lanes = int(rng.integers(road_meta["lanes"][0], road_meta["lanes"][1] + 1))
        speed_limit = int(rng.integers(road_meta["speed_limit"][0], road_meta["speed_limit"][1] + 1))

        lat = float(center_lat + rng.normal(0, 0.012))
        lon = float(center_lon + rng.normal(0, 0.014))

        location_id = f"NG{i + 1:03d}"
        location_name = f"{zone_name} {intersection_type.replace('_', ' ').title()} {i + 1:02d}"
        ward = f"{zone_name[:3].upper()}-{(i % 14) + 1:02d}"

        distance_to_police = float(np.clip(rng.normal(3.2 if zone_name == "Central" else 4.8, 1.4), 0.4, 10.5))
        distance_to_hospital = float(np.clip(rng.normal(2.1 if zone_name in {"Central", "West"} else 3.4, 1.2), 0.3, 11.5))
        base_density = float(
            np.clip(
                rng.normal(240 * road_meta["density_bias"] * (1.0 + 0.10 * zone_risk), 42.0),
                80.0,
                540.0,
            )
        )
        base_risk = float(np.clip(rng.normal(14.0 + 6.0 * zone_risk, 2.8), 6.0, 26.0))
        capacity_factor = float(road_meta["capacity"] * rng.uniform(0.92, 1.12))
        event_sensitivity = float(np.clip(rng.normal(1.0 + (0.15 if zone_name in {"Central", "West", "Ring Road"} else 0.0), 0.08), 0.85, 1.30))
        roadwork_sensitivity = float(np.clip(rng.normal(1.0 + (0.10 if road_type in {"arterial", "ring_road"} else 0.0), 0.06), 0.85, 1.25))

        locations.append(
            LocationProfile(
                location_id=location_id,
                location_name=location_name,
                zone=zone_name,
                ward=ward,
                latitude=lat,
                longitude=lon,
                road_type=road_type,
                intersection_type=intersection_type,
                lanes=lanes,
                speed_limit_kmph=speed_limit,
                distance_to_police_station_km=distance_to_police,
                distance_to_hospital_km=distance_to_hospital,
                base_density=base_density,
                base_risk=base_risk,
                capacity_factor=capacity_factor,
                event_sensitivity=event_sensitivity,
                roadwork_sensitivity=roadwork_sensitivity,
            )
        )

    return locations


def build_roadwork_matrix(rng: np.random.Generator, locations: list[LocationProfile], days: int) -> np.ndarray:
    matrix = np.zeros((days, len(locations)), dtype=bool)
    for loc_idx, location in enumerate(locations):
        num_windows = 4
        for _ in range(num_windows):
            start = int(rng.integers(0, days - 8))
            duration = int(rng.integers(5, 19))
            if location.road_type in {"arterial", "ring_road", "flyover_approach"}:
                duration += int(rng.integers(2, 6))
            end = min(days, start + duration)
            matrix[start:end, loc_idx] = True
    return matrix


def traffic_hour_factor(hour: int) -> float:
    morning_peak = math.exp(-((hour - 9.0) ** 2) / 5.5)
    evening_peak = math.exp(-((hour - 18.0) ** 2) / 6.5)
    night_drop = math.exp(-((hour - 3.0) ** 2) / 4.5)
    lunch_wave = math.exp(-((hour - 13.0) ** 2) / 8.0)
    return 0.42 + 0.78 * morning_peak + 0.90 * evening_peak + 0.18 * lunch_wave - 0.20 * night_drop


def weather_risk(weather: str) -> float:
    mapping = {
        "clear": 0.0,
        "hot": 2.0,
        "hazy": 3.0,
        "fog": 5.0,
        "drizzle": 2.5,
        "rain": 6.0,
        "heavy_rain": 10.0,
        "thunderstorm": 9.0,
        "dust_storm": 5.5,
    }
    return mapping.get(weather, 0.0)


def event_probability(day_of_week: int, month: int, location: LocationProfile) -> float:
    base = 0.015
    if day_of_week in WEEKEND_DAYS:
        base += 0.018
    if month in (8, 9, 10, 11):
        base += 0.016
    if location.zone in {"Central", "West", "Ring Road"}:
        base += 0.012
    if location.road_type in {"market_road", "arterial"}:
        base += 0.008
    return min(base, 0.14)


def choose_event_type(rng: np.random.Generator, month: int, is_weekend: bool) -> str:
    weights = np.array([0.08, 0.12, 0.10, 0.20, 0.24, 0.14, 0.06, 0.06], dtype=float)
    if month in (8, 9, 10, 11):
        weights[3] += 0.08
        weights[4] += 0.10
    if is_weekend:
        weights[1] += 0.05
        weights[5] += 0.05
    weights = weights / weights.sum()
    return str(rng.choice(np.array(EVENT_TYPES), p=weights))


def risk_level(score: float) -> str:
    if score < 25:
        return "low"
    if score < 50:
        return "moderate"
    if score < 75:
        return "high"
    return "critical"


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def generate_dataset(
    output: Path,
    locations_count: int,
    start_date: date,
    end_date: date,
    seed: int,
) -> None:
    rng = np.random.default_rng(seed)
    locations = make_locations(rng, locations_count)
    total_days = (end_date - start_date).days + 1
    roadwork = build_roadwork_matrix(rng, locations, total_days)

    header = [
        "timestamp",
        "date",
        "year",
        "month",
        "day",
        "day_of_week",
        "hour",
        "is_weekend",
        "is_rush_hour",
        "location_id",
        "location_name",
        "zone",
        "ward",
        "latitude",
        "longitude",
        "road_type",
        "intersection_type",
        "lanes",
        "speed_limit_kmph",
        "distance_to_police_station_km",
        "distance_to_hospital_km",
        "weather_condition",
        "temperature_c",
        "rainfall_mm",
        "visibility_km",
        "traffic_density_veh_per_hr",
        "avg_speed_kmph",
        "congestion_index",
        "accidents_count",
        "breakdowns_count",
        "incident_count",
        "violations_count",
        "road_obstruction_count",
        "roadwork_flag",
        "public_event_flag",
        "event_type",
        "police_required",
        "police_deployed",
        "police_coverage_pct",
        "police_gap",
        "risk_score",
        "risk_level",
    ]

    ensure_parent(output)
    with output.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(header)

        row_count = 0
        for day_idx in range(total_days):
            current_date = start_date + timedelta(days=day_idx)
            weekday = current_date.weekday()
            is_weekend = int(weekday in WEEKEND_DAYS)
            month = current_date.month
            weather, temp_c, rainfall_mm, visibility_km = seasonal_weather(month, rng)
            is_monsoon = month in (6, 7, 8, 9)
            is_festival_period = month in (8, 9, 10, 11)

            public_event_boost = 0.0
            if is_weekend:
                public_event_boost += 0.01
            if is_festival_period:
                public_event_boost += 0.015

            for hour in range(24):
                hour_factor = traffic_hour_factor(hour)
                rush_hour = int(hour in {7, 8, 9, 10, 17, 18, 19, 20})
                night = int(hour in {0, 1, 2, 3, 4, 5})
                clear_alert = int(10 <= hour <= 16)

                for loc_idx, loc in enumerate(locations):
                    roadwork_flag = int(roadwork[day_idx, loc_idx])
                    event_prob = event_probability(weekday, month, loc) + public_event_boost
                    if roadwork_flag:
                        event_prob += 0.008 * loc.roadwork_sensitivity
                    if loc.zone == "Central":
                        event_prob += 0.004
                    public_event_flag = int(rng.random() < min(event_prob, 0.18))
                    event_type = "none"
                    if public_event_flag:
                        event_type = choose_event_type(rng, month, bool(is_weekend))

                    hot_weather_penalty = 1.0 if weather == "hot" else 0.0
                    rain_penalty = 1.0 if weather in {"rain", "heavy_rain", "thunderstorm"} else 0.0
                    poor_visibility = 1.0 if visibility_km < 5.0 else 0.0

                    loc_density = (
                        loc.base_density
                        * hour_factor
                        * (0.88 if is_weekend else 1.0)
                        * (1.0 + 0.10 * rain_penalty + 0.05 * poor_visibility + 0.06 * hot_weather_penalty)
                        * (1.0 + 0.18 * roadwork_flag * loc.roadwork_sensitivity)
                        * (1.0 + 0.22 * public_event_flag * loc.event_sensitivity)
                    )
                    loc_density += rng.normal(0.0, 22.0)
                    if night:
                        loc_density *= 0.72
                    if clear_alert:
                        loc_density *= 0.96
                    traffic_density = int(np.clip(round(loc_density), 25, 1600))

                    capacity = max(120.0, loc.lanes * 165.0 * loc.capacity_factor)
                    congestion_index = float(np.clip(traffic_density / capacity, 0.02, 1.55))

                    weather_drag = weather_risk(weather)
                    speed_drop = (
                        0.56 * congestion_index * loc.speed_limit_kmph
                        + 1.8 * rain_penalty
                        + 2.1 * roadwork_flag
                        + 2.0 * public_event_flag
                        + 2.2 * night
                        + weather_drag * 0.85
                        + rng.normal(0.0, 2.5)
                    )
                    avg_speed = float(np.clip(loc.speed_limit_kmph - speed_drop, 5.0, loc.speed_limit_kmph + 5.0))

                    accident_lambda = 0.008 + 0.18 * congestion_index + 0.05 * rain_penalty + 0.04 * night + 0.03 * loc.base_risk / 20.0
                    breakdown_lambda = 0.015 + 0.08 * congestion_index + 0.03 * hot_weather_penalty + 0.03 * roadwork_flag
                    obstruction_lambda = 0.01 + 0.05 * roadwork_flag + 0.03 * public_event_flag + 0.04 * rain_penalty
                    violations_lambda = 0.08 + 0.20 * traffic_density / 100.0 + 0.10 * rush_hour + 0.18 * night + 0.10 * (1.0 - min(1.0, avg_speed / max(loc.speed_limit_kmph, 1)))

                    accidents_count = int(rng.poisson(accident_lambda))
                    breakdowns_count = int(rng.poisson(breakdown_lambda))
                    road_obstruction_count = int(rng.poisson(obstruction_lambda))
                    violations_count = int(np.clip(rng.poisson(violations_lambda), 0, 35))
                    incident_count = accidents_count + breakdowns_count + road_obstruction_count

                    police_required = int(
                        np.clip(
                            round(
                                1
                                + 0.012 * traffic_density
                                + 1.9 * incident_count
                                + 0.18 * violations_count
                                + 1.1 * roadwork_flag
                                + 1.0 * public_event_flag
                                + 0.7 * rush_hour
                            ),
                            0,
                            18,
                        )
                    )

                    redeployment_bonus = 0.0
                    if incident_count >= 1:
                        redeployment_bonus += 0.5 + 0.6 * incident_count
                    if incident_count >= 2:
                        redeployment_bonus += 0.8
                    if public_event_flag:
                        redeployment_bonus += 0.8
                    if roadwork_flag:
                        redeployment_bonus += 0.7
                    if is_weekend:
                        redeployment_bonus += 0.2
                    police_deployed = int(
                        np.clip(
                            round(
                                max(
                                    0.0,
                                    1.0
                                    + 0.009 * traffic_density
                                    + 0.6 * rush_hour
                                    + 0.5 * night
                                    + redeployment_bonus
                                    + rng.normal(0.0, 0.8),
                                )
                            ),
                            0,
                            20,
                        )
                    )
                    police_coverage_pct = float(
                        np.clip(
                            100.0 * police_deployed / max(police_required, 1),
                            0.0,
                            200.0,
                        )
                    )
                    police_gap = int(police_required - police_deployed)

                    risk = (
                        loc.base_risk
                        + 29.0 * congestion_index
                        + max(0.0, (loc.speed_limit_kmph - avg_speed) / max(loc.speed_limit_kmph, 1)) * 16.0
                        + 8.5 * accidents_count
                        + 4.8 * breakdowns_count
                        + 4.2 * road_obstruction_count
                        + 0.65 * violations_count
                        + 8.0 * roadwork_flag
                        + 6.5 * public_event_flag
                        + weather_drag
                        + (5.0 if rush_hour else 0.0)
                        + (2.5 if night else 0.0)
                        + (1.5 if is_weekend and rush_hour else 0.0)
                        + max(0.0, police_gap) * 1.6
                        - max(0.0, police_coverage_pct - 100.0) * 0.06
                        + rng.normal(0.0, 2.2)
                    )
                    risk_score = float(np.clip(risk, 0.0, 100.0))
                    level = risk_level(risk_score)

                    timestamp = datetime.combine(current_date, datetime.min.time()) + timedelta(hours=hour)
                    writer.writerow(
                        [
                            timestamp.isoformat(timespec="minutes"),
                            current_date.isoformat(),
                            current_date.year,
                            current_date.month,
                            current_date.day,
                            weekday,
                            hour,
                            is_weekend,
                            rush_hour,
                            loc.location_id,
                            loc.location_name,
                            loc.zone,
                            loc.ward,
                            round(loc.latitude, 6),
                            round(loc.longitude, 6),
                            loc.road_type,
                            loc.intersection_type,
                            loc.lanes,
                            loc.speed_limit_kmph,
                            round(loc.distance_to_police_station_km, 2),
                            round(loc.distance_to_hospital_km, 2),
                            weather,
                            round(temp_c, 1),
                            round(rainfall_mm, 1),
                            round(visibility_km, 1),
                            traffic_density,
                            round(avg_speed, 1),
                            round(congestion_index, 3),
                            accidents_count,
                            breakdowns_count,
                            incident_count,
                            violations_count,
                            road_obstruction_count,
                            roadwork_flag,
                            public_event_flag,
                            event_type,
                            police_required,
                            police_deployed,
                            round(police_coverage_pct, 1),
                            police_gap,
                            round(risk_score, 1),
                            level,
                        ]
                    )
                    row_count += 1

            if (day_idx + 1) % 30 == 0 or day_idx + 1 == total_days:
                print(f"Generated {day_idx + 1}/{total_days} days ({row_count:,} rows)")


def main() -> None:
    args = parse_args()
    if args.end_date < args.start_date:
        raise SystemExit("end-date must be on or after start-date")
    generate_dataset(args.output, args.locations, args.start_date, args.end_date, args.seed)
    print(f"Dataset written to: {args.output}")


if __name__ == "__main__":
    main()
