import re
import unicodedata
from collections import Counter

from django.db.models import Count, Avg
from django.utils import timezone

from reviews.models import Review
from ai.models import Analysis


def _norm(s: str) -> str:
    s = (s or "").strip().lower()
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")  # enlève accents
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _split_topics(topics: str):
    if not topics:
        return []
    parts = re.split(r"[,;|/]+", topics)
    out = []
    for p in parts:
        t = _norm(p)
        if t:
            out.append(t)
    return out


def compute_stats(recent_limit: int = 10, days: int = 30):
    # Totaux
    total_reviews = Review.objects.count()
    total_analyses = Analysis.objects.count()

    # Comptage par sentiment
    counts = dict(
        Analysis.objects.values_list("sentiment")
        .annotate(c=Count("id"))
        .values_list("sentiment", "c")
    )

    pos = int(counts.get("POSITIVE", 0))
    neg = int(counts.get("NEGATIVE", 0))
    neu = int(counts.get("NEUTRAL", 0))
    total_sent = pos + neg + neu

    def pct(x):
        return round((x / total_sent) * 100, 2) if total_sent else 0.0

    sentiment_percent = {
        "POSITIVE": pct(pos),
        "NEGATIVE": pct(neg),
        "NEUTRAL": pct(neu),
    }

    # Note moyenne
    avg_score = Analysis.objects.aggregate(avg=Avg("score"))["avg"]
    avg_score = float(avg_score) if avg_score is not None else None

    # Top topics 
    counter = Counter()
    for a in Analysis.objects.exclude(topics__isnull=True).exclude(topics__exact="").only("topics"):
        for t in _split_topics(a.topics):
            counter[t] += 1

    top_topics = [{"topic": k, "count": v} for k, v in counter.most_common(10)]
    top3_topics = top_topics[:3]

    # Avis récents 
    recent_qs = Review.objects.order_by("-created_at")[:recent_limit]
    recent_reviews = []
    for r in recent_qs:
        a = getattr(r, "analysis", None)
        recent_reviews.append({
            "id": r.id,
            "created_at": r.created_at.isoformat() if getattr(r, "created_at", None) else None,
            "texte": getattr(r, "texte", None) or getattr(r, "content", None) or "",
            "sentiment": a.sentiment if a else None,
            "score": float(a.score) if a else None,
            "topics": _split_topics(a.topics) if a else [],
        })

    
    graph = {
        "sentiment": {
            "labels": ["POSITIVE", "NEGATIVE", "NEUTRAL"],
            "values": [pos, neg, neu],
            "percent": [sentiment_percent["POSITIVE"], sentiment_percent["NEGATIVE"], sentiment_percent["NEUTRAL"]],
        },
        "topics": {
            "labels": [x["topic"] for x in top_topics[:10]],
            "values": [x["count"] for x in top_topics[:10]],
        }
    }

   
    from django.db.models.functions import TruncDate
    since = timezone.now() - timezone.timedelta(days=days)

    daily = (
        Review.objects.filter(created_at__gte=since)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(count=Count("id"))
        .order_by("day")
    )

    graph["daily_reviews"] = {
        "labels": [row["day"].isoformat() for row in daily],
        "values": [row["count"] for row in daily],
    }

    return {
        "total_reviews": total_reviews,
        "total_analyses": total_analyses,

        "sentiment_percent": sentiment_percent,  
        "avg_score": avg_score,                  
        "top3_topics": top3_topics,              
        "recent_reviews": recent_reviews,       

        "graph": graph,                          
    }
