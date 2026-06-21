import stripe
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.utils import timezone
from .models import Subscription

stripe.api_key = settings.STRIPE_SECRET_KEY


@method_decorator(csrf_exempt, name='dispatch')
class StripeWebhookView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
        except (ValueError, stripe.error.SignatureVerificationError):
            return HttpResponse(status=400)

        event_type = event['type']
        data = event['data']['object']

        if event_type == 'checkout.session.completed':
            self._handle_checkout_completed(data)
        elif event_type == 'invoice.payment_failed':
            self._handle_payment_failed(data)
        elif event_type == 'customer.subscription.deleted':
            self._handle_subscription_cancelled(data)

        return HttpResponse(status=200)

    def _handle_checkout_completed(self, session):
        metadata = session['metadata'] if 'metadata' in session else {}
        subscription_id = metadata.get('subscription_id') if metadata else None

        if not subscription_id:
            return

        try:
            subscription = Subscription.objects.get(pk=subscription_id)
        except Subscription.DoesNotExist:
            return

        subscription.status = 'active'
        subscription.stripe_subscription_id = session['subscription'] if 'subscription' in session else None
        subscription.start_date = timezone.now()
        subscription.save()

    def _handle_payment_failed(self, invoice):
        stripe_sub_id = invoice['subscription'] if 'subscription' in invoice else None
        if stripe_sub_id:
            Subscription.objects.filter(stripe_subscription_id=stripe_sub_id).update(status='lapsed')

    def _handle_subscription_cancelled(self, stripe_subscription):
        sub_id = stripe_subscription['id'] if 'id' in stripe_subscription else None
        if sub_id:
            Subscription.objects.filter(stripe_subscription_id=sub_id).update(
                status='cancelled', cancelled_at=timezone.now()
            )