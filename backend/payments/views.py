from datetime import datetime, timezone
from urllib.parse import urlencode
from django.conf import settings
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework import permissions, status, views
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiExample, OpenApiResponse

from accounts.models import SubscriptionPlan, Subscription  # reuse existing models
from .models import Payment
from .serializers import CheckoutRequest, CheckoutResponse
from .utils import click as clickutil
from .utils import payme as paymeutil

@extend_schema(tags=["payments"], request=CheckoutRequest, responses={200: OpenApiResponse(CheckoutResponse)})
class CheckoutView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        s = CheckoutRequest(data=request.data); s.is_valid(raise_exception=True)
        plan = SubscriptionPlan.objects.get(slug=s.validated_data["plan_code"])
        provider = s.validated_data["provider"]
        success_url = s.validated_data.get("success_url") or f"{settings.PUBLIC_BASE_URL}/payments/success/"
        fail_url = s.validated_data.get("fail_url") or f"{settings.PUBLIC_BASE_URL}/payments/fail/"

        with transaction.atomic():
            sub = Subscription.objects.create(user=request.user, plan=plan, start=datetime.now(timezone.utc), end=datetime.now(timezone.utc), is_active=False)
            pay = Payment.objects.create(
                user=request.user, plan=plan, provider=provider,
                amount_uzs=plan.price_cents if hasattr(plan, "price_cents") else getattr(plan, "price_uzs", 0),
                merchant_trans_id=str(sub.id), subscription=sub
            )

        if provider == "click":
            q = {
                "service_id": settings.CLICK["SERVICE_ID"],
                "merchant_id": settings.CLICK["MERCHANT_ID"],
                "amount": f"{pay.amount_uzs:.2f}",
                "transaction_param": pay.merchant_trans_id,
                "return_url": success_url,
            }
            url = "https://my.click.uz/services/pay?" + urlencode(q)
            return Response({"payment_id": str(pay.id), "provider": "click", "redirect_url": url})

        if provider == "payme":
            rid, pay_url = paymeutil.create_receipt_and_paylink(
                pay.amount_uzs, account={"order_id": pay.merchant_trans_id}, return_url=success_url
            )
            pay.provider_tx_id = rid
            pay.save(update_fields=["provider_tx_id"])
            return Response({"payment_id": str(pay.id), "provider": "payme", "redirect_url": pay_url})

        if provider == "paylov":
            # placeholder until Paylov provides docs:
            url = f"{settings.PAYLOV['RETURN_URL']}?order={pay.merchant_trans_id}&status=demo"
            return Response({"payment_id": str(pay.id), "provider": "paylov", "redirect_url": url})

        return Response({"detail":"Unsupported provider"}, status=400)

@method_decorator(csrf_exempt, name="dispatch")
class ClickWebhookView(views.APIView):
    permission_classes = [permissions.AllowAny]
    @extend_schema(tags=["payments"], methods=["POST"], responses={200: OpenApiResponse(None)})
    def post(self, request):
        data = request.POST.dict() or request.data
        action = int(data.get("action", -1))
        merchant_trans_id = data.get("merchant_trans_id")
        click_trans_id = data.get("click_trans_id")
        service_id = data.get("service_id")
        amount = data.get("amount")
        sign_time = data.get("sign_time")
        sign_string = data.get("sign_string")
        error = int(data.get("error", 0))

        try:
            pay = Payment.objects.select_for_update().get(merchant_trans_id=merchant_trans_id, provider="click")
        except Payment.DoesNotExist:
            return JsonResponse({"error": -5, "error_note": "Order not found", "merchant_trans_id": merchant_trans_id})

        # verify MD5
        if action == 0:
            calc = clickutil.sign_prepare(click_trans_id, service_id, merchant_trans_id, amount, action, sign_time)
        else:
            calc = clickutil.sign_complete(click_trans_id, service_id, merchant_trans_id, str(pay.id), amount, action, sign_time)
        if calc != sign_string:
            return JsonResponse({"error": -1, "error_note": "SIGNATURE ERROR", "merchant_trans_id": merchant_trans_id})

        if action == 0:
            if int(float(amount)) != pay.amount_uzs:
                return JsonResponse({"error": -2, "error_note": "Incorrect amount", "merchant_trans_id": merchant_trans_id})
            return JsonResponse({
                "click_trans_id": click_trans_id,
                "merchant_trans_id": merchant_trans_id,
                "merchant_prepare_id": str(pay.id),
                "error": 0, "error_note": "Success",
            })
        elif action == 1:
            if error == 0:
                pay.status = "paid"; pay.provider_tx_id = click_trans_id; pay.signature_ok = True
                pay.paid_at = datetime.now(timezone.utc)
                pay.save(update_fields=["status","provider_tx_id","signature_ok","paid_at"])
                # activate subscription period properly (use your accounts logic if different)
                pay.subscription.is_active = True
                pay.subscription.end = pay.subscription.start + (pay.subscription.end - pay.subscription.start or (pay.subscription.start - pay.subscription.start))
                pay.subscription.save(update_fields=["is_active","start","end"])
                return JsonResponse({
                    "click_trans_id": click_trans_id,
                    "merchant_trans_id": merchant_trans_id,
                    "merchant_confirm_id": str(pay.id),
                    "error": 0, "error_note":"Success",
                })
            else:
                pay.status = "canceled"; pay.save(update_fields=["status"])
                return JsonResponse({
                    "click_trans_id": click_trans_id,
                    "merchant_trans_id": merchant_trans_id,
                    "merchant_confirm_id": str(pay.id),
                    "error": error, "error_note": data.get("error_note","Canceled"),
                })
        return JsonResponse({"error": -3, "error_note": "Action not found"})
