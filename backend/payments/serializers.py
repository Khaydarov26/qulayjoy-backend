from rest_framework import serializers

class CheckoutRequest(serializers.Serializer):
    plan_code = serializers.CharField()
    provider  = serializers.ChoiceField(choices=["click","payme","paylov"])
    success_url = serializers.URLField(required=False)
    fail_url    = serializers.URLField(required=False)

class CheckoutResponse(serializers.Serializer):
    payment_id = serializers.CharField()
    provider = serializers.CharField()
    redirect_url = serializers.URLField()
