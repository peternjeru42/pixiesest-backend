import hmac

from django.conf import settings

from .models import Subscription
from .pricing import REGION_INTERNATIONAL, REGION_KENYA


def country_code_from_request(request):
    proxy_country = request.headers.get("X-Droptop-Country", "").strip().upper()
    proxy_secret = request.headers.get("X-Droptop-Geo-Secret", "")
    configured_secret = settings.REGIONAL_PRICING_PROXY_SECRET
    if proxy_country and configured_secret and hmac.compare_digest(proxy_secret, configured_secret):
        return proxy_country

    if settings.TRUST_PLATFORM_GEO_HEADERS:
        for header in ("CF-IPCountry", "X-Vercel-IP-Country"):
            country = request.headers.get(header, "").strip().upper()
            if len(country) == 2 and country not in {"XX", "T1"}:
                return country
    return ""


def region_from_country(country_code):
    return REGION_KENYA if country_code == "KE" else REGION_INTERNATIONAL


def detected_region(request):
    return region_from_country(country_code_from_request(request))


def billing_region_for_user(user, fallback_region):
    if not user or not user.is_authenticated:
        return fallback_region
    subscription = Subscription.objects.filter(user=user).order_by("-created_at").only("billing_region").first()
    return subscription.billing_region if subscription else fallback_region
