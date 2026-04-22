from django.urls import path
from .views import (
    SessionListView,
    ParticipantListView,
    AllocationListView,
    AllocateView,
    CancelView
)

urlpatterns = [
    path('sessions/', SessionListView.as_view()),
    path('participants/', ParticipantListView.as_view()),
    path('allocations/', AllocationListView.as_view()),
    path('allocate/', AllocateView.as_view()),
    path('cancel/', CancelView.as_view()),
]