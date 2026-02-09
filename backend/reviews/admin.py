from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "note", "source", "created_at")
    search_fields = ("user__username", "texte", "source")
    list_filter = ("source", "created_at")
    ordering = ("-created_at",)

    # champs en lecture seule 
    readonly_fields = ("user", "created_at")
