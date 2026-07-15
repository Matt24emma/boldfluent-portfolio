# Portfolio/urls.py
from django.urls import path
from . import views

app_name = "portfolio"

urlpatterns = [
    # Frontend URLs
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("blog/", views.blog, name="blog"),
    path("service/", views.service, name="service"),
    path("pricing/", views.pricing, name="pricing"),
    path("conversion/", views.conversion, name="conversion"),
    # Tracking URLs
    path("detect-location/", views.detect_location, name="detect-location"),
    path("track-visitor/", views.track_visitor, name="track-visitor"),
    # Dashboard Auth URLs
    path("dashboard/login/", views.dashboard_login, name="dashboard_login"),
    path("dashboard/register/", views.dashboard_register, name="dashboard_register"),
    path("dashboard/logout/", views.dashboard_logout, name="dashboard_logout"),
    path("dashboard/change-password/", views.change_password, name="change_password"),
    path(
        "dashboard/password-reset/", views.password_reset_request, name="password_reset"
    ),
    path(
        "dashboard/password-reset/confirm/<uidb64>/<token>/",
        views.password_reset_confirm,
        name="password_reset_confirm",
    ),
    # Dashboard URLs
    path("dashboard/analytics/", views.dashboard_analytics, name="dashboard_analytics"),
    path("dashboard/blogs/", views.dashboard_blogs, name="dashboard_blogs"),
    path("dashboard/blogs/create/", views.blog_create, name="blog_create"),
    path("dashboard/blogs/edit/<slug:slug>/", views.blog_edit, name="blog_edit"),
    path("dashboard/blogs/delete/<slug:slug>/", views.blog_delete, name="blog_delete"),
    path("dashboard/conversions/", views.conversions_list, name="conversions_list"),
    path(
        "dashboard/conversions/<int:pk>/update/",
        views.conversion_update,
        name="conversion_update",
    ),
    path("dashboard/visitors/", views.visitors_list, name="visitors_list"),
    path(
        "dashboard/visitor/<uuid:visitor_ids>/",
        views.visitor_detail,
        name="visitor_detail",
    ),
]
