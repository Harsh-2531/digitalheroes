from django.urls import path
from .views import GolfScoreListCreateView, GolfScoreDetailView

urlpatterns = [
    path('', GolfScoreListCreateView.as_view(), name='score-list-create'),
    path('<int:pk>/', GolfScoreDetailView.as_view(), name='score-detail'),
]