"""Server-owned Paystack channel configuration for each billing region."""

PAYMENT_METHODS_BY_REGION = {
    "international": (
        {
            "id": "card",
            "name": "Card",
            "description": "Visa, Mastercard and other cards supported by Paystack.",
        },
        {
            "id": "apple_pay",
            "name": "Apple Pay",
            "description": "Shown by Paystack on eligible Apple devices and browsers.",
        },
        {
            "id": "google_pay",
            "name": "Google Pay",
            "description": "Shown inside Paystack's card checkout on eligible devices.",
        },
    ),
    "kenya": (
        {
            "id": "mpesa",
            "name": "M-Pesa",
            "description": "Approve the secure Paystack STK prompt on your phone.",
        },
    ),
}


def payment_methods_for_region(region):
    return PAYMENT_METHODS_BY_REGION.get(region, PAYMENT_METHODS_BY_REGION["international"])


def paystack_channels_for_region(region):
    # Google Pay runs on Paystack's card channel and is surfaced automatically
    # by hosted Checkout when it is enabled for the merchant and device.
    if region == "kenya":
        return ["mobile_money"]
    return ["card", "apple_pay"]


def verified_channels_for_region(region):
    if region == "kenya":
        return {"mobile_money"}
    return {"card", "apple_pay"}
