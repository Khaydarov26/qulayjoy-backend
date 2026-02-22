import os
import requests
from typing import Optional, Tuple

ORS_API_KEY = os.getenv("ORS_API_KEY", "").strip()

def walking_distance_duration_ors(origin_lon: float, origin_lat: float,
                                  dest_lon: float, dest_lat: float,
                                  timeout: int = 8) -> Optional[Tuple[int, int]]:
    """
    Returns (distance_m, duration_s) using OpenRouteService foot-walking.
    If ORS_API_KEY is missing or request fails, returns None.
    """
    if not ORS_API_KEY:
        return None
    url = "https://api.openrouteservice.org/v2/directions/foot-walking"
    headers = {"Authorization": ORS_API_KEY, "Content-Type": "application/json"}
    body = {"coordinates": [[origin_lon, origin_lat], [dest_lon, dest_lat]]}
    try:
        r = requests.post(url, json=body, headers=headers, timeout=timeout)
        r.raise_for_status()
        data = r.json()
        summary = data["features"][0]["properties"]["summary"]
        dist_m = int(round(summary["distance"]))      # meters
        dur_s = int(round(summary["duration"]))       # seconds
        return dist_m, dur_s
    except Exception:
        return None
