from rest_framework import serializers
from .models import Draw, DrawEntry, WinnerVerification


class DrawListSerializer(serializers.ModelSerializer):
    """Public-facing list of past/published draws."""
    class Meta:
        model = Draw
        fields = ['id', 'draw_month', 'status', 'winning_numbers', 'total_prize_pool', 'jackpot_rollover_amount']


class DrawEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = DrawEntry
        fields = ['id', 'draw', 'numbers_played', 'match_count', 'is_winner', 'prize_amount']
        read_only_fields = fields  # system-generated, never client-editable


class MyDrawEntriesSerializer(serializers.ModelSerializer):
    """A user's own participation history across draws."""
    draw_month = serializers.DateField(source='draw.draw_month', read_only=True)

    class Meta:
        model = DrawEntry
        fields = ['id', 'draw', 'draw_month', 'numbers_played', 'match_count', 'is_winner', 'prize_amount']

class WinnerVerificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = WinnerVerification
        fields = ['id', 'draw_entry', 'proof_screenshot', 'review_status', 'payment_status', 'reviewed_at', 'paid_at']
        read_only_fields = ['id', 'review_status', 'payment_status', 'reviewed_at', 'paid_at']