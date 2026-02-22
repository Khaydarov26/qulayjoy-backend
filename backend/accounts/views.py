from django.conf import settings
from django.utils import timezone
from rest_framework import generics, permissions, views, response, status, serializers, parsers
from drf_spectacular.utils import (
    extend_schema, extend_schema_view, OpenApiParameter, OpenApiTypes,
    OpenApiExample, inline_serializer
)
import requests

from .serializers import (
    RegisterSerializer,
    SubscriptionPlanSerializer, SubscriptionSerializer,
    GoogleAuthSerializer, TelegramAuthSerializer,
    UserMeSerializer, UserMeUpdateSerializer,
)
from .models import Profile, SubscriptionPlan, Subscription

# -------- Registration --------

@extend_schema(
    tags=["Auth"],
    summary="Register a new user (renter or landlord)",
    description="""
Create a new user and profile.

- **role**: `renter` or `landlord`
- **phone**: optional; can be edited later

On success returns minimal user object. Use `/api/auth/token/` to obtain JWT after registration.
""",
    request=RegisterSerializer,
    responses={201: inline_serializer(
        name="RegisterResponse",
        fields={"id": serializers.IntegerField(), "username": serializers.CharField()}
    )},
    examples=[
        OpenApiExample(
            "Register renter",
            value={"username": "ali", "password": "P@ssw0rd!", "email": "ali@example.com", "role": "renter", "phone": "+998901112233"},
            request_only=True
        )
    ],
    auth=[],  # public
)
class RegisterView(generics.CreateAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer


# -------- Plans --------

@extend_schema(
    tags=["Subscriptions"],
    summary="List subscription plans",
    description="Public list of subscription plans a renter can purchase.",
    responses={200: SubscriptionPlanSerializer(many=True)},
    auth=[],  # public
)
class PlanListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = SubscriptionPlanSerializer
    queryset = SubscriptionPlan.objects.all().order_by("price_cents")


@extend_schema(
    tags=["Subscriptions"],
    summary="Create subscription",
    description="""
Activate a subscription for the authenticated user (mock payment).

Send the `plan_id` from `/api/auth/plans/`. The API immediately **activates** the plan
(start = now, end = now + duration_days). Replace with your payment flow later.
""",
    request=inline_serializer(name="SubscribeRequest", fields={
        "plan_id": serializers.IntegerField()
    }),
    responses={201: SubscriptionSerializer},
)
class SubscribeView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request, *args, **kwargs):
        plan_id = request.data.get("plan_id")
        try:
            plan = SubscriptionPlan.objects.get(pk=plan_id)
        except SubscriptionPlan.DoesNotExist:
            return response.Response({"detail":"Plan not found."}, status=status.HTTP_404_NOT_FOUND)
        now = timezone.now()
        sub = Subscription.objects.create(
            user=request.user, plan=plan, start=now, end=now + timezone.timedelta(days=plan.duration_days), is_active=True
        )
        return response.Response(SubscriptionSerializer(sub).data, status=status.HTTP_201_CREATED)


@extend_schema(
    tags=["Subscriptions"],
    summary="My subscriptions",
    description="List current and past subscriptions of the authenticated user.",
    responses={200: SubscriptionSerializer(many=True)},
)
class MySubscriptionView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = SubscriptionSerializer
    def get_queryset(self):
        return self.request.user.subscriptions.all()


# -------- Google --------

