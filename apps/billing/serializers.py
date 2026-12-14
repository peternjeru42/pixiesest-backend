from rest_framework import serializers

from .models import BillingPlan, PaymentTransaction, Subscription
from .payment_methods import payment_methods_for_region


class BillingPlanSerializer(serializers.ModelSerializer):
    slug = serializers.CharField(source="public_slug", read_only=True)
    identifier = serializers.CharField(source="slug", read_only=True)
    price = serializers.SerializerMethodField()
    storage_gb = serializers.SerializerMethodField()
    payment_methods = serializers.SerializerMethodField()

    class Meta:
        model = BillingPlan
        fields = [
            "slug",
            "identifier",
            "name",
            "amount_minor",
            "price",
            "currency",
            "billing_region",
            "interval",
            "storage_limit_bytes",
            "storage_gb",
            "payment_methods",
            "features",
            "display_order",
        ]

    def get_price(self, obj):
        return f"{obj.amount_minor / 100:.2f}"

    def get_storage_gb(self, obj):
        return obj.storage_limit_bytes // 1024**3

    def get_payment_methods(self, obj):
        return payment_methods_for_region(obj.billing_region) if obj.amount_minor else ()


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = BillingPlanSerializer(read_only=True)
    automatic_renewal = serializers.SerializerMethodField()

    class Meta:
        model = Subscription
        fields = [
            "id",
            "plan",
            "billing_region",
            "currency",
            "amount_minor",
            "plan_identifier",
            "storage_limit_bytes",
            "automatic_renewal",
            "status",
            "next_payment_at",
            "grace_period_ends_at",
            "cancel_at_period_end",
            "cancelled_at",
            "created_at",
        ]

    def get_automatic_renewal(self, obj):
        return bool(obj.paystack_subscription_code)


class PaymentTransactionSerializer(serializers.ModelSerializer):
    plan_name = serializers.CharField(source="plan.name", read_only=True)

    class Meta:
        model = PaymentTransaction
        fields = [
            "id", "reference", "plan_name", "expected_amount_minor", "currency",
            "billing_region", "plan_identifier", "storage_limit_bytes", "status", "paid_at", "created_at",
            "channel",
        ]


class CheckoutSerializer(serializers.Serializer):
    plan = serializers.SlugField()

    def validate_plan(self, value):
        if value not in {"basic", "plus", "pro"}:
            raise serializers.ValidationError("Choose a valid paid plan.")
        return value


class VerifyPaymentSerializer(serializers.Serializer):
    reference = serializers.CharField(max_length=100)
