from django.db import migrations, models


GIB = 1024**3


KENYA_PLANS = [
    ("free", "Free", 0, 5),
    ("basic", "Basic", 62700, 20),
    ("plus", "Plus", 109900, 100),
    ("pro", "Pro", 249900, 500),
]


def seed_regional_plans(apps, schema_editor):
    BillingPlan = apps.get_model("billing", "BillingPlan")
    Subscription = apps.get_model("billing", "Subscription")
    PaymentTransaction = apps.get_model("billing", "PaymentTransaction")

    for plan in BillingPlan.objects.all():
        plan.public_slug = plan.slug
        plan.billing_region = "international"
        plan.save(update_fields=["public_slug", "billing_region"])

    for subscription in Subscription.objects.select_related("plan"):
        subscription.billing_region = "international"
        subscription.currency = subscription.plan.currency
        subscription.amount_minor = subscription.plan.amount_minor
        subscription.plan_identifier = subscription.plan.slug
        subscription.storage_limit_bytes = subscription.plan.storage_limit_bytes
        subscription.save(update_fields=[
            "billing_region", "currency", "amount_minor", "plan_identifier", "storage_limit_bytes"
        ])

    for payment in PaymentTransaction.objects.select_related("plan"):
        payment.billing_region = "international"
        payment.plan_identifier = payment.plan.slug
        payment.storage_limit_bytes = payment.plan.storage_limit_bytes
        payment.save(update_fields=["billing_region", "plan_identifier", "storage_limit_bytes"])

    feature_map = {
        plan.public_slug: plan.features
        for plan in BillingPlan.objects.filter(billing_region="international")
    }
    for order, (public_slug, name, amount_minor, storage_gb) in enumerate(KENYA_PLANS):
        BillingPlan.objects.update_or_create(
            slug=f"ke-{public_slug}",
            defaults={
                "public_slug": public_slug,
                "billing_region": "kenya",
                "name": name,
                "amount_minor": amount_minor,
                "currency": "KES",
                "interval": "monthly",
                "storage_limit_bytes": storage_gb * GIB,
                "features": feature_map.get(public_slug, []),
                "display_order": order,
                "is_active": True,
            },
        )


def remove_kenya_plans(apps, schema_editor):
    BillingPlan = apps.get_model("billing", "BillingPlan")
    BillingPlan.objects.filter(billing_region="kenya").delete()


class Migration(migrations.Migration):
    dependencies = [("billing", "0002_seed_droptop_plans")]

    operations = [
        migrations.AddField(
            model_name="billingplan",
            name="billing_region",
            field=models.CharField(db_index=True, default="international", max_length=24),
        ),
        migrations.AddField(
            model_name="billingplan",
            name="public_slug",
            field=models.SlugField(db_index=True, default="free", max_length=32),
        ),
        migrations.AddField(
            model_name="subscription",
            name="amount_minor",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="subscription",
            name="billing_region",
            field=models.CharField(db_index=True, default="international", max_length=24),
        ),
        migrations.AddField(
            model_name="subscription",
            name="currency",
            field=models.CharField(default="USD", max_length=3),
        ),
        migrations.AddField(
            model_name="subscription",
            name="plan_identifier",
            field=models.SlugField(default="free", max_length=32),
        ),
        migrations.AddField(
            model_name="subscription",
            name="storage_limit_bytes",
            field=models.PositiveBigIntegerField(default=5368709120),
        ),
        migrations.AddField(
            model_name="paymenttransaction",
            name="billing_region",
            field=models.CharField(db_index=True, default="international", max_length=24),
        ),
        migrations.AddField(
            model_name="paymenttransaction",
            name="country_code",
            field=models.CharField(blank=True, max_length=2),
        ),
        migrations.AddField(
            model_name="paymenttransaction",
            name="plan_identifier",
            field=models.SlugField(default="free", max_length=32),
        ),
        migrations.AddField(
            model_name="paymenttransaction",
            name="storage_limit_bytes",
            field=models.PositiveBigIntegerField(default=5368709120),
        ),
        migrations.RunPython(seed_regional_plans, remove_kenya_plans),
        migrations.AddConstraint(
            model_name="billingplan",
            constraint=models.UniqueConstraint(
                fields=("billing_region", "public_slug"), name="unique_plan_per_billing_region"
            ),
        ),
    ]
