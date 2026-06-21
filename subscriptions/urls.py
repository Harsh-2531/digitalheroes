from django.urls import path
from .views import MySubscriptionView, SubscriptionCreateView, CreateCheckoutSessionView

urlpatterns = [
    path('me/', MySubscriptionView.as_view(), name='subscription-me'),
    path('create/', SubscriptionCreateView.as_view(), name='subscription-create'),
    path('checkout/', CreateCheckoutSessionView.as_view(), name='subscription-checkout'),
]