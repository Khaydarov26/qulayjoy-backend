from django.utils.translation import gettext as _
from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer
from typing import Optional
import re
from .models import (
    City, MetroStation, Amenity, ExtraFeature,
    Apartment, ApartmentImage, Favorite, ApartmentCategory, District
)


def mask_phone_number(phone: str) -> str:
    """
    Mask phone number for non-subscribed users.
    Example: +998901234567 -> +9989*******
    """
    if not phone:
        return phone
    
    # Remove all non-digit characters except +
    digits_only = re.sub(r'[^\d+]', '', phone)
    
    # If it starts with +998, mask the last 7 digits
    if digits_only.startswith('+998') and len(digits_only) >= 7:
        return digits_only[:4] + '*' * 7
    # If it starts with 998, mask the last 7 digits
    elif digits_only.startswith('998') and len(digits_only) >= 6:
        return digits_only[:3] + '*' * 7
    # For other formats, mask all but first 4 characters
    elif len(digits_only) >= 4:
        return digits_only[:4] + '*' * (len(digits_only) - 4)
    else:
        return '*' * len(digits_only)


def has_active_subscription(user) -> bool:
    """
    Check if user has active subscription.
    """
    if not user or not user.is_authenticated:
        return False
    
    # Check if user has profile with active subscription
    profile = getattr(user, 'profile', None)
    if profile:
        return getattr(profile, 'is_subscribed', False)
    
    # Check if user is staff or superuser (they can see all)
    return user.is_staff or user.is_superuser


class DistrictSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    
    class Meta:
        model = District
        fields = ("id", "name", "city")
    
    def get_name(self, obj) -> str:
        return obj.get_name()


class AmenitySerializer(serializers.ModelSerializer):
    icon = serializers.SerializerMethodField()
    icon_url = serializers.SerializerMethodField()
    name = serializers.SerializerMethodField()
    
    class Meta:
        model = Amenity
        fields = ("id","slug","name","icon", "icon_class","icon_url")
    
    def get_name(self, obj) -> str:
        return obj.get_name()
    
    def get_icon(self, obj) -> str:
        # Return icon_class for TablerIcon compatibility
        return obj.icon_class or 'ti ti-building'
    
    def get_icon_url(self, obj) -> Optional[str]:
        req = self.context.get("request")
        return req.build_absolute_uri(obj.icon.url) if (req and obj.icon) else (obj.icon.url if obj.icon else None)


class ExtraFeatureSerializer(serializers.ModelSerializer):
    icon = serializers.SerializerMethodField()
    icon_url = serializers.SerializerMethodField()
    name = serializers.SerializerMethodField()
    
    class Meta:
        model = ExtraFeature
        fields = ("id","slug","name","icon","icon_url","icon_class")
    
    def get_name(self, obj) -> str:
        return obj.get_name()
    
    def get_icon(self, obj) -> str:
        # Return icon_class for TablerIcon compatibility
        return obj.icon_class or 'ti ti-building'
    
    def get_icon_url(self, obj) -> Optional[str]:
        req = self.context.get("request")
        return req.build_absolute_uri(obj.icon.url) if (req and obj.icon) else (obj.icon.url if obj.icon else None)


class ApartmentCategorySerializer(serializers.ModelSerializer):
    icon = serializers.SerializerMethodField()
    icon_url = serializers.SerializerMethodField()
    name = serializers.SerializerMethodField()
    
    class Meta:
        model = ApartmentCategory
        fields = ("id","slug","name","icon","icon_url","icon_class")
    
    def get_name(self, obj) -> str:
        return obj.get_name()
    
    def get_icon(self, obj) -> str:
        # Return icon_class for TablerIcon compatibility
        return obj.icon_class or 'ti ti-building'
    
    def get_icon_url(self, obj) -> Optional[str]:
        req = self.context.get("request")
        return req.build_absolute_uri(obj.icon.url) if (req and obj.icon) else (obj.icon.url if obj.icon else None)


