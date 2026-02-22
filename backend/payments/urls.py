from django.urls import path
from .views import CheckoutView, ClickWebhookView

urlpatterns = [
    path("checkout/", CheckoutView.as_view(), name="payments-checkout"),
    path("click/webhook/", ClickWebhookView.as_view(), name="click-webhook"),
    # Add Payme Merchant JSON-RPC later if needed:
    # path("payme/merchant/", PaymeMerchantView.as_view(), name="payme-merchant"),
]
