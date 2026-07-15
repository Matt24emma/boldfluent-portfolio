# Portfolio/utils.py
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count, Sum, Avg, Q
from .models import Visitor, PageView, Conversion
import json
from collections import defaultdict
from django.db.models.functions import TruncDate


class AnalyticsEngine:
    """Professional analytics engine for SaaS metrics"""

    def __init__(self, days=30):
        self.days = days
        self.end_date = timezone.now()
        self.start_date = self.end_date - timedelta(days=days)

    def get_overview_metrics(self):
        """Get key SaaS metrics"""
        visitors = Visitor.objects.filter(last_visit__gte=self.start_date)
        page_views = PageView.objects.filter(viewed_at__gte=self.start_date)
        conversions = Conversion.objects.filter(created_at__gte=self.start_date)

        total_visitors = visitors.count()
        unique_visitors = visitors.values("visitor_id").distinct().count()
        total_page_views = page_views.count()
        total_conversions = conversions.count()

        conversion_rate = (
            (total_conversions / total_visitors * 100) if total_visitors > 0 else 0
        )

        return {
            "total_visitors": total_visitors,
            "unique_visitors": unique_visitors,
            "total_page_views": total_page_views,
            "total_conversions": total_conversions,
            "conversion_rate": round(conversion_rate, 2),
            "pages_per_session": (
                round(total_page_views / total_visitors, 2) if total_visitors > 0 else 0
            ),
        }

    def get_daily_traffic(self):
        """Get daily traffic for line chart"""
        daily_data = (
            Visitor.objects.filter(last_visit__gte=self.start_date)
            .annotate(day=TruncDate("last_visit"))
            .values("day")
            .annotate(
                visitors=Count("id", distinct=True), page_views=Sum("visit_count")
            )
            .order_by("day")
        )

        labels = [item["day"].strftime("%b %d") for item in daily_data]
        visitors_data = [item["visitors"] for item in daily_data]
        pageviews_data = [item["page_views"] or 0 for item in daily_data]

        return {
            "labels": labels,
            "visitors": visitors_data,
            "pageviews": pageviews_data,
        }

    def get_device_breakdown(self):
        """Get device type distribution"""
        device_data = (
            Visitor.objects.filter(last_visit__gte=self.start_date)
            .values("device_type")
            .annotate(count=Count("id"))
        )

        devices = {item["device_type"]: item["count"] for item in device_data}

        return {"labels": list(devices.keys()), "data": list(devices.values())}

    def get_geographic_distribution(self):
        """Get visitor distribution by country"""
        geo_data = (
            Visitor.objects.filter(
                last_visit__gte=self.start_date, country__isnull=False
            )
            .exclude(country="")
            .values("country")
            .annotate(count=Count("id"))
            .order_by("-count")[:10]
        )

        return {
            "labels": [item["country"] for item in geo_data],
            "data": [item["count"] for item in geo_data],
        }

    def get_conversion_funnel(self):
        """Get conversion funnel data"""
        funnel_stages = ["new", "contacted", "qualified", "converted", "lost"]
        funnel_data = {}

        for stage in funnel_stages:
            count = Conversion.objects.filter(
                created_at__gte=self.start_date, status=stage
            ).count()
            funnel_data[stage] = count

        return {
            "labels": ["New Leads", "Contacted", "Qualified", "Converted", "Lost"],
            "data": [
                funnel_data["new"],
                funnel_data["contacted"],
                funnel_data["qualified"],
                funnel_data["converted"],
                funnel_data["lost"],
            ],
        }

    def get_top_pages(self, limit=10):
        """Get top performing pages"""
        top_pages = (
            PageView.objects.filter(viewed_at__gte=self.start_date)
            .values("page_url", "page_title")
            .annotate(views=Count("id"), avg_time=Avg("time_spent"))
            .order_by("-views")[:limit]
        )

        return list(top_pages)

    def get_referrer_sources(self):
        """Get traffic sources breakdown"""
        referrers = (
            Visitor.objects.filter(last_visit__gte=self.start_date)
            .exclude(Q(referrer="") | Q(referrer__isnull=True))
            .values("referrer")
            .annotate(count=Count("id"))
            .order_by("-count")[:10]
        )

        # Categorize sources
        sources = {
            "Organic Search": 0,
            "Direct": 0,
            "Social Media": 0,
            "Referral": 0,
            "Email": 0,
            "Other": 0,
        }

        for item in referrers:
            referrer = item["referrer"].lower()
            if "google" in referrer or "bing" in referrer or "yahoo" in referrer:
                sources["Organic Search"] += item["count"]
            elif (
                "facebook" in referrer
                or "twitter" in referrer
                or "linkedin" in referrer
                or "instagram" in referrer
            ):
                sources["Social Media"] += item["count"]
            elif "mail" in referrer or "newsletter" in referrer:
                sources["Email"] += item["count"]
            elif referrer and referrer != "":
                sources["Referral"] += item["count"]
            else:
                sources["Direct"] += item["count"]

        return {"labels": list(sources.keys()), "data": list(sources.values())}

    def get_real_time_activity(self):
        """Get real-time active visitors (last 5 minutes)"""
        five_minutes_ago = timezone.now() - timedelta(minutes=5)

        active_visitors = Visitor.objects.filter(
            last_visit__gte=five_minutes_ago
        ).count()

        recent_page_views = PageView.objects.filter(viewed_at__gte=five_minutes_ago)[
            :20
        ]

        return {
            "active_count": active_visitors,
            "recent_activity": [
                {
                    "visitor_id": pv.visitor.visitor_id,
                    "page": pv.page_title,
                    "time": pv.viewed_at.strftime("%H:%M:%S"),
                }
                for pv in recent_page_views
            ],
        }

    def get_engagement_metrics(self):
        """Get user engagement metrics"""
        avg_session_duration = (
            Visitor.objects.filter(last_visit__gte=self.start_date).aggregate(
                avg=Avg("session_duration")
            )["avg"]
            or 0
        )

        bounce_rate = (
            Visitor.objects.filter(last_visit__gte=self.start_date, bounce=True).count()
            / Visitor.objects.filter(last_visit__gte=self.start_date).count()
            * 100
            if Visitor.objects.filter(last_visit__gte=self.start_date).count() > 0
            else 0
        )

        return {
            "avg_session_duration": round(avg_session_duration / 60, 1),  # in minutes
            "bounce_rate": round(bounce_rate, 1),
            "pages_per_session": self.get_overview_metrics()["pages_per_session"],
        }
