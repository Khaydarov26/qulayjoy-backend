#!/usr/bin/env python3
"""
Standalone script to demonstrate Amenity and ExtraFeature seeding.
This script shows what data would be created without requiring database connection.
"""

def display_amenities_data():
    """Display all amenities data that would be created"""
    
    amenities_data = [
        # Basic Amenities
        {
            'slug': 'wifi',
            'name_uz': 'Wi-Fi',
            'name_ru': 'Wi-Fi',
            'icon_class': 'ti ti-wifi'
        },
        {
            'slug': 'air_conditioning',
            'name_uz': 'Konditsioner',
            'name_ru': 'Кондиционер',
            'icon_class': 'ti ti-snowflake'
        },
        {
            'slug': 'heating',
            'name_uz': 'Isitish',
            'name_ru': 'Отопление',
            'icon_class': 'ti ti-flame'
        },
        {
            'slug': 'hot_water',
            'name_uz': 'Issiq suv',
            'name_ru': 'Горячая вода',
            'icon_class': 'ti ti-droplet'
        },
        {
            'slug': 'washing_machine',
            'name_uz': 'Kir yuvish mashinasi',
            'name_ru': 'Стиральная машина',
            'icon_class': 'ti ti-wash'
        },
        {
            'slug': 'refrigerator',
            'name_uz': 'Sovutgich',
            'name_ru': 'Холодильник',
            'icon_class': 'ti ti-fridge'
        },
        {
            'slug': 'microwave',
            'name_uz': 'Mikroto\'lqinli pech',
            'name_ru': 'Микроволновка',
            'icon_class': 'ti ti-device-mobile'
        },
        {
            'slug': 'dishwasher',
            'name_uz': 'Idish yuvish mashinasi',
            'name_ru': 'Посудомоечная машина',
            'icon_class': 'ti ti-wash'
        },
        {
            'slug': 'tv',
            'name_uz': 'Televizor',
            'name_ru': 'Телевизор',
            'icon_class': 'ti ti-tv'
        },
        {
            'slug': 'cable_tv',
            'name_uz': 'Kabel TV',
            'name_ru': 'Кабельное ТВ',
            'icon_class': 'ti ti-tv'
        },
        
        # Kitchen Amenities
        {
            'slug': 'gas_stove',
            'name_uz': 'Gaz plitasi',
            'name_ru': 'Газовая плита',
            'icon_class': 'ti ti-flame'
        },
        {
            'slug': 'electric_stove',
            'name_uz': 'Elektr plitasi',
            'name_ru': 'Электрическая плита',
            'icon_class': 'ti ti-bolt'
        },
        {
            'slug': 'oven',
            'name_uz': 'Pech',
            'name_ru': 'Духовка',
            'icon_class': 'ti ti-flame'
        },
        {
            'slug': 'coffee_maker',
            'name_uz': 'Kofe mashinasi',
            'name_ru': 'Кофемашина',
            'icon_class': 'ti ti-coffee'
        },
        {
            'slug': 'kettle',
            'name_uz': 'Choynak',
            'name_ru': 'Чайник',
            'icon_class': 'ti ti-droplet'
        },
        {
            'slug': 'toaster',
            'name_uz': 'Toster',
            'name_ru': 'Тостер',
            'icon_class': 'ti ti-bread'
        },
        {
            'slug': 'blender',
            'name_uz': 'Blender',
            'name_ru': 'Блендер',
            'icon_class': 'ti ti-device-mobile'
        },
        
        # Bathroom Amenities
        {
            'slug': 'bathtub',
            'name_uz': 'Vanna',
            'name_ru': 'Ванна',
            'icon_class': 'ti ti-bath'
        },
        {
            'slug': 'shower',
            'name_uz': 'Dush',
            'name_ru': 'Душ',
            'icon_class': 'ti ti-droplet'
        },
        {
            'slug': 'hair_dryer',
            'name_uz': 'Soch quritgich',
            'name_ru': 'Фен',
            'icon_class': 'ti ti-wind'
        },
        {
            'slug': 'washing_machine_bathroom',
            'name_uz': 'Hammomda kir yuvish mashinasi',
            'name_ru': 'Стиральная машина в ванной',
            'icon_class': 'ti ti-wash'
        },
        
        # Furniture
        {
            'slug': 'bed',
            'name_uz': 'Karavot',
            'name_ru': 'Кровать',
            'icon_class': 'ti ti-bed'
        },
        {
            'slug': 'wardrobe',
            'name_uz': 'Shkaf',
            'name_ru': 'Шкаф',
            'icon_class': 'ti ti-door'
        },
        {
            'slug': 'sofa',
            'name_uz': 'Divan',
            'name_ru': 'Диван',
            'icon_class': 'ti ti-sofa'
        },
        {
            'slug': 'table',
            'name_uz': 'Stol',
            'name_ru': 'Стол',
            'icon_class': 'ti ti-table'
        },
        {
            'slug': 'chairs',
            'name_uz': 'Stullar',
            'name_ru': 'Стулья',
            'icon_class': 'ti ti-chair'
        },
        {
            'slug': 'desk',
            'name_uz': 'Yozuv stoli',
            'name_ru': 'Письменный стол',
            'icon_class': 'ti ti-table'
        },
        {
            'slug': 'bookshelf',
            'name_uz': 'Kitob javoni',
            'name_ru': 'Книжная полка',
            'icon_class': 'ti ti-books'
        },
        
        # Security & Safety
        {
            'slug': 'security_system',
            'name_uz': 'Xavfsizlik tizimi',
            'name_ru': 'Система безопасности',
            'icon_class': 'ti ti-shield'
        },
        {
            'slug': 'intercom',
            'name_uz': 'Domofon',
            'name_ru': 'Домофон',
            'icon_class': 'ti ti-microphone'
        },
        {
            'slug': 'security_guard',
            'name_uz': 'Qo\'riqchi',
            'name_ru': 'Охранник',
            'icon_class': 'ti ti-shield'
        },
        {
            'slug': 'cctv',
            'name_uz': 'Kamera nazorati',
            'name_ru': 'Видеонаблюдение',
            'icon_class': 'ti ti-camera'
        },
        {
            'slug': 'fire_extinguisher',
            'name_uz': 'O\'t o\'chirgich',
            'name_ru': 'Огнетушитель',
            'icon_class': 'ti ti-flame'
        },
        {
            'slug': 'smoke_detector',
            'name_uz': 'Tutun detektori',
            'name_ru': 'Детектор дыма',
            'icon_class': 'ti ti-alert-triangle'
        },
        
        # Utilities
        {
            'slug': 'elevator',
            'name_uz': 'Lift',
            'name_ru': 'Лифт',
            'icon_class': 'ti ti-elevator'
        },
        {
            'slug': 'freight_elevator',
            'name_uz': 'Yuk lifti',
            'name_ru': 'Грузовой лифт',
            'icon_class': 'ti ti-elevator'
        },
        {
            'slug': 'balcony',
            'name_uz': 'Balkon',
            'name_ru': 'Балкон',
            'icon_class': 'ti ti-door'
        },
        {
            'slug': 'loggia',
            'name_uz': 'Loggiya',
            'name_ru': 'Лоджия',
            'icon_class': 'ti ti-door'
        },
        {
            'slug': 'terrace',
            'name_uz': 'Terrasa',
            'name_ru': 'Терраса',
            'icon_class': 'ti ti-door'
        },
        {
            'slug': 'parking',
            'name_uz': 'Avtoturargoh',
            'name_ru': 'Парковка',
            'icon_class': 'ti ti-car'
        },
        {
            'slug': 'garage',
            'name_uz': 'Garaj',
            'name_ru': 'Гараж',
            'icon_class': 'ti ti-car'
        },
        
        # Additional Amenities
        {
            'slug': 'gym',
            'name_uz': 'Fitnes zal',
            'name_ru': 'Фитнес зал',
            'icon_class': 'ti ti-dumbbell'
        },
        {
            'slug': 'pool',
            'name_uz': 'Basseyn',
            'name_ru': 'Бассейн',
            'icon_class': 'ti ti-swimming'
        },
        {
            'slug': 'sauna',
            'name_uz': 'Sauna',
            'name_ru': 'Сауна',
            'icon_class': 'ti ti-flame'
        },
        {
            'slug': 'playground',
            'name_uz': 'Bolalar maydonchasi',
            'name_ru': 'Детская площадка',
            'icon_class': 'ti ti-playground'
        },
        {
            'slug': 'garden',
            'name_uz': 'Bog\'',
            'name_ru': 'Сад',
            'icon_class': 'ti ti-trees'
        },
        {
            'slug': 'rooftop_access',
            'name_uz': 'Tomga chiqish',
            'name_ru': 'Выход на крышу',
            'icon_class': 'ti ti-roof'
        },
        {
            'slug': 'storage_room',
            'name_uz': 'Saqlash xonasi',
            'name_ru': 'Кладовка',
            'icon_class': 'ti ti-box'
        },
        {
            'slug': 'laundry_room',
            'name_uz': 'Kir yuvish xonasi',
            'name_ru': 'Прачечная',
            'icon_class': 'ti ti-wash'
        },
    ]

    print("🏠 AMENITIES DATA")
    print("="*80)
    print(f"{'Slug':<25} {'Name (UZ)':<30} {'Name (RU)':<30} {'Icon Class':<20}")
    print("-"*80)
    
    for amenity in amenities_data:
        print(f"{amenity['slug']:<25} {amenity['name_uz']:<30} {amenity['name_ru']:<30} {amenity['icon_class']:<20}")
    
    print("-"*80)
    print(f"Total amenities: {len(amenities_data)}")
    
    return amenities_data