class MetroSerializer(GeoFeatureModelSerializer):
    name = serializers.SerializerMethodField()
    
    class Meta:
        model = MetroStation
        geo_field = "location"
        fields = ("id","name","city")
    
    def get_name(self, obj) -> str:
        return obj.get_name()


class ApartmentImageSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    
    class Meta:
        model = ApartmentImage
        fields = ("id","image","is_cover")
    
    def get_image(self, obj):
        if obj.image:
            # Ensure image URL uses the correct base URL
            image_url = obj.image.url if hasattr(obj.image, 'url') else str(obj.image)
            if image_url.startswith('http'):
                return image_url
            else:
                return f"https://api.qulayjoy.uz{image_url}"
        return None


class ApartmentListSerializer(serializers.ModelSerializer):
    images = ApartmentImageSerializer(many=True, read_only=True)
    amenities = AmenitySerializer(many=True, read_only=True)
    extra_features = ExtraFeatureSerializer(many=True, read_only=True)
    categories = ApartmentCategorySerializer(many=True, read_only=True)
    category_slugs = serializers.SlugRelatedField(
        source="categories",
        slug_field="slug",
        many=True,
        queryset=ApartmentCategory.objects.all(),
        write_only=True,
        required=False,
        help_text=_("Send list of category slugs to set categories"),
    )
    total_area_m2 = serializers.IntegerField(source="area_m2", read_only=True)
    nearest_metro_info = serializers.SerializerMethodField()
    title = serializers.SerializerMethodField()
    address = serializers.SerializerMethodField()
    
    # Display fields for choice fields
    rooms_display = serializers.SerializerMethodField()
    balcony_display = serializers.SerializerMethodField()
    finishing_display = serializers.SerializerMethodField()
    bathroom_display = serializers.SerializerMethodField()
    building_type_display = serializers.SerializerMethodField()
    parking_display = serializers.SerializerMethodField()
    walls_display = serializers.SerializerMethodField()
    gas_display = serializers.SerializerMethodField()
    heating_display = serializers.SerializerMethodField()
    windows_view_display = serializers.SerializerMethodField()
    contact_phone = serializers.SerializerMethodField()

    class Meta:
        model = Apartment
        fields = (
            "id","title","price","currency","city","district","address",
            "categories","category_slugs",
            "rooms","rooms_display","balcony","balcony_display","floor","floors_total",
            "finishing","finishing_display","windows_view","windows_view_display",
            "bathroom","bathroom_display",
            "building_year","building_type","building_type_display","ceiling_height_m",
            "parking","parking_display","walls","walls_display","elevators",
            "has_freight_elevator","gas","gas_display","heating","heating_display",
            "is_bargain","contact_phone",
            "total_area_m2","amenities","extra_features","images",
            "nearest_metro","nearest_metro_distance_m","nearest_metro_walking_min","within_15min_metro",
            "nearest_metro_info",
        )

    def get_title(self, obj) -> str:
        return obj.get_title()
    
    def get_address(self, obj) -> str:
        return obj.get_address()
    
    def get_rooms_display(self, obj) -> str:
        return obj.get_rooms_display()
    
    def get_balcony_display(self, obj) -> str:
        return obj.get_balcony_display()
    
    def get_finishing_display(self, obj) -> str:
        return obj.get_finishing_display()
    
    def get_bathroom_display(self, obj) -> str:
        return obj.get_bathroom_display()
    
    def get_building_type_display(self, obj) -> str:
        return obj.get_building_type_display()
    
    def get_parking_display(self, obj) -> str:
        return obj.get_parking_display()
    
    def get_walls_display(self, obj) -> str:
        return obj.get_walls_display()
    
    def get_gas_display(self, obj) -> str:
        return obj.get_gas_display()
    
    def get_heating_display(self, obj) -> str:
        return obj.get_heating_display()
    
    def get_windows_view_display(self, obj) -> str:
        return obj.get_windows_view_display()
    
    def get_contact_phone(self, obj) -> str:
        """
        Return masked phone number for non-subscribed users.
        """
        user = self.context.get('request').user if self.context.get('request') else None
        
        if has_active_subscription(user):
            return obj.contact_phone
        else:
            return mask_phone_number(obj.contact_phone)
    
    def get_nearest_metro_info(self, obj):
        if obj.nearest_metro and obj.nearest_metro_distance_m and obj.nearest_metro_walking_min:
            return _("%(name)s - %(distance)s m - %(minutes)s minutes") % {
                "name": obj.nearest_metro.get_name(),
                "distance": obj.nearest_metro_distance_m,
                "minutes": obj.nearest_metro_walking_min,
            }
        return None

    def create(self, validated_data):
        cats = validated_data.pop("categories", [])
        apt = super().create(validated_data)
        if cats:
            apt.categories.set(cats)
        return apt

    def update(self, instance, validated_data):
        cats = validated_data.pop("categories", None)
        apt = super().update(instance, validated_data)
        if cats is not None:
            apt.categories.set(cats)
        return apt


