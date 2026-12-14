"""Server-owned Paystack channel configuration for each billing region."""

CARD = {
    "id": "card",
    "name": "Card",
    "description": "Pay with Visa, Mastercard or another card supported by Paystack.",
}
APPLE_PAY = {
    "id": "apple_pay",
    "name": "Apple Pay",
    "description": "Available on eligible Apple devices and browsers.",
}
GOOGLE_PAY = {
    "id": "google_pay",
    "name": "Google Pay",
    "description": "Available through Paystack's card checkout on eligible devices.",
}
MPESA = {
    "id": "mpesa",
    "name": "M-Pesa",
    "description": "Available for KES checkout through a secure M-Pesa prompt.",
}

PAYMENT_METHODS_BY_REGION = {
    "international": (CARD, APPLE_PAY, GOOGLE_PAY, MPESA),
    "kenya": (CARD, APPLE_PAY, GOOGLE_PAY, MPESA),
}


def payment_methods_for_region(region):
    return PAYMENT_METHODS_BY_REGION.get(region, PAYMENT_METHODS_BY_REGION["international"])


def paystack_channels_for_region(region):
    # Google Pay runs on Paystack's card channel and is surfaced automatically
    # by hosted Checkout when it is enabled for the merchant and device.
    if region == "kenya":
        return ["card", "apple_pay", "mobile_money"]
    return ["card", "apple_pay"]


def verified_channels_for_region(region):
    if region == "kenya":
        return {"card", "apple_pay", "mobile_money"}
    return {"card", "apple_pay"}
