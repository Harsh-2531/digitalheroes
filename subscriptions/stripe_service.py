import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_SECRET_KEY


def get_or_create_stripe_customer(user, subscription):
    """Ensure the user has a Stripe Customer object before checkout."""
    if subscription.stripe_customer_id:
        return subscription.stripe_customer_id

    customer = stripe.Customer.create(
        email=user.email,
        name=user.username,
        metadata={'user_id': str(user.id)},
    )
    subscription.stripe_customer_id = customer.id
    subscription.save(update_fields=['stripe_customer_id'])
    return customer.id


def create_checkout_session(user, subscription):
    """
    Creates a Stripe Checkout session for the user's chosen plan.
    PRD: 'Stripe (or equivalent PCI-compliant provider)'.
    """
    price_id = (
        settings.STRIPE_PRICE_MONTHLY if subscription.plan == 'monthly'
        else settings.STRIPE_PRICE_YEARLY
    )

    customer_id = get_or_create_stripe_customer(user, subscription)

    session = stripe.checkout.Session.create(
        customer=customer_id,
        payment_method_types=['card'],
        line_items=[{'price': price_id, 'quantity': 1}],
        mode='subscription',
        success_url=f"{settings.FRONTEND_URL}/dashboard?payment=success",
        cancel_url=f"{settings.FRONTEND_URL}/dashboard?payment=cancelled",
        metadata={'subscription_id': str(subscription.id), 'user_id': str(user.id)},
    )
    return session