GIB = 1024**3

REGION_INTERNATIONAL = "international"
REGION_KENYA = "kenya"

REGIONAL_PLANS = {
    REGION_INTERNATIONAL: {
        "currency": "USD",
        "plans": {
            "free": {"identifier": "free", "amount_minor": 0, "storage_gb": 5},
            "basic": {"identifier": "basic", "amount_minor": 500, "storage_gb": 10},
            "plus": {"identifier": "plus", "amount_minor": 1200, "storage_gb": 100},
            "pro": {"identifier": "pro", "amount_minor": 2000, "storage_gb": 1000},
        },
    },
    REGION_KENYA: {
        "currency": "KES",
        "plans": {
            "free": {"identifier": "ke-free", "amount_minor": 0, "storage_gb": 5},
            "basic": {"identifier": "ke-basic", "amount_minor": 62700, "storage_gb": 20},
            "plus": {"identifier": "ke-plus", "amount_minor": 109900, "storage_gb": 100},
            "pro": {"identifier": "ke-pro", "amount_minor": 249900, "storage_gb": 500},
        },
    },
}

PLAN_NAMES = {
    "free": "Free",
    "basic": "Basic",
    "plus": "Plus",
    "pro": "Pro",
}

PLAN_FEATURES = {
    "free": [
        "5 GB photo storage",
        "Unlimited galleries",
        "Client favorites",
        "Secure gallery sharing",
    ],
    "basic": [
        "All Free features",
        "30 minutes of HD video",
        "Custom branding",
        "Connect a custom domain",
        "Full-resolution downloads",
        "100 campaign emails per month",
        "Unlimited mobile gallery apps",
        "Commission-free sales",
    ],
    "plus": [
        "All Basic features",
        "1 hour of HD video",
        "500 campaign emails per month",
    ],
    "pro": [
        "All Plus features",
        "2 hours of 4K video",
        "5,000 campaign emails per month",
        "Bulk share collections",
        "RAW photo support",
    ],
}


def plan_defaults(region, public_slug):
    regional = REGIONAL_PLANS[region]
    plan = regional["plans"][public_slug]
    storage_gb = plan["storage_gb"]
    features = list(PLAN_FEATURES[public_slug])
    features[0] = (
        f"{storage_gb:,} GB photo storage"
        if public_slug == "free"
        else features[0]
    )
    return {
        "slug": plan["identifier"],
        "public_slug": public_slug,
        "billing_region": region,
        "name": PLAN_NAMES[public_slug],
        "amount_minor": plan["amount_minor"],
        "currency": regional["currency"],
        "interval": "monthly",
        "storage_limit_bytes": storage_gb * GIB,
        "features": features,
        "display_order": list(PLAN_NAMES).index(public_slug),
        "is_active": True,
    }
