from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Profile, SubscriptionPlan, Subscription

# =========================
# Registration
# =========================
class RegisterSerializer(serializers.ModelSerializer):
    """Create a new user + profile (role/phone)."""
    role = serializers.ChoiceField(choices=[(k, k) for k, v in Profile.ROLE_CHOICES], write_only=True)
    phone = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ("username", "password", "email", "role", "phone")
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated):
        role = validated.pop("role")
        phone = validated.pop("phone", "")
        user = User.objects.create_user(**validated)
        Profile.objects.create(user=user, role=role, phone=phone)
        return user


# =========================
# Subscriptions (read-only)
# =========================
class SubscriptionPlanSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    
    class Meta:
        model = SubscriptionPlan
        fields = ("id", "slug", "name", "price_cents", "duration_days", "description")
    
    def get_name(self, obj):
        return obj.get_name()
    
    def get_description(self, obj):
        return obj.get_description()


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = SubscriptionPlanSerializer(read_only=True)

    class Meta:
        model = Subscription
        fields = ("id", "plan", "start", "end", "is_active")


# =========================
# Auth helpers (JWT)
# =========================
def issue_jwt_for_user(user: User) -> dict:
    refresh = RefreshToken.for_user(user)
    return {"refresh": str(refresh), "access": str(refresh.access_token)}


# =========================
# Google one-tap / OAuth
# =========================
class GoogleAuthSerializer(serializers.Serializer):
    """Accepts a Google id_token, verifies it, returns JWT pair (and creates user/profile on first login)."""
    id_token = serializers.CharField()
    role = serializers.ChoiceField(choices=[(k, k) for k, v in Profile.ROLE_CHOICES], required=False)

    def validate(self, attrs):
        from google.oauth2 import id_token as g_id_token
        from google.auth.transport import requests as g_requests
        from django.conf import settings

        token = attrs["id_token"]
        info = g_id_token.verify_oauth2_token(
            token, g_requests.Request(), settings.GOOGLE_OAUTH_CLIENT_ID or None
        )
        # basic checks
        if settings.GOOGLE_OAUTH_CLIENT_ID and info.get("aud") != settings.GOOGLE_OAUTH_CLIENT_ID:
            raise serializers.ValidationError("Invalid Google audience.")
        email = info.get("email")
        if not email:
            raise serializers.ValidationError("Google token missing email.")
        attrs["google_info"] = info
        attrs["email"] = email
        return attrs

    def create(self, validated):
        email = validated["email"]
        role = validated.get("role")  # optional
        defaults = {"username": email.split("@")[0]}
        user, created = User.objects.get_or_create(email=email, defaults=defaults)
        if created:
            Profile.objects.create(user=user, role=role or "renter")
        elif role and hasattr(user, "profile"):
            # do not downgrade landlord automatically; otherwise update if empty
            if not user.profile.role:
                user.profile.role = role
                user.profile.save()
        return {"user": user, **issue_jwt_for_user(user)}


# =========================
# Telegram Login Widget
# =========================
class TelegramAuthSerializer(serializers.Serializer):
    """Verifies Telegram payload HMAC; returns JWT pair (and creates user/profile on first login)."""
    id = serializers.IntegerField()
    first_name = serializers.CharField(required=False, allow_blank=True)
    last_name = serializers.CharField(required=False, allow_blank=True)
    username = serializers.CharField(required=False, allow_blank=True)
    photo_url = serializers.CharField(required=False, allow_blank=True)
    auth_date = serializers.CharField()
    hash = serializers.CharField()
    role = serializers.ChoiceField(choices=[(k, k) for k, v in Profile.ROLE_CHOICES], required=False)

    def validate(self, attrs):
        import hmac, hashlib
        from django.conf import settings

        token = settings.TELEGRAM_BOT_TOKEN
        if not token:
            raise serializers.ValidationError("Telegram bot token not configured.")
        data_check = {k: v for k, v in attrs.items() if k not in ["hash", "role"]}
        # build data-check-string in Telegram-specified order (sorted key=value lines)
        check_str = "\n".join(f"{k}={data_check[k]}" for k in sorted(data_check.keys()))
        secret = hashlib.sha256(token.encode()).digest()
        calc_hash = hmac.new(secret, msg=check_str.encode(), digestmod=hashlib.sha256).hexdigest()
        if calc_hash != attrs["hash"]:
            raise serializers.ValidationError("Invalid Telegram signature.")
        return attrs

    def create(self, validated):
        tg_id = validated["id"]
        role = validated.get("role")
        username = validated.get("username") or f"tg_{tg_id}"
        # create/find user without email
        user, created = User.objects.get_or_create(
            username=f"tg_{tg_id}",
            defaults={"first_name": validated.get("first_name", ""), "last_name": validated.get("last_name", "")},
        )
        if created:
            Profile.objects.create(user=user, role=role or "renter")
        return {"user": user, **issue_jwt_for_user(user)}


