from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from flats.multilingual import MultilingualNameMixin, MultilingualDescriptionMixin, MultilingualChoiceMixin


class Profile(models.Model):
    """User profile model with role support"""
    ROLE_CHOICES = MultilingualChoiceMixin.create_multilingual_choices({
        "renter": {"uz": "Ijara oluvchi", "ru": "Арендатор"},
        "landlord": {"uz": "Uy egasi", "ru": "Арендодатель"},
    })
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, verbose_name=_("Role"))
    phone = models.CharField(max_length=32, blank=True, verbose_name=_("Phone"))

    class Meta:
        verbose_name = _("Profile")
        verbose_name_plural = _("Profiles")

    def __str__(self): 
        return f"{self.user} ({self.get_role_display()})"

    def get_role_display(self, language_code=None):
        """Get role display text in specified language"""
        return MultilingualChoiceMixin.get_choice_display(self.ROLE_CHOICES, self.role, language_code)

    @property
    def is_subscribed(self) -> bool:
        now = timezone.now()
        return self.user.subscriptions.filter(start__lte=now, end__gte=now, is_active=True).exists()


class SubscriptionPlan(MultilingualNameMixin, MultilingualDescriptionMixin):
    """Subscription plan model with multilingual support"""
    slug = models.SlugField(unique=True)
    price_cents = models.PositiveIntegerField(default=0, verbose_name=_("Price (cents)"))
    duration_days = models.PositiveIntegerField(default=30, verbose_name=_("Duration (days)"))

    class Meta:
        verbose_name = _("Subscription Plan")
        verbose_name_plural = _("Subscription Plans")

    def __str__(self): 
        return f"{self.get_name()} ({self.duration_days}d)"


class Subscription(models.Model):
    """User subscription model"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="subscriptions")
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT, related_name="subscriptions")
    start = models.DateTimeField(verbose_name=_("Start date"))
    end = models.DateTimeField(verbose_name=_("End date"))
    is_active = models.BooleanField(default=True, verbose_name=_("Is active"))

    class Meta:
        ordering = ["-end"]
        verbose_name = _("Subscription")
        verbose_name_plural = _("Subscriptions")

    def __str__(self):
        return f"{self.user.username}: {self.plan.get_name()} [{self.start.date()}→{self.end.date()}]"
