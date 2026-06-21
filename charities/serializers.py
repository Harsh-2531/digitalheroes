from rest_framework import serializers
from .models import Charity, CharityEvent


class CharityEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = CharityEvent
        fields = ['id', 'title', 'description', 'event_date']


class CharityListSerializer(serializers.ModelSerializer):
    """Lightweight version for the directory listing page."""
    class Meta:
        model = Charity
        fields = ['id', 'name', 'description', 'image', 'is_featured']


class CharityDetailSerializer(serializers.ModelSerializer):
    """Full version with nested events, for the individual charity profile page."""
    events = CharityEventSerializer(many=True, read_only=True)

    class Meta:
        model = Charity
        fields = ['id', 'name', 'description', 'image', 'is_featured', 'events']