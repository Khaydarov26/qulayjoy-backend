#!/usr/bin/env python3
"""
Seed amenities and attach Tabler Icons (SVG) to Amenity.icon.

Run inside the web container:
  docker compose exec web python /app/scripts/seed_amenities.py
"""
import os, sys
from pathlib import Path

# --- Django bootstrap ---
APP_DIR = Path(os.environ.get("APP_DIR", "/app"))
sys.path.insert(0, str(APP_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "renthub.settings")

import django
django.setup()

from django.core.files.base import ContentFile
from flats.models import Amenity

# Where to fetch icons from (Tabler outline set)
TABLER_BASE = os.environ.get(
    "TABLER_BASE",
    "https://cdn.jsdelivr.net/npm/@tabler/icons@latest/icons/outline"
)

# Amenity catalog: (slug, display_name, ["icon_name", "fallback_icon", ...])
AMENITIES = [
    ("wifi", "Wi-Fi", ["wifi"]),
    ("fridge", "Fridge", ["fridge"]),
    ("washing-machine", "Washing machine", ["wash-machine"]),  # fixed name
    ("air-conditioner", "Air conditioner", ["air-conditioning", "snowflake"]),
    ("parking", "Parking", ["parking", "car-garage"]),
    ("elevator", "Elevator", ["elevator"]),
    ("video-security", "Video security", ["device-cctv", "shield-lock"]),
    ("pool", "Pool", ["pool"]),
    ("gym", "Gym", ["barbell"]),  # fixed name
    ("mini-market", "Mini market", ["building-store"]),
    ("super-market", "Super market", ["shopping-cart"]),  # fixed name
    ("korzinka-nearby", "Korzinka nearby", ["shopping-bag"]),
    ("park", "Park", ["trees"]),
    ("cafe", "Cafe", ["coffee"]),
    ("cinema", "Cinema", ["movie"]),
    ("heater", "Heater", ["flame"]),
    ("gas", "Gas", ["gas-station"]),
    ("tv", "TV", ["device-tv"]),
    ("microwave", "Microwave", ["microwave"]),
    ("router", "Router", ["router"]),
    ("bed", "Bed", ["bed"]),
    ("sofa", "Sofa", ["armchair"]),
    ("bathroom", "Bathroom", ["bath"]),
    ("toilet", "Toilet", ["toilet-paper"]),
    ("desk", "Desk", ["desk"]),
    ("wardrobe", "Wardrobe", ["clothes-rack", "hanger"]),
    ("fan", "Fan", ["car-fan", "propeller", "car-fan-1", "car-fan-2", "car-fan-3"]),
    ("lamp", "Lamp", ["lamp", "lamp-2"]),
    ("smart-home", "Smart home", ["smart-home"]),
    ("pets-allowed", "Pets allowed", ["paw"]),
    ("no-smoking", "No smoking", ["smoking-no"]),
    ("security-door", "Security door", ["home-shield", "door", "shield-lock"]),
    ("temperature-control", "Temperature control", ["temperature", "thermometer"]),
    ("teapot", "Kettle/Teapot", ["teapot"]),
]

MEDIA_DIR = APP_DIR / "media" / "icons" / "amenities"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

# --- HTTP client (requests or urllib fallback) ---
try:
    import requests
    def http_get(url: str) -> bytes:
        r = requests.get(url, timeout=12)
        r.raise_for_status()
        return r.content
except Exception:  # fallback without installing requests
    from urllib.request import urlopen
    def http_get(url: str) -> bytes:
        with urlopen(url, timeout=12) as r:
            return r.read()

ok_created = 0
ok_updated = 0
icon_ok = 0
icon_miss = 0

def download_icon_to_bytes(icon_name: str) -> bytes | None:
    url = f"{TABLER_BASE}/{icon_name}.svg"
    try:
        return http_get(url)
    except Exception:
        return None

print("==> Seeding amenities...")
for slug, display, candidates in AMENITIES:
    obj, created = Amenity.objects.get_or_create(slug=slug, defaults={"name": display})
    if not created and obj.name != display:
        obj.name = display
        obj.save(update_fields=["name"])

    # try candidates until one works
    svg_bytes = None
    used = None
    for name in candidates:
        svg_bytes = download_icon_to_bytes(name)
        if svg_bytes:
            used = name
            break

    if svg_bytes:
        obj.icon.save(f"{slug}.svg", ContentFile(svg_bytes), save=True)
        icon_ok += 1
        print(f"  ✓ {slug:<18} <- {used}.svg")
    else:
        icon_miss += 1
        print(f"  ⚠  {slug:<18} icon not found (kept existing)")

    ok_created += 1 if created else 0
    ok_updated += 0 if created else 1

print("\nSeed complete.")
print(f"  Amenities created: {ok_created}")
print(f"  Amenities touched: {ok_updated}")
print(f"  Icons downloaded : {icon_ok}")
print(f"  Icons missing    : {icon_miss}")
