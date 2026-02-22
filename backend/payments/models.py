import uuid
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _
from flats.multilingual import MultilingualChoiceMixin

# We reference existing accounts models to avoid duplication
class Payment(models.Model):
    """Payment model with multilingual provider and status support"""
    
    PROVIDERS = MultilingualChoiceMixin.create_multilingual_choices({
        "click": {"uz": "CLICK", "ru": "CLICK"},
        "payme": {"uz": "Payme", "ru": "Payme"},
        "paylov": {"uz": "Paylov", "ru": "Paylov"},
    })
    
    STATUSES = MultilingualChoiceMixin.create_multilingual_choices({
        "pending": {"uz": "Kutilmoqda", "ru": "Ожидается"},
        "paid": {"uz": "To'langan", "ru": "Оплачено"},
        "canceled": {"uz": "Bekor qilingan", "ru": "Отменено"},
        "failed": {"uz": "Muvaffaqiyatsiz", "ru": "Неудачно"},
    })

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name=_("User"))
    # link to your existing accounts.SubscriptionPlan & accounts.Subscription
    plan = models.ForeignKey("accounts.SubscriptionPlan", on_delete=models.PROTECT, verbose_name=_("Plan"))
    subscription = models.OneToOneField("accounts.Subscription", on_delete=models.PROTECT, null=True, blank=True, verbose_name=_("Subscription"))

    provider = models.CharField(max_length=12, choices=PROVIDERS, verbose_name=_("Provider"))
    amount_uzs = models.PositiveIntegerField(verbose_name=_("Amount (UZS)"))
    currency = models.CharField(max_length=3, default="UZS", verbose_name=_("Currency"))

    status = models.CharField(max_length=10, choices=STATUSES, default="pending", verbose_name=_("Status"))
    merchant_trans_id = models.CharField(max_length=64, unique=True, verbose_name=_("Merchant Transaction ID"))  # we set = subscription.id
    provider_tx_id = models.CharField(max_length=64, blank=True, verbose_name=_("Provider Transaction ID"))

    signature_ok = models.BooleanField(default=False, verbose_name=_("Signature OK"))
    raw_request = models.JSONField(default=dict, blank=True, verbose_name=_("Raw Request"))
    raw_response = models.JSONField(default=dict, blank=True, verbose_name=_("Raw Response"))
    callback_ip = models.GenericIPAddressField(null=True, blank=True, verbose_name=_("Callback IP"))

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created at"))
    paid_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Paid at"))

    class Meta:
        indexes = [models.Index(fields=["merchant_trans_id","provider","status"])]
        verbose_name = _("Payment")
        verbose_name_plural = _("Payments")

    def __str__(self):
        return f"{self.get_provider_display()}:{self.get_status_display()}:{self.merchant_trans_id}"

    def get_provider_display(self, language_code=None):
        """Get provider display text in specified language"""
        return MultilingualChoiceMixin.get_choice_display(self.PROVIDERS, self.provider, language_code)

    def get_status_display(self, language_code=None):
        """Get status display text in specified language"""
        return MultilingualChoiceMixin.get_choice_display(self.STATUSES, self.status, language_code)
