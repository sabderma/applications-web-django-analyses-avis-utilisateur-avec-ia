from django.db import models
from reviews.models import Review


class Analysis(models.Model):
    review = models.OneToOneField(
        Review,
        on_delete=models.CASCADE,
        related_name="analysis"
    )

    sentiment = models.CharField(max_length=20)  # POSITIVE / NEGATIVE / NEUTRAL
    score = models.FloatField()                  # 0..1 ou -1..1
    topics = models.TextField(blank=True, null=True)  # ex: "prix, livraison, qualité"

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Analysis Review #{self.review_id} ({self.sentiment})"
