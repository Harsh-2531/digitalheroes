from rest_framework import serializers
from .models import GolfScore


class GolfScoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = GolfScore
        fields = ['id', 'score', 'date_played', 'created_at']
        read_only_fields = ['id', 'created_at']