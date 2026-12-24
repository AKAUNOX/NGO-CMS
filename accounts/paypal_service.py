
from decimal import Decimal

import requests
from decouple import config


PAYPAL_BASE_URL = config(
    "PAYPAL_BASE_URL",
    default="https://api-m.sandbox.paypal.com"
)

PAYPAL_RETURN_URL = config(
    "PAYPAL_RETURN_URL",
    default="http://127.0.0.1:8000/donate/success/"
)

PAYPAL_CANCEL_URL = config(
    "PAYPAL_CANCEL_URL",
    default="http://127.0.0.1:8000/donate/cancel/"
)

PAYPAL_SUBSCRIPTION_RETURN_URL = config(
    "PAYPAL_SUBSCRIPTION_RETURN_URL",
    default="http://127.0.0.1:8000/donate/subscription/success/"
)


def get_paypal_access_token():
    response = requests.post(
        f"{PAYPAL_BASE_URL}/v1/oauth2/token",
        auth=(
            config("PAYPAL_CLIENT_ID"),
            config("PAYPAL_CLIENT_SECRET"),
        ),
        headers={"Accept": "application/json"},
        data={"grant_type": "client_credentials"},
        timeout=20,
    )

    response.raise_for_status()
    return response.json()["access_token"]


def create_paypal_order(amount, currency="USD"):
    token = get_paypal_access_token()

    response = requests.post(
        f"{PAYPAL_BASE_URL}/v2/checkout/orders",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        },
        json={
            "intent": "CAPTURE",
            "purchase_units": [
                {
                    "amount": {
                        "currency_code": currency,
                        "value": f"{Decimal(str(amount)):.2f}",
                    }
                }
            ],
            "application_context": {
                "return_url": PAYPAL_RETURN_URL,
                "cancel_url": PAYPAL_CANCEL_URL,
            },
        },
        timeout=20,
    )

    response.raise_for_status()
    return response.json()


def capture_paypal_order(order_id):
    token = get_paypal_access_token()

    response = requests.post(
        f"{PAYPAL_BASE_URL}/v2/checkout/orders/{order_id}/capture",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        },
        timeout=20,
    )

    response.raise_for_status()
    return response.json()


def create_paypal_subscription_product():
    token = get_paypal_access_token()

    response = requests.post(
        f"{PAYPAL_BASE_URL}/v1/catalogs/products",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        },
        json={
            "name": "NGO Monthly Donation",
            "description": "Monthly recurring donation for NGO projects",
            "type": "SERVICE",
            "category": "CHARITY",
        },
        timeout=20,
    )

    response.raise_for_status()
    return response.json()


def create_paypal_subscription_plan(product_id):
    token = get_paypal_access_token()

    response = requests.post(
        f"{PAYPAL_BASE_URL}/v1/billing/plans",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
            "Prefer": "return=representation",
        },
        json={
            "product_id": product_id,
            "name": "NGO Monthly Donation Plan",
            "description": "Monthly recurring NGO donation of 5 USD",
            "billing_cycles": [
                {
                    "frequency": {
                        "interval_unit": "MONTH",
                        "interval_count": 1,
                    },
                    "tenure_type": "REGULAR",
                    "sequence": 1,
                    "total_cycles": 0,
                    "pricing_scheme": {
                        "fixed_price": {
                            "value": "5.00",
                            "currency_code": "USD",
                        }
                    },
                }
            ],
            "payment_preferences": {
                "auto_bill_outstanding": True,
                "setup_fee_failure_action": "CONTINUE",
                "payment_failure_threshold": 3,
            },
        },
        timeout=20,
    )

    response.raise_for_status()
    return response.json()


def create_paypal_subscription(plan_id):
    token = get_paypal_access_token()

    response = requests.post(
        f"{PAYPAL_BASE_URL}/v1/billing/subscriptions",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
            "Prefer": "return=representation",
        },
        json={
            "plan_id": plan_id,
            "application_context": {
                "brand_name": "NGO CMS",
                "user_action": "SUBSCRIBE_NOW",
                "return_url": PAYPAL_SUBSCRIPTION_RETURN_URL,
                "cancel_url": PAYPAL_CANCEL_URL,
            },
        },
        timeout=20,
    )

    response.raise_for_status()
    return response.json()


def get_paypal_subscription_details(subscription_id):
    token = get_paypal_access_token()

    response = requests.get(
        f"{PAYPAL_BASE_URL}/v1/billing/subscriptions/{subscription_id}",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        timeout=20,
    )

    response.raise_for_status()
    return response.json()
