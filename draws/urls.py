from django.urls import path
from .views import DrawListView, DrawDetailView, MyDrawEntriesView, WinnerProofUploadView

urlpatterns = [
    path('', DrawListView.as_view(), name='draw-list'),
    path('<int:pk>/', DrawDetailView.as_view(), name='draw-detail'),
    path('my-entries/', MyDrawEntriesView.as_view(), name='my-draw-entries'),
    path('winner-proof/', WinnerProofUploadView.as_view(), name='winner-proof-upload'),
]