class ApartmentDetailSerializer(ApartmentListSerializer):
    description = serializers.SerializerMethodField()
    
    class Meta(ApartmentListSerializer.Meta):
        fields = ApartmentListSerializer.Meta.fields + ("description","location",)
    
    def get_description(self, obj) -> str:
        return obj.get_description()


class ApartmentAISearchSerializer(ApartmentListSerializer):
    """
    Serializer for AI search results - excludes contact_phone for non-subscribed users
    but includes location for map functionality and transforms data to match frontend expectations
    """
    # Transform display fields to match frontend structure
    balcony = serializers.SerializerMethodField()
    bathroom = serializers.SerializerMethodField()
    finishing = serializers.SerializerMethodField()
    building_type = serializers.SerializerMethodField()
    parking = serializers.SerializerMethodField()
    walls = serializers.SerializerMethodField()
    gas = serializers.SerializerMethodField()
    heating = serializers.SerializerMethodField()
    area_m2 = serializers.IntegerField(read_only=True)
    
    class Meta(ApartmentListSerializer.Meta):
        fields = tuple(field for field in ApartmentListSerializer.Meta.fields) + ("location", "area_m2")
    
    def get_balcony(self, obj):
        return {
            "display": obj.get_balcony_display(),
            "value": obj.balcony
        }
    
    def get_bathroom(self, obj):
        return {
            "display": obj.get_bathroom_display(),
            "value": obj.bathroom
        }
    
    def get_finishing(self, obj):
        return {
            "display": obj.get_finishing_display(),
            "value": obj.finishing
        }
    
    def get_building_type(self, obj):
        return {
            "display": obj.get_building_type_display(),
            "value": obj.building_type
        }
    
    def get_parking(self, obj):
        return {
            "display": obj.get_parking_display(),
            "value": obj.parking
        }
    
    def get_walls(self, obj):
        return {
            "display": obj.get_walls_display(),
            "value": obj.walls
        }
    
    def get_gas(self, obj):
        return {
            "display": obj.get_gas_display(),
            "value": obj.gas
        }
    
    def get_heating(self, obj):
        return {
            "display": obj.get_heating_display(),
            "value": obj.heating
        }


class ApartmentGeoSerializer(GeoFeatureModelSerializer):
    category_slugs = serializers.SerializerMethodField()
    title = serializers.SerializerMethodField()

    class Meta:
        model = Apartment
        geo_field = "location"
        fields = ("id","title","price","currency","category_slugs","nearest_metro","within_15min_metro")

    def get_title(self, obj) -> str:
        return obj.get_title()
    
    def get_category_slugs(self, obj):
        return list(obj.categories.values_list("slug", flat=True))
