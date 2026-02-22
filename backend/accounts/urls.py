from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.utils import extend_schema
from .views import (
    RegisterView, PlanListView, SubscribeView, MySubscriptionView,
    GoogleAuthView, TelegramAuthView, UserMeView, UserMeUpdateView)

@extend_schema(
    tags=["Auth"],
    summary="Obtain JWT pair (username/password)",
    description="Standard password login that returns **access** and **refresh** tokens.",
)
class TokenObtainPairDoc(TokenObtainPairView):
    pass

@extend_schema(
    tags=["Auth"],
    summary="Refresh JWT access token",
    description="Exchange a valid **refresh** token for a new **access** token.",
)
class TokenRefreshDoc(TokenRefreshView):
    pass

urlpatterns = [
    path("register/", RegisterView.as_view()),
    path("token/", TokenObtainPairDoc.as_view()),
    path("token/refresh/", TokenRefreshDoc.as_view()),
    
    path("user/me/", UserMeView.as_view(), name="user-me"),
    path("user/me/update/", UserMeUpdateView.as_view(), name="user-me-update"),

    # subscriptions
    path("plans/", PlanListView.as_view()),
    path("subscribe/", SubscribeView.as_view()),
    path("my-subscriptions/", MySubscriptionView.as_view()),

    # social auth (returns JWT)
    path("google/", GoogleAuthView.as_view()),
    path("telegram/", TelegramAuthView.as_view()),
]