def display_extra_features_data():
    """Display all extra features data that would be created"""
    
    features_data = [
        # Location Features
        {
            'slug': 'near_metro',
            'name_uz': 'Metro yaqinida',
            'name_ru': 'Рядом с метро',
            'icon_class': 'ti ti-subway'
        },
        {
            'slug': 'near_university',
            'name_uz': 'Universitet yaqinida',
            'name_ru': 'Рядом с университетом',
            'icon_class': 'ti ti-school'
        },
        {
            'slug': 'near_hospital',
            'name_uz': 'Kasallikxona yaqinida',
            'name_ru': 'Рядом с больницей',
            'icon_class': 'ti ti-medical-cross'
        },
        {
            'slug': 'near_market',
            'name_uz': 'Bozor yaqinida',
            'name_ru': 'Рядом с рынком',
            'icon_class': 'ti ti-shopping-cart'
        },
        {
            'slug': 'near_park',
            'name_uz': 'Park yaqinida',
            'name_ru': 'Рядом с парком',
            'icon_class': 'ti ti-trees'
        },
        {
            'slug': 'city_center',
            'name_uz': 'Shahar markazida',
            'name_ru': 'В центре города',
            'icon_class': 'ti ti-building-skyscraper'
        },
        {
            'slug': 'quiet_area',
            'name_uz': 'Tinch hudud',
            'name_ru': 'Тихий район',
            'icon_class': 'ti ti-volume-off'
        },
        
        # Building Features
        {
            'slug': 'new_building',
            'name_uz': 'Yangi bino',
            'name_ru': 'Новостройка',
            'icon_class': 'ti ti-building'
        },
        {
            'slug': 'renovated',
            'name_uz': 'Ta\'mirlangan',
            'name_ru': 'После ремонта',
            'icon_class': 'ti ti-hammer'
        },
        {
            'slug': 'high_floor',
            'name_uz': 'Yuqori qavat',
            'name_ru': 'Высокий этаж',
            'icon_class': 'ti ti-building-skyscraper'
        },
        {
            'slug': 'corner_apartment',
            'name_uz': 'Burchak kvartira',
            'name_ru': 'Угловая квартира',
            'icon_class': 'ti ti-corner-up-right'
        },
        {
            'slug': 'sunny_side',
            'name_uz': 'Quyoshli tomonga',
            'name_ru': 'Солнечная сторона',
            'icon_class': 'ti ti-sun'
        },
        {
            'slug': 'panoramic_view',
            'name_uz': 'Panoramali ko\'rinish',
            'name_ru': 'Панорамный вид',
            'icon_class': 'ti ti-eye'
        },
        
        # Special Features
        {
            'slug': 'studio_apartment',
            'name_uz': 'Studio kvartira',
            'name_ru': 'Студия',
            'icon_class': 'ti ti-home'
        },
        {
            'slug': 'penthouse',
            'name_uz': 'Penthouse',
            'name_ru': 'Пентхаус',
            'icon_class': 'ti ti-building-skyscraper'
        },
        {
            'slug': 'duplex',
            'name_uz': 'Duplex',
            'name_ru': 'Дуплекс',
            'icon_class': 'ti ti-stairs'
        },
        {
            'slug': 'loft',
            'name_uz': 'Loft',
            'name_ru': 'Лофт',
            'icon_class': 'ti ti-building-warehouse'
        },
        {
            'slug': 'attic',
            'name_uz': 'Chorixona',
            'name_ru': 'Мансарда',
            'icon_class': 'ti ti-roof'
        },
        
        # Convenience Features
        {
            'slug': 'furnished',
            'name_uz': 'Mebel bilan',
            'name_ru': 'Меблированная',
            'icon_class': 'ti ti-sofa'
        },
        {
            'slug': 'unfurnished',
            'name_uz': 'Mebelsiz',
            'name_ru': 'Без мебели',
            'icon_class': 'ti ti-home'
        },
        {
            'slug': 'partially_furnished',
            'name_uz': 'Qisman mebellangan',
            'name_ru': 'Частично меблированная',
            'icon_class': 'ti ti-sofa'
        },
        {
            'slug': 'utilities_included',
            'name_uz': 'Kommunal xizmatlar kiritilgan',
            'name_ru': 'Коммунальные услуги включены',
            'icon_class': 'ti ti-bolt'
        },
        {
            'slug': 'internet_included',
            'name_uz': 'Internet kiritilgan',
            'name_ru': 'Интернет включен',
            'icon_class': 'ti ti-wifi'
        },
        
        # Lifestyle Features
        {
            'slug': 'pet_friendly',
            'name_uz': 'Hayvonlar uchun',
            'name_ru': 'Для животных',
            'icon_class': 'ti ti-paw'
        },
        {
            'slug': 'smoking_allowed',
            'name_uz': 'Chekishga ruxsat',
            'name_ru': 'Курение разрешено',
            'icon_class': 'ti ti-smoking'
        },
        {
            'slug': 'non_smoking',
            'name_uz': 'Chekmaydigan',
            'name_ru': 'Не курящие',
            'icon_class': 'ti ti-smoking-no'
        },
        {
            'slug': 'students_only',
            'name_uz': 'Faqat talabalar',
            'name_ru': 'Только студенты',
            'icon_class': 'ti ti-school'
        },
        {
            'slug': 'working_professionals',
            'name_uz': 'Ishchi mutaxassislar',
            'name_ru': 'Работающие специалисты',
            'icon_class': 'ti ti-briefcase'
        },
        {
            'slug': 'family_friendly',
            'name_uz': 'Oilaviy',
            'name_ru': 'Семейная',
            'icon_class': 'ti ti-users'
        },
        
        # Special Amenities
        {
            'slug': 'air_purifier',
            'name_uz': 'Havo tozalagich',
            'name_ru': 'Очиститель воздуха',
            'icon_class': 'ti ti-wind'
        },
        {
            'slug': 'humidifier',
            'name_uz': 'Namlik beruvchi',
            'name_ru': 'Увлажнитель воздуха',
            'icon_class': 'ti ti-droplet'
        },
        {
            'slug': 'smart_home',
            'name_uz': 'Aqlli uy',
            'name_ru': 'Умный дом',
            'icon_class': 'ti ti-device-mobile'
        },
        {
            'slug': 'sound_system',
            'name_uz': 'Ovoz tizimi',
            'name_ru': 'Аудиосистема',
            'icon_class': 'ti ti-speaker'
        },
        {
            'slug': 'projector',
            'name_uz': 'Proektor',
            'name_ru': 'Проектор',
            'icon_class': 'ti ti-device-mobile'
        },
        {
            'slug': 'gaming_setup',
            'name_uz': 'O\'yin tizimi',
            'name_ru': 'Игровая система',
            'icon_class': 'ti ti-device-gamepad'
        },
        
        # Outdoor Features
        {
            'slug': 'bbq_area',
            'name_uz': 'BBQ maydoni',
            'name_ru': 'Зона барбекю',
            'icon_class': 'ti ti-flame'
        },
        {
            'slug': 'outdoor_seating',
            'name_uz': 'Ochiq havo o\'tirgichlari',
            'name_ru': 'Уличная мебель',
            'icon_class': 'ti ti-chair'
        },
        {
            'slug': 'garden_access',
            'name_uz': 'Bog\'ga kirish',
            'name_ru': 'Доступ к саду',
            'icon_class': 'ti ti-trees'
        },
        {
            'slug': 'bike_storage',
            'name_uz': 'Velosiped saqlash',
            'name_ru': 'Хранение велосипедов',
            'icon_class': 'ti ti-bike'
        },
        {
            'slug': 'rooftop_garden',
            'name_uz': 'Tom bog\'i',
            'name_ru': 'Крышный сад',
            'icon_class': 'ti ti-trees'
        },
    ]

    print("\n🎯 EXTRA FEATURES DATA")
    print("="*80)
    print(f"{'Slug':<25} {'Name (UZ)':<30} {'Name (RU)':<30} {'Icon Class':<20}")
    print("-"*80)
    
    for feature in features_data:
        print(f"{feature['slug']:<25} {feature['name_uz']:<30} {feature['name_ru']:<30} {feature['icon_class']:<20}")
    
    print("-"*80)
    print(f"Total extra features: {len(features_data)}")
    
    return features_data

