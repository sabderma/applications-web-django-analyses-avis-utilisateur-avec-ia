from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Review
from .serializers import ReviewSerializer
from ai.models import Analysis
from ai.services import analyze_text


class ReviewListCreateView(generics.ListCreateAPIView):
    queryset = Review.objects.select_related("user").all().order_by("-created_at")
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
       
        review = serializer.save(user=self.request.user)

        
        sentiment, score, topics = analyze_text(review.texte)
        Analysis.objects.update_or_create(
            review=review,
            defaults={"sentiment": sentiment, "score": score, "topics": topics},
        )
