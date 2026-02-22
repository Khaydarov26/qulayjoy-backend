from django.contrib import admin
from django.core.exceptions import ValidationError
from django.utils.html import format_html
from leaflet.admin import LeafletGeoAdmin

from .models import (
    City, District, MetroStation, Amenity, ExtraFeature,
    Apartment, ApartmentImage, Favorite, ApartmentCategory
)


@admin.register(MetroStation)
class MetroStationAdmin(LeafletGeoAdmin):
    list_display = ("get_name", "city", "osm_type", "osm_id")
    search_fields = ("name_uz", "name_ru")
    list_filter = ("city",)
    
    def get_name(self, obj):
        return obj.get_name()
    get_name.short_description = "Name"


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ("get_name", "city")
    search_fields = ("name_uz", "name_ru")
    list_filter = ("city",)
    
    def get_name(self, obj):
        return obj.get_name()
    get_name.short_description = "Name"


@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    list_display = ("get_name", "slug", "icon_class", "icon_preview")
    search_fields = ("name_uz", "name_ru", "slug")
    readonly_fields = ("icon_preview",)
    
    def get_name(self, obj):
        return obj.get_name()
    get_name.short_description = "Name"

    def icon_preview(self, obj):
        return format_html('<img src="{}" style="height:40px;border-radius:6px" />', obj.icon.url) if obj.icon else "—"


@admin.register(ExtraFeature)
class ExtraFeatureAdmin(admin.ModelAdmin):
    list_display = ("get_name", "slug", "icon_class")
    search_fields = ("name_uz", "name_ru", "slug")
    
    def get_name(self, obj):
        return obj.get_name()
    get_name.short_description = "Name"


@admin.register(ApartmentCategory)
class ApartmentCategoryAdmin(admin.ModelAdmin):
    list_display = ("slug", "get_name", "icon_class", "icon_preview")
    search_fields = ("slug", "name_uz", "name_ru")
    readonly_fields = ("icon_preview",)
    
    def get_name(self, obj):
        return obj.get_name()
    get_name.short_description = "Name"

    def icon_preview(self, obj):
        return format_html('<img src="{}" style="height:28px;border-radius:6px" />', obj.icon.url) if obj.icon else "—"


class ApartmentImageInline(admin.TabularInline):
    model = ApartmentImage
    extra = 1


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("get_name",)
    search_fields = ("name_uz", "name_ru")
    
    def get_name(self, obj):
        return obj.get_name()
    get_name.short_description = "Name"


@admin.register(Apartment)
class ApartmentAdmin(LeafletGeoAdmin):
    inlines = [ApartmentImageInline]
    list_display = (
        "get_title", "city", "district", "price", "currency", "categories_list",
        "rooms", "floor", "floors_total",
        "is_active", "is_verified", "nearest_metro",
        "nearest_metro_distance_m", "nearest_metro_walking_min", "within_15min_metro"
    )
    list_filter = (
        "city", "district", "rooms", "balcony", "finishing", "bathroom",
        "building_type", "parking", "walls", "elevators", "has_freight_elevator",
        "gas", "heating", "within_15min_metro", "is_active", "is_verified", "categories"
    )
    search_fields = ("title_uz", "title_ru", "address_uz", "address_ru")
    autocomplete_fields = ("amenities", "extra_features", "landlord")
    filter_horizontal = ("categories", "amenities", "extra_features")
    readonly_fields = ("nearest_metro", "nearest_metro_distance_m",
                       "nearest_metro_walking_min", "within_15min_metro")
    
    def get_title(self, obj):
        return obj.get_title()
    get_title.short_description = "Title"

    def categories_list(self, obj):
        names = [cat.get_name() for cat in obj.categories.all()]
        return ", ".join(names) if names else "—"
    categories_list.short_description = "Categories"


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ("user", "get_apartment_title")
    search_fields = ("user__username", "apartment__title_uz", "apartment__title_ru")
    autocomplete_fields = ("user", "apartment")
    
    def get_apartment_title(self, obj):
        return obj.apartment.get_title()
    get_apartment_title.short_description = "Apartment"
