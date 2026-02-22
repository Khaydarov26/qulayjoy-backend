import django_filters as df
from django.db.models import Q

from .models import (
    Apartment, Amenity, ExtraFeature,
    MetroStation, District
)

# --- Helpers (CSV / multi-select) --------------------------------------------

class CSVCharInFilter(df.BaseInFilter, df.CharFilter):
    """Parse comma-separated string into list of strings."""
    pass

class CSVNumberInFilter(df.BaseInFilter, df.NumberFilter):
    """Parse comma-separated string into list of integers."""
    pass


# --- Apartments ---------------------------------------------------------------

class ApartmentFilter(df.FilterSet):
    """
    Feature-rich filter for Apartments.
    Supports:
      - Exact: city, district, rooms, balcony, finishing, bathroom, parking, walls, elevators, gas, heating
      - CSV multi-select: categories (by slug), amenities (ids), extra_features (ids)
      - Ranges: price_min/max, area_min/max, floor_min/max, year_min/max
      - Windows view (array field): CSV with 'overlap' semantics
      - Metro proximity booleans/ids
    NOTE: We call distinct() to avoid duplicates with M2M filters.
    """

    # basic bounds
    price_min = df.NumberFilter(field_name="price", lookup_expr="gte")
    price_max = df.NumberFilter(field_name="price", lookup_expr="lte")
    area_min  = df.NumberFilter(field_name="area_m2", lookup_expr="gte")
    area_max  = df.NumberFilter(field_name="area_m2", lookup_expr="lte")
    floor_min = df.NumberFilter(field_name="floor", lookup_expr="gte")
    floor_max = df.NumberFilter(field_name="floor", lookup_expr="lte")
    year_min  = df.NumberFilter(field_name="building_year", lookup_expr="gte")
    year_max  = df.NumberFilter(field_name="building_year", lookup_expr="lte")

    # exact enums / fields
    rooms     = df.CharFilter(field_name="rooms", lookup_expr="exact")
    balcony   = df.CharFilter(field_name="balcony", lookup_expr="exact")
    finishing = df.CharFilter(field_name="finishing", lookup_expr="exact")
    bathroom  = df.CharFilter(field_name="bathroom", lookup_expr="exact")
    parking   = df.CharFilter(field_name="parking", lookup_expr="exact")
    walls     = df.CharFilter(field_name="walls", lookup_expr="exact")
    elevators = df.CharFilter(field_name="elevators", lookup_expr="exact")
    gas       = df.CharFilter(field_name="gas", lookup_expr="exact")
    heating   = df.CharFilter(field_name="heating", lookup_expr="exact")

    # boolean flags
    is_bargain           = df.BooleanFilter(field_name="is_bargain")
    within_15min_metro   = df.BooleanFilter(field_name="within_15min_metro")
    nearest_metro        = df.NumberFilter(field_name="nearest_metro__id", lookup_expr="exact")

    # location relations (exact foreign keys)
    city     = df.NumberFilter(field_name="city__id", lookup_expr="exact")
    district = df.NumberFilter(field_name="district__id", lookup_expr="exact")

    # many-to-many via CSV
    # categories by slug
    categories = CSVCharInFilter(field_name="categories__slug", lookup_expr="in",
                                 help_text="Comma-separated slugs (e.g. boys,girls)")
    # amenities/extra features by id
    amenities      = CSVNumberInFilter(field_name="amenities__id", lookup_expr="in",
                                       help_text="Comma-separated ids (e.g. 1,2,3)")
    extra_features = CSVNumberInFilter(field_name="extra_features__id", lookup_expr="in",
                                       help_text="Comma-separated ids (e.g. 4,7)")

    # windows view (array field) — overlap with any of provided values
    windows_view = CSVCharInFilter(method="filter_windows_view",
                                   help_text="Comma-separated: yard,street,park (matches ANY)")

    def filter_windows_view(self, qs, name, value_list):
        vals = [v for v in (value_list or []) if v]
        if not vals:
            return qs
        # Postgres ArrayField overlap
        return qs.filter(windows_view__overlap=vals)

    # ensure we don't get duplicates after M2M filtering
    def filter_queryset(self, queryset):
        return super().filter_queryset(queryset).distinct()

    class Meta:
        model = Apartment
        fields = [
            # FKs
            "city", "district",
            # enums/bools
            "rooms", "balcony", "finishing", "bathroom",
            "parking", "walls", "elevators", "gas", "heating",
            "is_bargain", "within_15min_metro", "nearest_metro",
            # M2M / arrays provided via CSV methods above
            "categories", "amenities", "extra_features", "windows_view",
            # numeric ranges handled by custom filters (not listed here)
        ]


# --- Metros (filter by city and name icontains) -------------------------------

class MetroFilter(df.FilterSet):
    city = df.NumberFilter(field_name="city__id", lookup_expr="exact")
    q    = df.CharFilter(method="filter_q", help_text="Search by name (icontains)")

    def filter_q(self, qs, name, value):
        if not value:
            return qs
        return qs.filter(Q(name__icontains=value))

    class Meta:
        model = MetroStation
        fields = ["city", "q"]


# --- Districts (filter by city and name icontains) ----------------------------

class DistrictFilter(df.FilterSet):
    city = df.NumberFilter(field_name="city__id", lookup_expr="exact")
    q    = df.CharFilter(method="filter_q", help_text="Search by name (icontains)")

    def filter_q(self, qs, name, value):
        if not value:
            return qs
        return qs.filter(Q(name__icontains=value))

    class Meta:
        model = District
        fields = ["city", "q"]
