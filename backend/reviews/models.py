from django.db import models
from django.contrib.auth.models import User


class Review(models.Model):
    # utilisateur qui a créé l’avis 
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="reviews"
    )

    texte = models.TextField()
    note = models.IntegerField(blank=True, null=True)
    source = models.CharField(max_length=100, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Avis de {self.user.username} (id={self.id})"
