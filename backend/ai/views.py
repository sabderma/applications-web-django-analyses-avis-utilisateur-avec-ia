from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAdminUser  
from rest_framework.permissions import IsAdminUser
from .serializers import AnalysisSerializer

from reviews.models import Review
from .models import Analysis
from .services import analyze_text
from .stats import compute_stats


class AnalyzeReviewView(APIView):
    """
    Analyse manuelle d'un avis (ADMIN UNIQUEMENT)
    """
    permission_classes = [IsAdminUser]

    def post(self, request):
        review_id = request.data.get("review_id")

        if not review_id:
            return Response(
                {"error": "review_id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            review = Review.objects.get(id=review_id)
        except Review.DoesNotExist:
            return Response(
                {"error": "Review not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        sentiment, score, topics = analyze_text(review.texte)

        analysis, _ = Analysis.objects.update_or_create(
            review=review,
            defaults={
                "sentiment": sentiment,
                "score": score,
                "topics": topics
            },
        )

        return Response(
            {
                "review_id": review.id,
                "sentiment": analysis.sentiment,
                "score": analysis.score,
                "topics": analysis.topics,
            },
            status=status.HTTP_200_OK
        )


class StatsView(APIView):
    """
    Statistiques globales (ADMIN UNIQUEMENT)
    """
    permission_classes = [IsAdminUser]

    def get(self, request):
        return Response(compute_stats(), status=status.HTTP_200_OK)


class AnalysisListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        qs = Analysis.objects.select_related("review", "review__user").order_by("-created_at")
        data = AnalysisSerializer(qs, many=True).data
        return Response(data, status=status.HTTP_200_OK)
