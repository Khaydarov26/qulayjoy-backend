from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.contrib.gis.db.models.functions import Distance
from django.utils.translation import gettext as _
import logging
from rest_framework import viewsets, mixins, permissions, status, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import (
    extend_schema, extend_schema_view, OpenApiParameter, OpenApiTypes,
    OpenApiExample, inline_serializer
)

from .models import City, MetroStation, Amenity, ExtraFeature, Apartment, Favorite, ApartmentCategory, District
from .serializers import (
    AmenitySerializer, ExtraFeatureSerializer, MetroSerializer,
    ApartmentListSerializer, ApartmentDetailSerializer, ApartmentGeoSerializer,
    ApartmentCategorySerializer, DistrictSerializer, ApartmentAISearchSerializer,
)
from .filters import ApartmentFilter, MetroFilter, DistrictFilter
from .services.gemini_ai_search import gemini_ai_service

logger = logging.getLogger(__name__)


# -------- Reference: Categories --------

@extend_schema(tags=["Reference • Categories"], summary="List apartment categories",
               responses=ApartmentCategorySerializer(many=True), auth=[])
class CategoryView(viewsets.ReadOnlyModelViewSet):
    queryset = ApartmentCategory.objects.all().order_by("name_uz")
    serializer_class = ApartmentCategorySerializer


# -------- Reference: Districts --------

@extend_schema(
    tags=["Reference • Districts"],
    summary="List districts",
    parameters=[
        OpenApiParameter("city", OpenApiTypes.INT, OpenApiParameter.QUERY, description="City ID"),
        OpenApiParameter("q", OpenApiTypes.STR, OpenApiParameter.QUERY, description="Search by name (icontains)"),
    ],
    responses=DistrictSerializer(many=True),
    auth=[],
)
class DistrictView(viewsets.ReadOnlyModelViewSet):
    queryset = District.objects.all().order_by("name_uz")
    serializer_class = DistrictSerializer
    filterset_class = DistrictFilter



# -------- Amenity / ExtraFeature --------

@extend_schema(tags=["Reference • Amenities"], summary="List amenities", responses=AmenitySerializer(many=True), auth=[])
class AmenityView(viewsets.ReadOnlyModelViewSet):
    queryset = Amenity.objects.all().order_by("name_uz")
    serializer_class = AmenitySerializer


@extend_schema(tags=["Reference • ExtraFeatures"], summary="List extra features", responses=ExtraFeatureSerializer(many=True), auth=[])
class ExtraFeatureView(viewsets.ReadOnlyModelViewSet):
    queryset = ExtraFeature.objects.all().order_by("name_uz")
    serializer_class = ExtraFeatureSerializer


# -------- Metros --------

@extend_schema(
    tags=["Reference • Metro"],
    summary="List metro stations",
    parameters=[
        OpenApiParameter("city", OpenApiTypes.INT, OpenApiParameter.QUERY, description="City ID"),
        OpenApiParameter("q", OpenApiTypes.STR, OpenApiParameter.QUERY, description="Search by name (icontains)"),
    ],
    responses=MetroSerializer(many=True),
    auth=[],
)
class MetroView(viewsets.ReadOnlyModelViewSet):
    queryset = MetroStation.objects.all().order_by("name_uz")
    serializer_class = MetroSerializer
    filterset_class = MetroFilter
    
    def list(self, request, *args, **kwargs):
        # Get all metros without pagination
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        
        # Return in pagination format but with all results
        return Response({
            'count': queryset.count(),
            'next': None,
            'previous': None,
            'results': serializer.data
        })

# -------- Apartments --------

