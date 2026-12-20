import json
import sys


# ============================================================
# MARGRAKSHAK RISK RULE ENGINE
# ============================================================

WEIGHTS = {
    "congestion": 25,
    "accidents": 25,
    "incidents": 20,
    "violations": 10,
    "obstruction": 8,
    "weather": 5,
    "coverage_deficit": 3,
    "event_impact": 4,
}


def clamp(value, minimum=0, maximum=100):
    return max(minimum, min(maximum, value))


def normalize(value, minimum, maximum):
    if maximum == minimum:
        return 0

    return clamp(
        ((value - minimum) / (maximum - minimum)) * 100
    )


# ------------------------------------------------------------
# Individual risk rules
# ------------------------------------------------------------

def congestion_score(location):
    """
    Congestion index is normally around 0-1,
    but dataset contains values > 1 historically.
    """
    latest = location.get("latest_congestion_index", 0)
    average = location.get("avg_congestion_index", 0)
    maximum = location.get("max_congestion_index", 0)

    # Combine current + historical context
    current_score = normalize(latest, 0, 1)
    historical_score = normalize(average, 0, 1)
    peak_score = normalize(maximum, 0, 1.5)

    score = (
        current_score * 0.60 +
        historical_score * 0.25 +
        peak_score * 0.15
    )

    return clamp(score)


def accident_score(location):
    current = location.get("latest_accidents_count", 0)
    average = location.get("avg_accidents_count", 0)
    maximum = location.get("max_accidents_count", 0)

    current_score = normalize(current, 0, 3)
    average_score = normalize(average, 0, 0.5)
    max_score = normalize(maximum, 0, 5)

    score = (
        current_score * 0.50 +
        average_score * 0.30 +
        max_score * 0.20
    )

    return clamp(score)


def incident_score(location):
    incidents = location.get("latest_incident_count", 0)

    return clamp(
        normalize(incidents, 0, 5)
    )


def violation_score(location):
    violations = location.get("latest_violations_count", 0)

    return clamp(
        normalize(violations, 0, 10)
    )


def obstruction_score(location):
    obstruction = location.get(
        "latest_road_obstruction_count", 0
    )

    return clamp(
        normalize(obstruction, 0, 5)
    )


def weather_score(location):
    weather = str(
        location.get(
            "latest_weather_condition",
            ""
        )
    ).lower().strip()

    weather_rules = {
        "clear": 0,
        "normal": 0,
        "cloudy": 15,
        "overcast": 20,
        "fog": 60,
        "rain": 70,
        "light_rain": 50,
        "heavy_rain": 90,
        "storm": 100,
        "thunderstorm": 100,
        "waterlogging": 100,
    }

    return weather_rules.get(weather, 20)


def coverage_score(location):
    coverage = location.get(
        "latest_police_coverage_pct",
        100
    )

    # Coverage above 100% means no deficit.
    deficit = max(0, 100 - coverage)

    return clamp(deficit)


def event_score(location):
    """
    Event data isn't currently present in locations.json.
    Keep this at zero unless an event field is added later.
    """
    return 0


# ------------------------------------------------------------
# Main risk calculation
# ------------------------------------------------------------

def calculate_risk(location):

    factors = {
        "congestion": congestion_score(location),
        "accidents": accident_score(location),
        "incidents": incident_score(location),
        "violations": violation_score(location),
        "obstruction": obstruction_score(location),
        "weather": weather_score(location),
        "coverage_deficit": coverage_score(location),
        "event_impact": event_score(location),
    }

    contributions = {
        name: round(
            factors[name] * WEIGHTS[name] / 100,
            2
        )
        for name in factors
    }

    total_score = round(
        sum(contributions.values()),
        2
    )

    total_score = clamp(total_score)

    # --------------------------------------------------------
    # Risk level
    # --------------------------------------------------------

    if total_score >= 75:
        risk_level = "CRITICAL"

    elif total_score >= 50:
        risk_level = "HIGH"

    elif total_score >= 25:
        risk_level = "MODERATE"

    else:
        risk_level = "LOW"

    # --------------------------------------------------------
    # Explainability
    # --------------------------------------------------------

    sorted_factors = sorted(
        contributions.items(),
        key=lambda x: x[1],
        reverse=True
    )

    reasons = []

    for name, contribution in sorted_factors:

        if contribution <= 0:
            continue

        readable = {
            "congestion": "high congestion",
            "accidents": "accident history",
            "incidents": "incident activity",
            "violations": "traffic violations",
            "obstruction": "road obstruction",
            "weather": "adverse weather",
            "coverage_deficit": "police coverage deficit",
            "event_impact": "event impact",
        }

        reasons.append({
            "factor": readable[name],
            "score": contribution
        })

    # --------------------------------------------------------
    # Deployment recommendation
    # --------------------------------------------------------

    coverage = location.get(
        "latest_police_coverage_pct",
        100
    )

    if risk_level == "CRITICAL":
        if coverage < 100:
            recommendation = "IMMEDIATE DEPLOYMENT"
        else:
            recommendation = "HIGH PRIORITY MONITORING"

    elif risk_level == "HIGH":
        if coverage < 80:
            recommendation = "DEPLOY ADDITIONAL OFFICERS"
        else:
            recommendation = "INCREASE MONITORING"

    elif risk_level == "MODERATE":
        recommendation = "MONITOR"

    else:
        recommendation = "NORMAL MONITORING"

    return {
        "location_id": location["location_id"],
        "location_name": location["location_name"],
        "zone": location["zone"],
        "ward": location["ward"],

        "latitude": location["latitude"],
        "longitude": location["longitude"],

        "risk_score": total_score,
        "risk_level": risk_level,

        "risk_factors": factors,
        "risk_contributions": contributions,

        "top_risk_factors": reasons[:3],

        "police_coverage_pct": coverage,

        "recommendation": recommendation,

        "latest_timestamp": location.get(
            "latest_timestamp"
        ),
    }


# ============================================================
# Process locations.json
# ============================================================

def run_engine(input_file, output_file):

    print("Loading locations...")

    with open(
        input_file,
        "r",
        encoding="utf-8"
    ) as f:
        locations = json.load(f)

    print(
        f"Found {len(locations)} locations."
    )

    results = []

    for location in locations:
        result = calculate_risk(location)
        results.append(result)

    # Highest risk first
    results.sort(
        key=lambda x: x["risk_score"],
        reverse=True
    )

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            results,
            f,
            indent=2,
            ensure_ascii=False
        )

    print()
    print("===================================")
    print("RISK ENGINE COMPLETE")
    print("===================================")
    print(
        f"Processed: {len(results)} locations"
    )
    print(
        f"Output: {output_file}"
    )

    print()
    print("TOP 5 HIGH-RISK LOCATIONS")

    for location in results[:5]:

        print(
            f"{location['location_name']} | "
            f"{location['risk_score']}/100 | "
            f"{location['risk_level']}"
        )


# ============================================================
# CLI
# ============================================================

if __name__ == "__main__":

    if len(sys.argv) < 3:

        print(
            "Usage: python risk_engine.py "
            "locations.json risk_locations.json"
        )

        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    try:

        run_engine(
            input_file,
            output_file
        )

    except Exception as e:

        print(
            f"ERROR: {e}"
        )

        sys.exit(1)