from django.urls import path
from .views import AnalyzeReviewView, StatsView, AnalysisListView

urlpatterns = [
    path("analyze/", AnalyzeReviewView.as_view(), name="admin-analyze-review"),
    path("stats/", StatsView.as_view(), name="admin-stats"),
    path("analyses/", AnalysisListView.as_view(), name="admin-analyses"),
]