APT_FILTER_PARAMS = [
    OpenApiParameter("search", OpenApiTypes.STR, OpenApiParameter.QUERY, description="Full-text search in `title` and `address`"),
    OpenApiParameter("ordering", OpenApiTypes.STR, OpenApiParameter.QUERY, description="Sort by: `price`, `created_at`, `area_m2`, `nearest_metro_walking_min` (prefix with `-` for desc)"),
    OpenApiParameter("city", OpenApiTypes.INT, OpenApiParameter.QUERY, description="City ID"),
    OpenApiParameter("district", OpenApiTypes.INT, OpenApiParameter.QUERY, description="District ID"),
    OpenApiParameter("categories", OpenApiTypes.STR, OpenApiParameter.QUERY, description="Comma-separated category slugs (e.g. `boys,girls`)"),
    OpenApiParameter("rooms", OpenApiTypes.STR, OpenApiParameter.QUERY, enum=["studio","1","2","3","4","5","6","7"]),
    OpenApiParameter("price_min", OpenApiTypes.NUMBER, OpenApiParameter.QUERY),
    OpenApiParameter("price_max", OpenApiTypes.NUMBER, OpenApiParameter.QUERY),
    OpenApiParameter("area_min", OpenApiTypes.NUMBER, OpenApiParameter.QUERY),
    OpenApiParameter("area_max", OpenApiTypes.NUMBER, OpenApiParameter.QUERY),
    OpenApiParameter("balcony", OpenApiTypes.STR, OpenApiParameter.QUERY, enum=["none","balcony","loggia","terrace"]),
    OpenApiParameter("finishing", OpenApiTypes.STR, OpenApiParameter.QUERY, enum=["none","cosmetic","required","designer","euro"]),
    OpenApiParameter("bathroom", OpenApiTypes.STR, OpenApiParameter.QUERY, enum=["combined","separate","multi"]),
    OpenApiParameter("windows_view", OpenApiTypes.STR, OpenApiParameter.QUERY, description="Comma-separated: `yard,park,street`"),
    OpenApiParameter("floor_min", OpenApiTypes.INT, OpenApiParameter.QUERY),
    OpenApiParameter("floor_max", OpenApiTypes.INT, OpenApiParameter.QUERY),
    OpenApiParameter("year_min", OpenApiTypes.INT, OpenApiParameter.QUERY, description="Building year ≥"),
    OpenApiParameter("year_max", OpenApiTypes.INT, OpenApiParameter.QUERY, description="Building year ≤"),
    OpenApiParameter("amenities", OpenApiTypes.STR, OpenApiParameter.QUERY, description="Repeatable: `?amenities=1&amenities=2`"),
    OpenApiParameter("extra_features", OpenApiTypes.STR, OpenApiParameter.QUERY, description="Repeatable: `?extra_features=3&extra_features=4`"),
    OpenApiParameter("parking", OpenApiTypes.STR, OpenApiParameter.QUERY, enum=["none","closed","garage","underground","open"]),
    OpenApiParameter("walls", OpenApiTypes.STR, OpenApiParameter.QUERY, enum=["brick","gazoblock","penoblock","keramoblock","concrete","slagblock"]),
    OpenApiParameter("elevators", OpenApiTypes.STR, OpenApiParameter.QUERY, enum=["1","2","3plus"]),
    OpenApiParameter("gas", OpenApiTypes.STR, OpenApiParameter.QUERY, enum=["none","main","reservoir"]),
    OpenApiParameter("heating", OpenApiTypes.STR, OpenApiParameter.QUERY, enum=["none","central","autonomous"]),
    OpenApiParameter("is_bargain", OpenApiTypes.BOOL, OpenApiParameter.QUERY),
    OpenApiParameter("nearest_metro", OpenApiTypes.INT, OpenApiParameter.QUERY, description="Metro ID to filter exact match"),
    OpenApiParameter("within_15min_metro", OpenApiTypes.BOOL, OpenApiParameter.QUERY),
    OpenApiParameter("near_metro", OpenApiTypes.INT, OpenApiParameter.QUERY, description="Sort result by distance to this metro (annotates & orders)"),
]

