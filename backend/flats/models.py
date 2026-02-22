from django.conf import settings
from django.contrib.gis.db import models
from django.contrib.postgres.fields import ArrayField
from django.contrib.gis.db.models.functions import Distance
from django.utils.translation import gettext_lazy as _
from .services.routing import walking_distance_duration_ors
from .multilingual import (
    MultilingualNameMixin, MultilingualDescriptionMixin, 
    MultilingualTitleMixin, MultilingualAddressMixin, MultilingualChoiceMixin
)


class City(MultilingualNameMixin):
    """City model with multilingual name support"""
    class Meta:
        verbose_name = _("City")
        verbose_name_plural = _("Cities")
    
    def __str__(self): 
        return self.get_name()


# NEW: Districts
class District(MultilingualNameMixin):
    """District model with multilingual name support"""
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="districts")

    class Meta:
        unique_together = (("city", "name_uz"), ("city", "name_ru"))
        verbose_name = _("District")
        verbose_name_plural = _("Districts")

    def __str__(self):
        return f"{self.get_name()} — {self.city.get_name()}"


class MetroStation(MultilingualNameMixin):
    """Metro station model with multilingual name support"""
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="metros")
    osm_type = models.CharField(max_length=1, blank=True, choices=(("n","node"),("w","way"),("r","relation")))
    osm_id   = models.BigIntegerField(blank=True, null=True)
    location = models.PointField(geography=True)  # WGS84
    
    class Meta:
        unique_together = (("osm_type","osm_id"),)
        verbose_name = _("Metro Station")
        verbose_name_plural = _("Metro Stations")
    
    def __str__(self): 
        return f"{self.get_name()} ({self.city.get_name()})"


class Amenity(MultilingualNameMixin):
    """Amenity model with multilingual name support"""
    slug = models.SlugField(unique=True)
    icon_class = models.CharField(max_length=120, blank=True, help_text=_("CSS class for icon, e.g. from Tabler"))
    icon = models.ImageField(upload_to="icons/amenities/", blank=True, null=True)
    
    class Meta:
        verbose_name = _("Amenity")
        verbose_name_plural = _("Amenities")
    
    def __str__(self): 
        return self.get_name()


class ExtraFeature(MultilingualNameMixin):
    """Extra feature model with multilingual name support"""
    slug = models.SlugField(unique=True)
    icon = models.ImageField(upload_to="icons/extra_features/", blank=True, null=True)
    icon_class = models.CharField(
        max_length=64, blank=True,
        help_text=_("Tabler icon CSS class, e.g. 'ti ti-dumbbell'")
    )
    
    class Meta:
        verbose_name = _("Extra Feature")
        verbose_name_plural = _("Extra Features")
    
    def __str__(self): 
        return self.get_name()


class ApartmentCategory(MultilingualNameMixin):
    """
    Multi-select audience categories with multilingual support.
    Use slugs like: boys, girls, partnership, family, foreigners.
    """
    slug = models.SlugField(unique=True, max_length=32)
    icon = models.ImageField(upload_to="icons/categories/", null=True, blank=True)
    icon_class = models.CharField(
        max_length=64, blank=True,
        help_text=_("Tabler icon CSS class, e.g. 'ti ti-users'")
    )

    class Meta:
        verbose_name = _("Apartment category")
        verbose_name_plural = _("Apartment categories")

    def __str__(self):
        return self.get_name() or self.slug


