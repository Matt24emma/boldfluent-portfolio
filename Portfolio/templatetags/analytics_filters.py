# Portfolio/templatetags/analytics_filters.py
from django import template

register = template.Library()


@register.filter
def format_number(value):
    """Format large numbers with K, M, B suffixes"""
    if value is None:
        return "0"
    value = int(value)
    if value >= 1_000_000_000:
        return f"{value/1_000_000_000:.1f}B"
    if value >= 1_000_000:
        return f"{value/1_000_000:.1f}M"
    if value >= 1_000:
        return f"{value/1_000:.1f}K"
    return str(value)


@register.filter
def percentage(value):
    """Format as percentage"""
    if value is None:
        return "0%"
    return f"{value:.1f}%"


@register.filter
def duration_minutes(seconds):
    """Convert seconds to minutes"""
    if not seconds:
        return "0 min"
    minutes = int(seconds) // 60
    return f"{minutes} min"
