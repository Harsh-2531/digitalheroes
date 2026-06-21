from rest_framework import generics, permissions
from rest_framework.exceptions import ValidationError
from .models import GolfScore
from .serializers import GolfScoreSerializer


class GolfScoreListCreateView(generics.ListCreateAPIView):
    """
    GET: list the current user's scores (latest 5, reverse chronological).
    POST: add a new score. Enforces the PRD's rolling-5-scores rule.
    """
    serializer_class = GolfScoreSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return GolfScore.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        user = self.request.user

        # PRD: "Only one score entry is permitted per date.
        # An existing score entry for a date may only be edited or deleted."
        date_played = serializer.validated_data['date_played']
        if GolfScore.objects.filter(user=user, date_played=date_played).exists():
            raise ValidationError({
                'date_played': 'A score already exists for this date. Edit or delete it instead of creating a new one.'
            })

        serializer.save(user=user)

        # PRD: "Only the latest 5 scores are retained at any time.
        # A new score replaces the oldest stored score automatically."
        scores = GolfScore.objects.filter(user=user).order_by('-date_played')
        if scores.count() > 5:
            oldest_excess = scores[5:]  # everything beyond the top 5
            GolfScore.objects.filter(pk__in=[s.pk for s in oldest_excess]).delete()


class GolfScoreDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PUT/PATCH/DELETE a single score. Users can only touch their own."""
    serializer_class = GolfScoreSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return GolfScore.objects.filter(user=self.request.user)