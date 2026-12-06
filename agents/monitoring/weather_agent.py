from concurrent.futures import ThreadPoolExecutor, as_completed

from agents.tools.weather import get_weather, summarize_weather

from agents.config.threshold import (
    HEAVY_RAINFALL,
    VERY_HEAVY_RAINFALL,
    EXTREMELY_HEAVY_RAINFALL,
)

from agents.config.regions import REGIONS
from agents.config.locations import LOCATIONS


def classify_rainfall(total_rainfall):
    """Classify forecast rainfall using IMD 24-hour thresholds."""

    if total_rainfall >= EXTREMELY_HEAVY_RAINFALL:
        return "EXTREMELY HEAVY"

    if total_rainfall >= VERY_HEAVY_RAINFALL:
        return "VERY HEAVY"

    if total_rainfall >= HEAVY_RAINFALL:
        return "HEAVY"

    return "BELOW HEAVY"


def check_rainfall_threshold(region):
    """Fetch weather and classify forecast rainfall for one location."""

    name = region["name"]
    latitude = region["latitude"]
    longitude = region["longitude"]

    weather = get_weather(latitude, longitude)
    summary = summarize_weather(weather)

    total_rainfall = summary["total_rainfall"]

    return {
        "region": name,
        "latitude": latitude,
        "longitude": longitude,
        "rainfall": total_rainfall,
        "average_temperature": summary["average_temperature"],
        "threshold": HEAVY_RAINFALL,
        "breached": total_rainfall >= HEAVY_RAINFALL,
        "rainfall_category": classify_rainfall(total_rainfall),
        "max_hourly_rainfall": summary["max_hourly_rainfall"],
        "max_rain_probability": summary["max_rain_probability"],
    }


def monitor_all_locations():
    """Monitor all enabled locations concurrently and group by district."""

    enabled_locations = [
        location for location in LOCATIONS
        if location.get("enabled", True)
    ]

    district_results = {}

    for location in enabled_locations:
        district = location["district"]

        if district not in district_results:
            district_results[district] = {
                "district": district,
                "locations": [],
                "successful_locations": 0,
                "failed_locations": 0
            }

    def monitor_one_location(location):
        district = location["district"]

        try:
            result = check_rainfall_threshold(location)

            return district, {
                **result,
                "district": district,
                "status": "available"
            }

        except Exception as e:
            return district, {
                "region": location["name"],
                "district": district,
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "status": "unavailable",
                "error": str(e)
            }

    # Limit concurrency to 8 simultaneous requests.
    with ThreadPoolExecutor(max_workers=8) as executor:

        futures = [
            executor.submit(monitor_one_location, location)
            for location in enabled_locations
        ]

        for future in as_completed(futures):
            district, location_result = future.result()

            district_results[district]["locations"].append(
                location_result
            )

            if location_result["status"] == "available":
                district_results[district]["successful_locations"] += 1
            else:
                district_results[district]["failed_locations"] += 1

    # Preserve the original location order within each district.
    location_order = {
        location["name"]: index
        for index, location in enumerate(enabled_locations)
    }

    for district in district_results.values():
        district["locations"].sort(
            key=lambda item: location_order[item["region"]]
        )

    districts = list(district_results.values())

    return {
        "total_locations": sum(
            len(district["locations"])
            for district in districts
        ),
        "total_districts": len(districts),
        "successful_locations": sum(
            district["successful_locations"]
            for district in districts
        ),
        "failed_locations": sum(
            district["failed_locations"]
            for district in districts
        ),
        "districts": districts
    }


if __name__ == "__main__":

    # Test existing single-location monitoring.
    region = next(
        region for region in REGIONS
        if region["name"] == "Dehradun"
    )

    result = check_rainfall_threshold(region)

    print("\n--- RESQOS WEATHER MONITOR ---\n")
    print("Region:", result["region"])
    print("Average temperature:", result["average_temperature"], "°C")
    print("Forecast rainfall:", result["rainfall"], "mm")
    print("Rainfall category:", result["rainfall_category"])
    print("Threshold:", result["threshold"], "mm")
    print("Threshold breached:", result["breached"])
    print("Maximum hourly rainfall:", result["max_hourly_rainfall"], "mm")
    print("Maximum rainfall probability:", result["max_rain_probability"], "%")

    # Test concurrent statewide monitoring.
    print("\n--- UTTARAKHAND STATEWIDE MONITOR ---\n")

    monitoring = monitor_all_locations()

    print("Total locations:", monitoring["total_locations"])
    print("Total districts:", monitoring["total_districts"])
    print("Successful locations:", monitoring["successful_locations"])
    print("Failed locations:", monitoring["failed_locations"])

    for district in monitoring["districts"]:
        print(
            district["district"],
            "| Successful:", district["successful_locations"],
            "| Failed:", district["failed_locations"]
        )
