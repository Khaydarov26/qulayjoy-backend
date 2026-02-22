from rest_framework.routers import DefaultRouter
from .views import (
    AmenityView, ExtraFeatureView, MetroView, ApartmentView,
    FavoriteView, CategoryView, DistrictView
)

router = DefaultRouter()
router.register("amenities", AmenityView)
router.register("extra-features", ExtraFeatureView)
router.register("metros", MetroView)
router.register("categories", CategoryView)
router.register("districts", DistrictView)  # NEW
router.register("apartments", ApartmentView, basename="apartments")

# Favorites (US + UK spellings)
router.register("favorites", FavoriteView, basename="favorites")
router.register("favourites", FavoriteView, basename="favourites")

urlpatterns = router.urls