@extend_schema_view(
    list=extend_schema(
        tags=["Apartments"],
        summary="Search apartments",
        description="Filterable & pageable listing. Returns lightweight list with images, categories, and nearest-metro info.",
        parameters=APT_FILTER_PARAMS,
        responses={200: ApartmentListSerializer(many=True)},
        examples=[OpenApiExample("Find 2-room near metro within 15min", value="?rooms=2&within_15min_metro=true&ordering=nearest_metro_walking_min")],
        auth=[],  # public
    ),
    retrieve=extend_schema(
        tags=["Apartments"],
        summary="Get apartment details (subscription-gated for renters)",
        description="""
Returns full detail. **Renters** require an **active subscription** (or be the owner/staff).
Landlords always see their own listings.
""",
        responses={200: ApartmentDetailSerializer, 403: inline_serializer(name="Forbidden", fields={"detail": serializers.CharField()})},
    ),
    create=extend_schema(
        tags=["Apartments • Landlord"],
        summary="Create apartment",
        description="Landlord creates a listing. At least **3 images** required when listing is active. Use `category_slugs` to set categories.",
        responses={201: ApartmentDetailSerializer, 400: inline_serializer("BadRequest", {"detail": serializers.CharField()})},
    ),
    partial_update=extend_schema(
        tags=["Apartments • Landlord"],
        summary="Update apartment (partial)",
        description="Update any subset of fields. Use `category_slugs` to change categories.",
        responses={200: ApartmentDetailSerializer},
    ),
    destroy=extend_schema(
        tags=["Apartments • Landlord"],
        summary="Delete apartment",
        description="Soft rules apply in business layer (if any). Currently hard delete.",
        responses={204: None},
    ),
)
@method_decorator(cache_page(30), name="list")
class ApartmentView(viewsets.ModelViewSet):
    queryset = Apartment.objects.select_related(
        "city","district","landlord","nearest_metro"
    ).prefetch_related("amenities","extra_features","images","categories").order_by("-created_at")
    filterset_class = ApartmentFilter
    search_fields = ["title","address"]
    ordering_fields = ["price","created_at","area_m2","nearest_metro_walking_min"]

    def get_permissions(self):
        if self.action in ["create","update","partial_update","destroy"]:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def get_serializer_class(self):
        return ApartmentDetailSerializer if self.action in ["retrieve","create","update","partial_update"] else ApartmentListSerializer

    def get_queryset(self):
        qs = super().get_queryset().filter(is_active=True)
        metro_id = self.request.query_params.get("near_metro")
        if metro_id:
            try:
                metro = MetroStation.objects.get(pk=metro_id)
                qs = qs.annotate(distance=Distance("location", metro.location)).order_by("distance")
            except MetroStation.DoesNotExist:
                pass
        return qs

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        u = request.user
        # if not u.is_authenticated:
        #     return Response({"detail":"Subscription required for full details."}, status=status.HTTP_403_FORBIDDEN)
        role = getattr(getattr(u, "profile", None), "role", None)
        is_owner = (instance.landlord_id == u.id)
        is_subscribed = getattr(getattr(u, "profile", None), "is_subscribed", False)
        if role == "renter" and not (is_subscribed or is_owner or u.is_staff or u.is_superuser):
            return Response({"detail":"Active subscription required for full details."}, status=status.HTTP_403_FORBIDDEN)
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @extend_schema(
        tags=["Apartments • Map"],
        summary="GeoJSON for map view",
        description="Returns up to 1000 apartments with geometry for Leaflet map. Categories are returned as `category_slugs`.",
        parameters=APT_FILTER_PARAMS,
        responses={200: ApartmentGeoSerializer(many=True)},
        auth=[],  # public
    )
    @action(detail=False, methods=["get"])
    def map(self, request):
        qs = self.filter_queryset(self.get_queryset())
        serializer = ApartmentGeoSerializer(qs[:1000], many=True)
        return Response(serializer.data)

    @extend_schema(
        tags=["Apartments • AI Search"],
        summary="AI-powered apartment search",
        description="Search apartments using Google Gemini AI for natural language understanding, supporting Uzbek, Russian, and English languages",
        parameters=[
            OpenApiParameter("query", OpenApiTypes.STR, OpenApiParameter.QUERY, required=True, 
                           description="Natural language search query (e.g., 'apartment near metro station')"),
            OpenApiParameter("language", OpenApiTypes.STR, OpenApiParameter.QUERY, 
                           description="Language preference: 'uz', 'ru', 'en', or 'auto' (default: auto)"),
        ],
        responses={
            200: inline_serializer(
                name="AISearchResponse",
                fields={
                    "success": serializers.BooleanField(),
                    "query": inline_serializer(
                        name="QueryInfo",
                        fields={
                            "original": serializers.CharField(),
                            "detected_language": serializers.CharField(),
                            "processed_language": serializers.CharField(),
                            "extracted_criteria": serializers.JSONField(),
                        }
                    ),
                    "results": inline_serializer(
                        name="SearchResults",
                        fields={
                            "apartments": ApartmentAISearchSerializer(many=True),
                            "count": serializers.IntegerField(),
                            "filters_applied": serializers.JSONField(),
                        }
                    ),
                    "suggestions": serializers.ListField(child=serializers.CharField()),
                    "metadata": serializers.JSONField(),
                }
            ),
            400: inline_serializer(name="BadRequest", fields={"error": serializers.CharField()}),
            500: inline_serializer(name="ServerError", fields={"error": serializers.CharField()}),
        },
        examples=[
            OpenApiExample("Metro Search", value="?query=apartment near metro station"),
            OpenApiExample("Budget Search", value="?query=cheap apartment under 200 dollars"),
            OpenApiExample("Room Search", value="?query=2 room apartment with balcony"),
        ],
        auth=[],  # public
    )
    @action(detail=False, methods=["get"])
    def ai_search(self, request):
        """
        Process natural language query using Google Gemini AI and return apartment search results.
        Supports multi-language queries with structured criteria extraction.
        """
        try:
            query = request.query_params.get('query', '').strip()
            language = request.query_params.get('language', 'auto')
            
            if not query:
                return Response({
                    'success': False,
                    'error': _('Query parameter is required'),
                    'message': _('Please provide a search query')
                }, status=status.HTTP_400_BAD_REQUEST)
            
            result = gemini_ai_service.process_query_with_ai(query, language)
            
            if not result['success']:
                return Response({
                    'success': False,
                    'error': result.get('error', _('AI processing failed')),
                    'message': result.get('message', _('Failed to process search query'))
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            queryset = self.get_queryset()
            filtered_queryset = gemini_ai_service.apply_criteria_to_queryset(
                queryset, result['query']['extracted_criteria']
            )
            
            serializer = ApartmentAISearchSerializer(filtered_queryset, many=True)
            
            result['results']['apartments'] = serializer.data
            result['results']['count'] = filtered_queryset.count()
            
            return Response(result, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"AI search error: {e}")
            return Response({
                'success': False,
                'error': str(e),
                'message': _('AI processing failed. Please try again.')
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# -------- Favorites --------

@extend_schema_view(
    list=extend_schema(
        tags=["Favorites"],
        summary="My favorite apartments",
        description="Returns the **apartments** favorited by the authenticated user (paginated).",
        responses={200: ApartmentListSerializer(many=True)},
    ),
    create=extend_schema(
        tags=["Favorites"],
        summary="Add to favorites",
        request=inline_serializer(name="FavoriteCreate", fields={"apartment": serializers.IntegerField()}),
        responses={200: inline_serializer(name="OK", fields={"ok": serializers.BooleanField()})},
    ),
    destroy=extend_schema(
        tags=["Favorites"],
        summary="Remove from favorites",
        parameters=[OpenApiParameter("id", OpenApiTypes.INT, OpenApiParameter.PATH, description="Apartment ID to unfavorite")],
        responses={200: inline_serializer(name="OK", fields={"ok": serializers.BooleanField()})},
    ),
)
class FavoriteView(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet):
    """
    GET /api/favourites/ or /api/favorites/ -> list apartments user has favorited
    POST /api/favorites/ { "apartment": <id> } -> add
    DELETE /api/favorites/<apartment_id>/ -> remove
    """
    permission_classes = [permissions.IsAuthenticated]
    queryset = Favorite.objects.all()  # used for create/destroy

    # We return apartments, not Favorite rows
    def list(self, request, *args, **kwargs):
        qs = Apartment.objects.select_related("city","district","nearest_metro","landlord").prefetch_related(
            "images","amenities","extra_features","categories"
        ).filter(favorited_by__user=request.user, is_active=True).order_by("-created_at")

        page = self.paginate_queryset(qs)
        ser = ApartmentListSerializer(page or qs, many=True, context={"request": request})
        if page is not None:
            return self.get_paginated_response(ser.data)
        return Response(ser.data)

    def create(self, request, *args, **kwargs):
        apt_id = request.data.get("apartment")
        Favorite.objects.get_or_create(user=request.user, apartment_id=apt_id)
        return Response({"ok": True})

    def destroy(self, request, *args, **kwargs):
        obj = Favorite.objects.filter(user=request.user, apartment_id=kwargs.get("pk")).first()
        if obj: obj.delete()
        return Response({"ok": True})
