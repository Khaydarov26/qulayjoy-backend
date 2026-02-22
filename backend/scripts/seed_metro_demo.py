#!/usr/bin/env python3
"""
Demo script showing how to use the metro station seeding commands.
This script can be run inside the Docker container when the database is available.

Usage:
  # Inside Docker container:
  docker compose exec web python /app/scripts/seed_metro_demo.py
  
  # Or run the Django management commands directly:
  docker compose exec web python manage.py seed_metro_hardcoded
  docker compose exec web python manage.py seed_metro_hardcoded --dry-run
  docker compose exec web python manage.py seed_metro_stations --dry-run
  docker compose exec web python manage.py seed_metro_stations --force
"""

import os
import sys
from pathlib import Path

# Django bootstrap
APP_DIR = Path(os.environ.get("APP_DIR", "/app"))
sys.path.insert(0, str(APP_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "renthub.settings")

import django
django.setup()

from django.core.management import call_command
from django.core.management.base import CommandError

def run_command(command_name, *args, **kwargs):
    """Run a Django management command and handle errors gracefully"""
    try:
        print(f"\n🚀 Running: {command_name} {' '.join(args)}")
        call_command(command_name, *args, **kwargs)
        print(f"✅ Command {command_name} completed successfully!")
        return True
    except CommandError as e:
        print(f"❌ Command failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def main():
    print("=" * 60)
    print("🚇 TASHKENT METRO STATION SEEDING DEMO")
    print("=" * 60)
    
    print("\nThis demo shows how to seed Tashkent metro station data.")
    print("Two commands are available:")
    print("1. seed_metro_hardcoded - Uses offline, manually curated station data")
    print("2. seed_metro_stations - Fetches live data from OpenStreetMap")
    print()
    
    # Try the hardcoded command first (no external dependencies)
    print("📝 Testing hardcoded metro stations (no external API)...")
    success1 = run_command("seed_metro_hardcoded", "--dry-run")
    
    if success1:
        print("\n🎯 The hardcoded command worked! Now running for real...")
        success2 = run_command("seed_metro_hardcoded")
    
    # Optionally try the OSM command if requests library is available
    try:
        import requests
        print("\n🌐 Testing OSM metro stations fetch...")
        success3 = run_command("seed_metro_stations", "--dry-run")
        
        if success3:
            print("\nThis command would fetch live data from OpenStreetMap API.")
            print("To actually run it:")
            print("  docker compose exec web python manage.py seed_metro_stations")
    except ImportError:
        print("\n⚠️  Requests library not available - skipping OSM command test")
        print("Install with: pip install requests")
    
    print("\n" + "=" * 60)
    print("📋 SUMMARY")
    print("=" * 60)
    print("\nTo seed metro stations in your project:")
    print("\n1️⃣ For offline/hardcoded data:")
    print("   docker compose exec web python manage.py seed_metro_hardcoded")
    print("\n2️⃣ For live OSM data:")
    print("   docker compose exec web python manage.py seed_metro_stations")
    print("\n3️⃣ Options available for both commands:")
    print("   --dry-run     Show what would be done without saving")
    print("   --force       Force recreation of existing stations")
    print("   --city-name   Specify city name (default: Tashkent)")
    print()
    print("✅ Demo complete!")

if __name__ == "__main__":
    main()

