from rest_framework import generics, permissions, filters
from .models import Charity
from .serializers import CharityListSerializer, CharityDetailSerializer


class CharityListView(generics.ListAPIView):
    """
    Public charity directory. PRD: 'search and filter'.
    ?search=text filters by name/description.
    ?is_featured=true filters spotlight charities.
    """
    serializer_class = CharityListSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']

    def get_queryset(self):
        qs = Charity.objects.filter(is_active=True)
        is_featured = self.request.query_params.get('is_featured')
        if is_featured is not None:
            qs = qs.filter(is_featured=(is_featured.lower() == 'true'))
        return qs


class CharityDetailView(generics.RetrieveAPIView):
    """Individual charity profile page. Public."""
    queryset = Charity.objects.filter(is_active=True)
    serializer_class = CharityDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'pk'