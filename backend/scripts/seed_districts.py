#!/usr/bin/env python3
"""
Script to seed districts table with data from districts.csv.
This script seeds Tashkent districts with Uzbek and Russian names.
"""

import os
import sys
import django
import csv

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'renthub.settings')
django.setup()

from flats.models import City, District

def seed_districts():
    """Seed districts with data from districts.csv file."""
    
    # Get or create Tashkent city
    tashkent_city, created = City.objects.get_or_create(
        name_uz="Toshkent",
        defaults={
            'name_ru': "Ташкент"
        }
    )
    
    if created:
        print(f"✓ Created city: {tashkent_city.get_name()}")
    else:
        print(f"✓ Found existing city: {tashkent_city.get_name()}")
    
    # Path to districts.csv file
    csv_file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'districts.csv')
    
    if not os.path.exists(csv_file_path):
        print(f"❌ Error: districts.csv file not found at {csv_file_path}")
        return
    
    created_count = 0
    updated_count = 0
    
    try:
        with open(csv_file_path, 'r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)
            
            for row in csv_reader:
                uzbek_name = row['uzbek'].strip()
                russian_name = row['russian'].strip()
                
                if not uzbek_name or not russian_name:
                    print(f"⚠️  Skipping row with empty names: {row}")
                    continue
                
                # Create or update district
                district, created = District.objects.get_or_create(
                    city=tashkent_city,
                    name_uz=uzbek_name,
                    defaults={
                        'name_ru': russian_name
                    }
                )
                
                if created:
                    created_count += 1
                    print(f"✓ Created district: {uzbek_name} / {russian_name}")
                else:
                    # Update existing district with new Russian name
                    if district.name_ru != russian_name:
                        district.name_ru = russian_name
                        district.save()
                        updated_count += 1
                        print(f"↻ Updated district: {uzbek_name} / {russian_name}")
                    else:
                        print(f"✓ District already exists: {uzbek_name} / {russian_name}")
    
    except FileNotFoundError:
        print(f"❌ Error: Could not find districts.csv file at {csv_file_path}")
        return
    except Exception as e:
        print(f"❌ Error reading CSV file: {e}")
        return
    
    print(f"\n📊 Summary:")
    print(f"   City: {tashkent_city.get_name()}")
    print(f"   Created: {created_count} districts")
    print(f"   Updated: {updated_count} districts")
    print(f"   Total processed: {created_count + updated_count} districts")

if __name__ == '__main__':
    print("🏘️  Seeding districts...")
    seed_districts()
    print("✅ Districts seeding completed!")
