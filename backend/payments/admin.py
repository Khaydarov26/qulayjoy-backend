from django.contrib import admin
from .models import Payment

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("id","provider","amount_uzs","status","merchant_trans_id","provider_tx_id","paid_at")
    search_fields = ("merchant_trans_id","provider_tx_id")
    readonly_fields = ("raw_request","raw_response")
