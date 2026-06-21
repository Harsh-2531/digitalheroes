from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied, ValidationError
from .models import Draw, DrawEntry, WinnerVerification
from .serializers import (
    DrawListSerializer,
    MyDrawEntriesSerializer,
    WinnerVerificationSerializer,
)


class DrawListView(generics.ListAPIView):
    """
    Public: list published draws only (PRD: 'Admin controls publishing of draw results').
    Draft/simulation draws stay invisible to the public.
    """
    serializer_class = DrawListSerializer
    permission_classes = [permissions.AllowAny]
    queryset = Draw.objects.filter(status='published').order_by('-draw_month')


class DrawDetailView(generics.RetrieveAPIView):
    """Public: view a single published draw's results."""
    serializer_class = DrawListSerializer
    permission_classes = [permissions.AllowAny]
    queryset = Draw.objects.filter(status='published')
    lookup_field = 'pk'


class MyDrawEntriesView(generics.ListAPIView):
    """
    Authenticated: 'Participation summary (draws entered, upcoming draws)' — PRD Section 10.
    Shows the logged-in user's own entries across all draws.
    """
    serializer_class = MyDrawEntriesSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return DrawEntry.objects.filter(user=self.request.user).select_related('draw').order_by('-draw__draw_month')


class WinnerProofUploadView(generics.CreateAPIView):
    """
    PRD Section 09: winner uploads proof (screenshot of scores).
    Only the entry's own user may upload, and only if they're an actual winner.
    """
    serializer_class = WinnerVerificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        draw_entry_id = self.request.data.get('draw_entry')
        try:
            draw_entry = DrawEntry.objects.get(pk=draw_entry_id)
        except DrawEntry.DoesNotExist:
            raise ValidationError({'draw_entry': 'Draw entry not found.'})

        if draw_entry.user != self.request.user:
            raise PermissionDenied("You can only submit proof for your own winning entry.")

        if not draw_entry.is_winner:
            raise ValidationError({'draw_entry': 'This entry is not a winning entry.'})

        verification, _ = WinnerVerification.objects.update_or_create(
            draw_entry=draw_entry,
            defaults={
                'proof_screenshot': serializer.validated_data.get('proof_screenshot'),
                'review_status': 'submitted',
            },
        )
        serializer.instance = verification