@extend_schema_view(
    get=extend_schema(
        tags=["Auth • Social (Google)"],
        summary="Google OAuth redirect (code → JWT)",
        description="""
**Authorization Code** flow callback. Google redirects here with `?code=...`.

Backend exchanges the code with Google, validates `id_token`, then returns your **JWT**.

Optional query:
- `role` — used only on first signup (`renter` or `landlord`)
""",
        parameters=[
            OpenApiParameter("code", OpenApiTypes.STR, OpenApiParameter.QUERY, required=True, description="Google OAuth `code`"),
            OpenApiParameter("state", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False, description="Opaque state"),
            OpenApiParameter("role", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False, enum=["renter","landlord"]),
        ],
        responses={200: inline_serializer(name="GoogleJWTResponse", fields={
            "access": serializers.CharField(),
            "refresh": serializers.CharField(),
            "user": serializers.JSONField(),
        })},
        auth=[],  # public
        examples=[OpenApiExample("Redirect example", value=None, response_only=True)],
    ),
    post=extend_schema(
        tags=["Auth • Social (Google)"],
        summary="Google One-Tap / ID token → JWT",
        description="""
Frontend obtains a Google **ID token** and posts it here.
Server verifies and returns your **JWT** pair.
""",
        request=inline_serializer(name="GoogleIdToken", fields={
            "id_token": serializers.CharField(),
            "role": serializers.ChoiceField(choices=["renter","landlord"], required=False),
        }),
        responses={200: inline_serializer(name="GoogleJWTResponse", fields={
            "access": serializers.CharField(),
            "refresh": serializers.CharField(),
            "user": serializers.JSONField(),
        })},
        auth=[],  # public
    ),
)
class GoogleAuthView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, *args, **kwargs):
        code = request.query_params.get("code")
        if not code:
            return response.Response({"detail":"Missing ?code"}, status=status.HTTP_400_BAD_REQUEST)
        role = request.query_params.get("role")
        data = {
            "code": code,
            "client_id": settings.GOOGLE_OAUTH_CLIENT_ID,
            "client_secret": settings.GOOGLE_OAUTH_CLIENT_SECRET,
            "redirect_uri": settings.GOOGLE_OAUTH_REDIRECT_URI,
            "grant_type": "authorization_code",
        }
        try:
            r = requests.post("https://oauth2.googleapis.com/token", data=data, timeout=10)
            r.raise_for_status()
            tok = r.json()
        except Exception as e:
            return response.Response({"detail": f"Token exchange failed: {e}"}, status=status.HTTP_400_BAD_REQUEST)

        id_token_jwt = tok.get("id_token")
        if not id_token_jwt:
            return response.Response({"detail":"No id_token in Google response"}, status=status.HTTP_400_BAD_REQUEST)

        ser = GoogleAuthSerializer(data={"id_token": id_token_jwt, "role": role})
        ser.is_valid(raise_exception=True)
        result = ser.save()
        return response.Response(result, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        ser = GoogleAuthSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        result = ser.save()
        return response.Response(result, status=status.HTTP_200_OK)


# -------- Telegram --------

@extend_schema(
    tags=["Auth • Social (Telegram)"],
    summary="Telegram Login Widget → JWT",
    description="""
Post the payload from Telegram Login Widget.

Backend verifies HMAC using `TELEGRAM_BOT_TOKEN` and returns your **JWT** pair.

Fields forwarded from Telegram: `id, first_name, last_name, username, photo_url, auth_date, hash`.
Optional: `role` (used only on first signup).
""",
    request=inline_serializer(name="TelegramLoginPayload", fields={
        "id": serializers.IntegerField(),
        "first_name": serializers.CharField(required=False, allow_blank=True),
        "last_name": serializers.CharField(required=False, allow_blank=True),
        "username": serializers.CharField(required=False, allow_blank=True),
        "photo_url": serializers.CharField(required=False, allow_blank=True),
        "auth_date": serializers.CharField(),
        "hash": serializers.CharField(),
        "role": serializers.ChoiceField(choices=["renter","landlord"], required=False),
    }),
    responses={200: inline_serializer(name="TelegramJWTResponse", fields={
        "access": serializers.CharField(),
        "refresh": serializers.CharField(),
        "user": serializers.JSONField(),
    })},
    auth=[],  # public
)
class TelegramAuthView(views.APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request, *args, **kwargs):
        ser = TelegramAuthSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        result = ser.save()
        return response.Response(result, status=status.HTTP_200_OK)


# -------- Profile: /user/me --------

@extend_schema(
    tags=["Auth / Profile"],
    summary="Get current user profile",
    description="Returns the authenticated user's info, profile (phone/role/avatar), active subscription summary, and basic stats.",
    responses={200: UserMeSerializer},
)
class UserMeView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserMeSerializer

    def get_object(self):
        # ensure profile exists so serializer has data
        Profile.objects.get_or_create(user=self.request.user)
        return self.request.user


@extend_schema(
    tags=["Auth / Profile"],
    summary="Update current user profile",
    description="""
Update any of the following fields. For `avatar`, send **multipart/form-data**.
All fields are optional; only sent fields will be changed.

Writable: `first_name`, `last_name`, `email`, `phone`, `role`, `avatar`
""",
    request=UserMeUpdateSerializer,
    responses={200: UserMeSerializer},
    examples=[
        OpenApiExample(
            "JSON update (no file)",
            value={"first_name": "Ali", "phone": "+99890...", "role": "renter"},
            request_only=True,
        )
    ],
)
class UserMeUpdateView(generics.UpdateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserMeUpdateSerializer
    parser_classes = [parsers.JSONParser, parsers.FormParser, parsers.MultiPartParser]

    def get_object(self):
        Profile.objects.get_or_create(user=self.request.user)
        return self.request.user

    def update(self, request, *args, **kwargs):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.update(self.get_object(), ser.validated_data)
        return response.Response(data, status=status.HTTP_200_OK)
