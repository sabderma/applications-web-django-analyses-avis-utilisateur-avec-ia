from rest_framework import serializers
from .models import Analysis


class AnalysisSerializer(serializers.ModelSerializer):
    
    review = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Analysis
        fields = [
            "id",
            "review",
            "sentiment",
            "score",
            "topics",
            "created_at",
        ]
        read_only_fields = ["id", "created_at", "review"]
