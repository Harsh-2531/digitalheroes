from rest_framework import serializers
from .models import Subscription
from charities.models import Charity


class SubscriptionSerializer(serializers.ModelSerializer):
    charity_name = serializers.CharField(source='charity.name', read_only=True)
    charity_contribution_percent = serializers.DecimalField(
        max_digits=5, decimal_places=2, required=False, default=10.00
    )

    class Meta:
        model = Subscription
        fields = [
            'id', 'plan', 'status', 'charity', 'charity_name',
            'charity_contribution_percent', 'start_date', 'renewal_date',
            'cancelled_at', 'created_at',
        ]
        read_only_fields = [
            'id', 'status', 'start_date', 'renewal_date',
            'cancelled_at', 'created_at',
        ]

    def validate_charity_contribution_percent(self, value):
        if value < 10:
            raise serializers.ValidationError("Charity contribution must be at least 10%.")
        return value

    