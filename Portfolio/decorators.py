# Portfolio/decorators.py
from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def admin_required(view_func):
    """Decorator to require admin access"""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please login to access this page")
            return redirect("dashboard_login")
        if request.user.user_type != "admin":
            messages.error(request, "You do not have permission to access this page")
            return redirect("dashboard_analytics")
        return view_func(request, *args, **kwargs)

    return wrapper


def editor_required(view_func):
    """Decorator to require editor or admin access"""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please login to access this page")
            return redirect("dashboard_login")
        if request.user.user_type not in ["admin", "editor"]:
            messages.error(request, "You do not have permission to access this page")
            return redirect("dashboard_analytics")
        return view_func(request, *args, **kwargs)

    return wrapper
