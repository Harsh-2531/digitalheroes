from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from .models import Subscription
from .serializers import SubscriptionSerializer
from .stripe_service import create_checkout_session


class MySubscriptionView(generics.RetrieveUpdateAPIView):
    """
    Each user has at most one subscription record.
    GET: view it. PATCH: update charity/contribution % (not plan/status — that's Stripe's job).
    """
    serializer_class = SubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        obj, _ = Subscription.objects.get_or_create(user=self.request.user)
        # Defensive self-heal: an active subscription should always have a
        # start_date. Covers edge cases around webhook retry timing.
        if obj.status == 'active' and obj.start_date is None:
            obj.start_date = timezone.now()
            obj.save(update_fields=['start_date'])
        return obj


class SubscriptionCreateView(generics.CreateAPIView):
    """
    Initial subscription creation/update — captures the user's plan & charity
    choice BEFORE payment. Status stays 'inactive' until the Stripe webhook
    confirms payment.
    """
    serializer_class = SubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        subscription, _ = Subscription.objects.update_or_create(
            user=self.request.user,
            defaults=serializer.validated_data,
        )

        output_serializer = self.get_serializer(subscription)
        return Response(output_serializer.data, status=status.HTTP_200_OK)


class CreateCheckoutSessionView(APIView):
    """
    PRD Section 04: initiates the Stripe payment flow for the user's
    already-selected plan/charity (created via SubscriptionCreateView).
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        subscription, _ = Subscription.objects.get_or_create(user=request.user)

        if not subscription.plan:
            return Response(
                {'detail': 'Select a plan before starting checkout.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        session = create_checkout_session(request.user, subscription)
        return Response({'checkout_url': session.url})