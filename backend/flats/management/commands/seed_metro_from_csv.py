#!/usr/bin/env python3
"""
Django management command to seed MetroStation model from stations.csv file.
This command reads the CSV file and creates metro stations with Uzbek and Russian names.
"""

import csv
import os
from django.core.management.base import BaseCommand
from django.db import transaction
from django.conf import settings
from django.contrib.gis.geos import Point
from flats.models import MetroStation, City


class Command(BaseCommand):
    help = 'Seed MetroStation model from stations.csv file'

    def add_arguments(self, parser):
        parser.add_argument(
            '--csv-file',
            type=str,
            default='stations.csv',
            help='Path to the CSV file (default: stations.csv)'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be created without saving to database'
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force recreation of existing metro stations'
        )

    def handle(self, *args, **options):
        csv_file = options['csv_file']
        dry_run = options['dry_run']
        force_recreate = options['force']

        # Determine the full path to the CSV file
        if not os.path.isabs(csv_file):
            # If relative path, look in project root
            project_root = settings.BASE_DIR.parent
            csv_path = os.path.join(project_root, csv_file)
        else:
            csv_path = csv_file

        if not os.path.exists(csv_path):
            self.stdout.write(
                self.style.ERROR(f'CSV file not found: {csv_path}')
            )
            return

        self.stdout.write(f"🚇 Reading metro stations from: {csv_path}")

        try:
            stations_data = self.read_csv_file(csv_path)
            self.stdout.write(f"📊 Found {len(stations_data)} metro stations")

            if dry_run:
                self.stdout.write("\n🔍 DRY RUN - Preview of stations to be created:")
                for i, station in enumerate(stations_data, 1):
                    self.stdout.write(f"  {i}. {station['uzbek']} / {station['russian']}")
                return

            created_count = self.seed_stations(stations_data, force_recreate)
            self.stdout.write(
                self.style.SUCCESS(f"\n✅ Successfully created {created_count} metro stations!")
            )

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"❌ Error processing CSV file: {e}")
            )

    def read_csv_file(self, csv_path):
        """Read and parse the CSV file"""
        stations = []
        
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            for row in reader:
                uzbek_name = row.get('uzbek', '').strip()
                russian_name = row.get('russian', '').strip()
                
                # Skip empty rows
                if not uzbek_name and not russian_name:
                    continue
                
                stations.append({
                    'uzbek': uzbek_name,
                    'russian': russian_name
                })
        
        return stations

    def seed_stations(self, stations_data, force_recreate=False):
        """Create metro stations in the database"""
        created_count = 0
        
        # Get or create Tashkent city
        city, city_created = City.objects.get_or_create(
            name_uz="Toshkent",
            defaults={'name_ru': 'Ташкент'}
        )
        
        if city_created:
            self.stdout.write(f"  🏙️  Created city: {city.get_name()}")
        
        with transaction.atomic():
            if force_recreate:
                self.stdout.write("🗑️  Removing existing metro stations...")
                MetroStation.objects.all().delete()
            
            for station_data in stations_data:
                uzbek_name = station_data['uzbek']
                russian_name = station_data['russian']
                
                # Use Uzbek name as the primary name
                name_uz = uzbek_name
                name_ru = russian_name if russian_name else uzbek_name
                
                # Check if station already exists
                existing_station = MetroStation.objects.filter(name_uz=name_uz).first()
                
                if existing_station:
                    if force_recreate:
                        existing_station.name_ru = name_ru
                        existing_station.save()
                        self.stdout.write(f"  🔄 Updated: {name_uz} / {name_ru}")
                    else:
                        self.stdout.write(f"  ⏭️  Skipped (exists): {name_uz}")
                        continue
                else:
                    # Create new station with default coordinates (Tashkent center)
                    # Default coordinates: Tashkent city center
                    default_location = Point(69.2406, 41.2995, srid=4326)  # Longitude, Latitude
                    
                    MetroStation.objects.create(
                        name_uz=name_uz,
                        name_ru=name_ru,
                        city=city,
                        location=default_location
                    )
                    self.stdout.write(f"  ➕ Created: {name_uz} / {name_ru}")
                    created_count += 1
        
        return created_count