# =========================
# Me (profile read/update)
# =========================
class ProfileNestedSerializer(serializers.ModelSerializer):
    """Read-only nested profile block with a safe avatar URL."""
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = Profile
        fields = ["role", "phone", "avatar_url"]

    def get_avatar_url(self, obj):
        request = self.context.get("request")
        # avatar field is optional; handle absence gracefully
        avatar = getattr(obj, "avatar", None)
        if avatar:
            try:
                url = avatar.url
                return request.build_absolute_uri(url) if request else url
            except Exception:
                return None
        return None


class UserMeSerializer(serializers.ModelSerializer):
    """Complete payload for the profile page, with active subscription summary & quick stats."""
    profile = ProfileNestedSerializer()
    active_subscription = serializers.SerializerMethodField()
    stats = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name",
            "profile", "active_subscription", "stats",
        ]

    def get_active_subscription(self, user):
        sub = (
            Subscription.objects
            .filter(user=user, is_active=True)
            .order_by("-end")
            .first()
        )
        if not sub:
            return None
        now = timezone.now()
        days_left = 0
        if sub.end:
            delta = sub.end - now
            days_left = max(0, delta.days)
        plan_name = getattr(sub.plan, "name", getattr(sub.plan, "slug", ""))
        return {"plan": plan_name, "ends_at": sub.end, "days_left": days_left}

    def get_stats(self, user):
        # best-effort stats; ignore if related app not installed
        counts = {"favorites": 0, "listed_apartments": 0}
        try:
            from flats.models import Favorite, Apartment
            counts["favorites"] = Favorite.objects.filter(user=user).count()
            counts["listed_apartments"] = Apartment.objects.filter(landlord=user).count()
        except Exception:
            pass
        return counts


class UserMeUpdateSerializer(serializers.Serializer):
    """
    Writable fields for the current user.
    Send multipart/form-data to upload avatar; JSON works for text-only updates.
    """
    first_name = serializers.CharField(required=False, allow_blank=True, max_length=150)
    last_name  = serializers.CharField(required=False, allow_blank=True, max_length=150)
    email      = serializers.EmailField(required=False, allow_blank=True)
    phone      = serializers.CharField(required=False, allow_blank=True, max_length=64)
    role       = serializers.ChoiceField(required=False, choices=[(k, k) for k, v in Profile.ROLE_CHOICES])
    avatar     = serializers.ImageField(required=False, allow_null=True)

    def validate_email(self, value):
        if not value:
            return value
        # enforce uniqueness only if email is changing
        qs = User.objects.filter(email=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("This email is already in use.")
        return value

    def update(self, instance: User, validated_data):
        # Update User core fields
        for f in ("first_name", "last_name", "email"):
            if f in validated_data:
                setattr(instance, f, validated_data[f])
        instance.save()

        # Ensure profile exists
        profile, _ = Profile.objects.get_or_create(user=instance)

        # Update profile fields
        if "phone" in validated_data:
            profile.phone = validated_data["phone"]
        if "role" in validated_data and validated_data["role"]:
            profile.role = validated_data["role"]

        # Avatar: set new, or clear if explicitly null
        if "avatar" in validated_data:
            avatar = validated_data["avatar"]
            if avatar is None:
                if getattr(profile, "avatar", None):
                    profile.avatar.delete(save=False)
                    profile.avatar = None
            else:
                # if Profile has no avatar field, ignore silently
                if hasattr(profile, "avatar"):
                    profile.avatar = avatar

        profile.save()

        # Return fresh read shape
        return UserMeSerializer(instance, context=self.context).data
