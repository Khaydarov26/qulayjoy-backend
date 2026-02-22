#!/usr/bin/env python3
"""
Script to seed apartment categories table with predefined data.
Based on the housing categories shown in the UI screenshot.
"""

import os
import sys
import django

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'renthub.settings')
django.setup()

from flats.models import ApartmentCategory

# Apartment categories data based on the screenshot
categories_data = [
    {
        'slug': 'boys',
        'name_uz': 'Erkaklar uchun',
        'name_ru': 'Для парней',
        'icon_class': 'ti ti-user'
    },
    {
        'slug': 'girls',
        'name_uz': 'Qizlar uchun',
        'name_ru': 'Для девушек',
        'icon_class': 'ti ti-user'
    },
    {
        'slug': 'partnership',
        'name_uz': 'Hamkorlik',
        'name_ru': 'Партнерство',
        'icon_class': 'ti ti-users'
    },
    {
        'slug': 'family',
        'name_uz': 'Oila uchun',
        'name_ru': 'Для семьи',
        'icon_class': 'ti ti-heart'
    },
    {
        'slug': 'foreigners',
        'name_uz': 'Chet elliklar uchun',
        'name_ru': 'Для иностранцев',
        'icon_class': 'ti ti-world'
    }
]

def seed_apartment_categories():
    """Seed apartment categories with predefined data."""
    created_count = 0
    updated_count = 0
    
    for category_data in categories_data:
        category, created = ApartmentCategory.objects.get_or_create(
            slug=category_data['slug'],
            defaults=category_data
        )
        
        if created:
            created_count += 1
            print(f"✓ Created category: {category_data['name_ru']} ({category_data['slug']})")
        else:
            # Update existing category with new data
            for key, value in category_data.items():
                if key != 'slug':  # Don't update slug
                    setattr(category, key, value)
            category.save()
            updated_count += 1
            print(f"↻ Updated category: {category_data['name_ru']} ({category_data['slug']})")
    
    print(f"\n📊 Summary:")
    print(f"   Created: {created_count} categories")
    print(f"   Updated: {updated_count} categories")
    print(f"   Total processed: {len(categories_data)} categories")

if __name__ == '__main__':
    print("🏠 Seeding apartment categories...")
    seed_apartment_categories()
    print("✅ Apartment categories seeding completed!")