def generate_django_code(amenities_data, features_data):
    """Generate Django code for inserting amenities and features"""
    
    code = """
from flats.models import Amenity, ExtraFeature

# Create Amenities
amenities_data = [
"""
    
    for amenity in amenities_data:
        code += f"""    {{
        'slug': "{amenity['slug']}",
        'name_uz': "{amenity['name_uz']}",
        'name_ru': "{amenity['name_ru']}",
        'icon_class': "{amenity['icon_class']}"
    }},
"""
    
    code += """
]

# Create Extra Features
features_data = [
"""
    
    for feature in features_data:
        code += f"""    {{
        'slug': "{feature['slug']}",
        'name_uz': "{feature['name_uz']}",
        'name_ru': "{feature['name_ru']}",
        'icon_class': "{feature['icon_class']}"
    }},
"""
    
    code += """
]

# Insert Amenities
for amenity_data in amenities_data:
    Amenity.objects.get_or_create(
        slug=amenity_data['slug'],
        defaults=amenity_data
    )

# Insert Extra Features
for feature_data in features_data:
    ExtraFeature.objects.get_or_create(
        slug=feature_data['slug'],
        defaults=feature_data
    )

print(f"Created {len(amenities_data)} amenities and {len(features_data)} extra features")
"""
    
    return code

def main():
    """Main function"""
    
    print("🏠 Amenities and Extra Features Seeding Demo")
    print("="*60)
    
    # Display amenities data
    amenities_data = display_amenities_data()
    
    # Display extra features data
    features_data = display_extra_features_data()
    
    # Generate Django code
    django_code = generate_django_code(amenities_data, features_data)
    
    print("\n" + "="*80)
    print("DJANGO CODE FOR DATABASE INSERTION")
    print("="*80)
    print(django_code)
    
    # Save to file
    with open('amenities_features_seeding.py', 'w', encoding='utf-8') as f:
        f.write(django_code)
    
    print("\n💾 Django code saved to 'amenities_features_seeding.py'")
    
    # Summary
    print(f"\n📊 Summary:")
    print(f"   Total amenities: {len(amenities_data)}")
    print(f"   Total extra features: {len(features_data)}")
    print(f"   Total items: {len(amenities_data) + len(features_data)}")

if __name__ == "__main__":
    main()


