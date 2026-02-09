from django.contrib import admin
from .models import Analysis


@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    list_display = ("id", "review", "sentiment", "score", "created_at")
    search_fields = ("sentiment", "topics")
    list_filter = ("sentiment", "created_at")
    ordering = ("-created_at",)

    # 🔒 champs protégés (on ne modifie pas une analyse à la main)
    readonly_fields = ("review", "sentiment", "score", "topics", "created_at")