class Apartment(MultilingualTitleMixin, MultilingualDescriptionMixin, MultilingualAddressMixin):
    """Apartment model with comprehensive multilingual support"""
    
    # Multilingual choice definitions
    CURRENCY = (("UZS","UZS"),("USD","USD"))
    
    ROOMS_CHOICES_DICT = {
        "studio": {"uz": "Studio", "ru": "Студия"},
        "1": {"uz": "1 xona", "ru": "1 комната"},
        "2": {"uz": "2 xona", "ru": "2 комнаты"},
        "3": {"uz": "3 xona", "ru": "3 комнаты"},
        "4": {"uz": "4 xona", "ru": "4 комнаты"},
        "5": {"uz": "5 xona", "ru": "5 комнат"},
        "6": {"uz": "6 xona", "ru": "6 комнат"},
        "7": {"uz": "7+ xona", "ru": "7+ комнат"},
    }
    ROOMS = MultilingualChoiceMixin.create_multilingual_choices(ROOMS_CHOICES_DICT)
    
    BALCONY_CHOICES_DICT = {
        "none": {"uz": "Yo'q", "ru": "Нет"},
        "balcony": {"uz": "Balkon", "ru": "Балкон"},
        "loggia": {"uz": "Loggiya", "ru": "Лоджия"},
        "terrace": {"uz": "Terrasa", "ru": "Терраса"},
    }
    BALCONY = MultilingualChoiceMixin.create_multilingual_choices(BALCONY_CHOICES_DICT)
    
    FINISHING_CHOICES_DICT = {
        "none": {"uz": "Yo'q", "ru": "Нет"},
        "cosmetic": {"uz": "Kosmetik", "ru": "Косметический"},
        "required": {"uz": "Kerak", "ru": "Требуется"},
        "designer": {"uz": "Dizayner", "ru": "Дизайнерский"},
        "euro": {"uz": "Evro", "ru": "Евро"},
    }
    FINISHING = MultilingualChoiceMixin.create_multilingual_choices(FINISHING_CHOICES_DICT)
    
    WINDOW_VIEW_CHOICES_DICT = {
        "yard": {"uz": "Hovliga", "ru": "Во двор"},
        "street": {"uz": "Ko'chaga", "ru": "На улицу"},
        "park": {"uz": "Parkga", "ru": "Парк"},
    }
    WINDOW_VIEW_CHOICES = MultilingualChoiceMixin.create_multilingual_choices(WINDOW_VIEW_CHOICES_DICT)
    
    BATHROOM_CHOICES_DICT = {
        "combined": {"uz": "Umumiy", "ru": "Совместный"},
        "separate": {"uz": "Alohida", "ru": "Раздельный"},
        "multi": {"uz": "Bir nechta", "ru": "Более одного"},
    }
    BATHROOM = MultilingualChoiceMixin.create_multilingual_choices(BATHROOM_CHOICES_DICT)
    
    BUILDING_TYPE_CHOICES_DICT = {
        "brick": {"uz": "G'isht", "ru": "Кирпич"},
        "monolith": {"uz": "Monolit", "ru": "Монолит"},
        "panel": {"uz": "Panel", "ru": "Панель"},
        "block": {"uz": "Blok", "ru": "Блок"},
        "mixed": {"uz": "Aralash", "ru": "Сборно-монолитный"},
    }
    BUILDING_TYPE = MultilingualChoiceMixin.create_multilingual_choices(BUILDING_TYPE_CHOICES_DICT)
    
    PARKING_CHOICES_DICT = {
        "none": {"uz": "Yo'q", "ru": "Нет"},
        "closed": {"uz": "Yopiq", "ru": "Закрытая"},
        "garage": {"uz": "Garaj", "ru": "Гараж"},
        "underground": {"uz": "Yer ostida", "ru": "Подземная"},
        "open": {"uz": "Ochiq", "ru": "Открытая"},
    }
    PARKING = MultilingualChoiceMixin.create_multilingual_choices(PARKING_CHOICES_DICT)
    
    WALLS_CHOICES_DICT = {
        "brick": {"uz": "G'isht", "ru": "Кирпич"},
        "gazoblock": {"uz": "Gazoblock", "ru": "Газоблок"},
        "penoblock": {"uz": "Penoblock", "ru": "Пеноблок"},
        "keramoblock": {"uz": "Keramoblock", "ru": "Керамоблок"},
        "slagblock": {"uz": "Shlakblock", "ru": "Шлакоблок"},
        "concrete": {"uz": "Beton", "ru": "Бетон"},
    }
    WALLS = MultilingualChoiceMixin.create_multilingual_choices(WALLS_CHOICES_DICT)
    
    ELEVATORS = (("1","1"),("2","2"),("3plus","3+"))
    
    GAS_CHOICES_DICT = {
        "none": {"uz": "Yo'q", "ru": "Нет"},
        "main": {"uz": "Asosiy", "ru": "Магистральный"},
        "reservoir": {"uz": "Rezervuar", "ru": "Резервуар"},
    }
    GAS = MultilingualChoiceMixin.create_multilingual_choices(GAS_CHOICES_DICT)
    
    HEATING_CHOICES_DICT = {
        "none": {"uz": "Yo'q", "ru": "Нет"},
        "central": {"uz": "Markaziy", "ru": "Центральная (котельная)"},
        "autonomous": {"uz": "Mustaqil", "ru": "Автономный (в доме)"},
    }
    HEATING = MultilingualChoiceMixin.create_multilingual_choices(HEATING_CHOICES_DICT)

    city = models.ForeignKey(City, on_delete=models.PROTECT, related_name="apartments")
    # NEW: optional district inside city
    district = models.ForeignKey("District", on_delete=models.PROTECT, null=True, blank=True, related_name="apartments")

    location = models.PointField(geography=True)

    area_m2 = models.PositiveIntegerField(help_text=_("Total area, m²"))
    price = models.PositiveIntegerField()
    currency = models.CharField(max_length=3, choices=CURRENCY, default="UZS")

    # multi-select categories
    categories = models.ManyToManyField("ApartmentCategory", blank=True, related_name="apartments")

    amenities = models.ManyToManyField(Amenity, blank=True)
    extra_features = models.ManyToManyField(ExtraFeature, blank=True)

    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    landlord = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="listings")
    created_at = models.DateTimeField(auto_now_add=True)

    rooms = models.CharField(max_length=8, choices=ROOMS, default="studio")
    balcony = models.CharField(max_length=10, choices=BALCONY, default="none")
    floor = models.PositiveSmallIntegerField(null=True, blank=True)
    floors_total = models.PositiveSmallIntegerField(null=True, blank=True, help_text=_("Этаж из скольких"))
    finishing = models.CharField(max_length=12, choices=FINISHING, default="none")
    windows_view = ArrayField(
        base_field=models.CharField(max_length=10, choices=WINDOW_VIEW_CHOICES),
        default=list, blank=True, help_text=_("One or more views")
    )
    bathroom = models.CharField(max_length=10, choices=BATHROOM, default="combined")

    building_year = models.PositiveSmallIntegerField(null=True, blank=True, help_text=_("Год сдачи дома"))
    building_type = models.CharField(max_length=12, choices=BUILDING_TYPE, blank=True)
    ceiling_height_m = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    parking = models.CharField(max_length=12, choices=PARKING, default="none")
    walls = models.CharField(max_length=12, choices=WALLS, blank=True)
    elevators = models.CharField(max_length=6, choices=ELEVATORS, blank=True)
    has_freight_elevator = models.BooleanField(default=False)
    gas = models.CharField(max_length=12, choices=GAS, default="none")
    heating = models.CharField(max_length=12, choices=HEATING, default="none")

    is_bargain = models.BooleanField(default=False)
    contact_phone = models.CharField(max_length=32, blank=True)

    nearest_metro = models.ForeignKey("MetroStation", null=True, blank=True, on_delete=models.SET_NULL, related_name="near_apartments")
    nearest_metro_distance_m = models.PositiveIntegerField(null=True, blank=True)
    nearest_metro_walking_min = models.PositiveIntegerField(null=True, blank=True)
    within_15min_metro = models.BooleanField(default=False)

    class Meta:
        verbose_name = _("Apartment")
        verbose_name_plural = _("Apartments")

    def __str__(self): 
        return self.get_title()

    def get_rooms_display(self, language_code=None):
        """Get rooms display text in specified language"""
        return MultilingualChoiceMixin.get_choice_display(self.ROOMS_CHOICES_DICT, self.rooms, language_code)

    def get_balcony_display(self, language_code=None):
        """Get balcony display text in specified language"""
        return MultilingualChoiceMixin.get_choice_display(self.BALCONY_CHOICES_DICT, self.balcony, language_code)

    def get_finishing_display(self, language_code=None):
        """Get finishing display text in specified language"""
        return MultilingualChoiceMixin.get_choice_display(self.FINISHING_CHOICES_DICT, self.finishing, language_code)

    def get_bathroom_display(self, language_code=None):
        """Get bathroom display text in specified language"""
        return MultilingualChoiceMixin.get_choice_display(self.BATHROOM_CHOICES_DICT, self.bathroom, language_code)

    def get_building_type_display(self, language_code=None):
        """Get building type display text in specified language"""
        return MultilingualChoiceMixin.get_choice_display(self.BUILDING_TYPE_CHOICES_DICT, self.building_type, language_code)

    def get_parking_display(self, language_code=None):
        """Get parking display text in specified language"""
        return MultilingualChoiceMixin.get_choice_display(self.PARKING_CHOICES_DICT, self.parking, language_code)

    def get_walls_display(self, language_code=None):
        """Get walls display text in specified language"""
        return MultilingualChoiceMixin.get_choice_display(self.WALLS_CHOICES_DICT, self.walls, language_code)

    def get_gas_display(self, language_code=None):
        """Get gas display text in specified language"""
        return MultilingualChoiceMixin.get_choice_display(self.GAS_CHOICES_DICT, self.gas, language_code)

    def get_heating_display(self, language_code=None):
        """Get heating display text in specified language"""
        return MultilingualChoiceMixin.get_choice_display(self.HEATING_CHOICES_DICT, self.heating, language_code)

    def get_windows_view_display(self, language_code=None):
        """Get windows view display text in specified language"""
        if not self.windows_view:
            return ""
        displays = []
        for view in self.windows_view:
            display = MultilingualChoiceMixin.get_choice_display(self.WINDOW_VIEW_CHOICES_DICT, view, language_code)
            displays.append(display)
        return ", ".join(displays)

    @staticmethod
    def walking_minutes_from_seconds(sec: int) -> int:
        return max(1, round(sec / 60.0))

    @staticmethod
    def walking_minutes_from_distance_m(distance_m: int) -> int:
        return max(1, round(distance_m / 80))

    def refresh_metro_proximity(self):
        from .models import MetroStation
        if not self.location or not self.city_id:
            self.nearest_metro = None
            self.nearest_metro_distance_m = None
            self.nearest_metro_walking_min = None
            self.within_15min_metro = False
            return
        qs = MetroStation.objects.filter(city_id=self.city_id).annotate(
            distance=Distance("location", self.location)
        ).order_by("distance")
        nearest = qs.first()
        if not nearest:
            self.nearest_metro = None
            self.nearest_metro_distance_m = None
            self.nearest_metro_walking_min = None
            self.within_15min_metro = False
            return
        dist_m_straight = int(round(nearest.distance.m))
        route = walking_distance_duration_ors(
            origin_lon=self.location.x, origin_lat=self.location.y,
            dest_lon=nearest.location.x, dest_lat=nearest.location.y
        )
        if route:
            distance_m, duration_s = route
            walking_min = self.walking_minutes_from_seconds(duration_s)
        else:
            distance_m = dist_m_straight
            walking_min = self.walking_minutes_from_distance_m(distance_m)
        self.nearest_metro = nearest
        self.nearest_metro_distance_m = int(distance_m)
        self.nearest_metro_walking_min = int(walking_min)
        self.within_15min_metro = walking_min <= 15

    def save(self, *args, **kwargs):
        self.refresh_metro_proximity()
        super().save(*args, **kwargs)


class ApartmentImage(models.Model):
    """Apartment image model"""
    apartment = models.ForeignKey(Apartment, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="apartments/")
    is_cover = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = _("Apartment Image")
        verbose_name_plural = _("Apartment Images")
    
    def __str__(self): 
        return f"Image {self.id} of {self.apartment_id}"


class Favorite(models.Model):
    """User favorite apartments model"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favorites")
    apartment = models.ForeignKey(Apartment, on_delete=models.CASCADE, related_name="favorited_by")
    
    class Meta: 
        unique_together = (("user","apartment"),)
        verbose_name = _("Favorite")
        verbose_name_plural = _("Favorites")
    
    def __str__(self):
        return f"{self.user.username} likes {self.apartment.get_title()}"
