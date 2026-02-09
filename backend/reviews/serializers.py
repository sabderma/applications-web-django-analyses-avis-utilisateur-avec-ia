from rest_framework import serializers
from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    
    user = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Review
        fields = [
            "id",
            "user",
            "texte",
            "note",
            "source",
            "created_at",
        ]
        read_only_fields = ["id", "created_at", "user"]
