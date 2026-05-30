"""
Mock Weather API — Simulated weather conditions at incident time/location.
Returns condition, temperature, visibility, road surface, and contributing factors.
"""


def get_weather_conditions(location: str, datetime_str: str) -> dict:
    """Simulated weather API. Returns conditions at incident time/location.

    Args:
        location: Location description (address, intersection, highway marker).
        datetime_str: ISO datetime string of the incident.

    Returns:
        Dict with weather conditions including contributing_factor flag.
    """
    # Return weather based on location keywords for demo variety
    location_lower = location.lower()

    if "i-94" in location_lower or "highway" in location_lower or "interstate" in location_lower:
        return {
            "condition": "rain", "temperature_f": 52,
            "visibility": "reduced", "road_surface": "wet",
            "wind_speed_mph": 18, "contributing_factor": True
        }
    elif "ice" in location_lower or "winter" in location_lower or "snow" in location_lower:
        return {
            "condition": "snow", "temperature_f": 28,
            "visibility": "poor", "road_surface": "icy",
            "wind_speed_mph": 22, "contributing_factor": True
        }
    elif "fog" in location_lower:
        return {
            "condition": "fog", "temperature_f": 58,
            "visibility": "very poor", "road_surface": "damp",
            "wind_speed_mph": 3, "contributing_factor": True
        }
    else:
        return {
            "condition": "clear", "temperature_f": 72,
            "visibility": "good", "road_surface": "dry",
            "wind_speed_mph": 5, "contributing_factor": False
        }
