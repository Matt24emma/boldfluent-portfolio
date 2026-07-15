# Portfolio/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import login, authenticate, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta, datetime
from django.db.models import Count, Sum, Q, Avg
from django.db.models.functions import TruncDate
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator
from django.conf import settings
import requests
import json
import secrets

from .models import (
    User,
    Visitor,
    Conversion,
    BlogPost,
    Category,
    Tag,
    PageView,
    ConversionMetric,
)
from .forms import (
    CustomUserCreationForm,
    CustomAuthenticationForm,
    CustomPasswordChangeForm,
    CustomPasswordResetForm,
    CustomSetPasswordForm,
    BlogPostForm,
)
from .utils import AnalyticsEngine
from .decorators import admin_required, editor_required

# ==================== FRONTEND VIEWS ====================


def home(request):
    return render(request, "Portfolio/home.html")


def about(request):
    return render(request, "Portfolio/about.html")


def blog(request):
    categories = Category.objects.all()
    tags = Tag.objects.all()

    if request.method == "POST":
        title = request.POST.get("title")
        slug = request.POST.get("slug")
        excerpt = request.POST.get("excerpt")
        content = request.POST.get("content")
        featured_image = request.FILES.get("featured_image")
        category_id = request.POST.get("category")
        tag_ids = request.POST.getlist("tags")
        status = request.POST.get("status")
        scheduled_at = request.POST.get("scheduled_at")
        meta_title = request.POST.get("meta_title")
        meta_description = request.POST.get("meta_description")
        focus_keyword = request.POST.get("focus_keyword")
        pdf_file = request.FILES.get("pdf_file")

        blog_post = BlogPost(
            title=title,
            slug=slug,
            excerpt=excerpt,
            content=content,
            featured_image=featured_image,
            author=request.user if request.user.is_authenticated else None,
            category=Category.objects.get(id=category_id) if category_id else None,
            status=status,
            scheduled_at=scheduled_at if scheduled_at else None,
            meta_title=meta_title,
            meta_description=meta_description,
            focus_keyword=focus_keyword,
            pdf_file=pdf_file,
        )
        blog_post.save()

        if tag_ids:
            blog_post.tags.set(tag_ids)

    context = {
        "categories": categories,
        "tags": tags,
    }
    return render(request, "Portfolio/blog.html", context)


def service(request):
    return render(request, "Portfolio/service.html")


def pricing(request):
    return render(request, "Portfolio/pricing.html")


def conversion(request):
    if request.method == "POST":
        fullname = request.POST.get("fullname", "").strip()
        email = request.POST.get("email", "").strip()
        company = request.POST.get("company", "").strip()
        website = request.POST.get("website", "").strip()
        project_goal = request.POST.get("project-goal", "").strip()
        budget = request.POST.get("budget", "").strip()
        project_timeline = request.POST.get("project-timeline", "").strip()
        project_description = request.POST.get("project-description", "").strip()

        conversion = Conversion.objects.create(
            fullname=fullname,
            email=email,
            company=company,
            website=website,
            project_goal=project_goal,
            budget=budget,
            project_timeline=project_timeline,
            project_description=project_description,
        )

        messages.success(request, "Thank you! We will contact you shortly.")
        return redirect("portfolio:conversion")

    return render(request, "Portfolio/conversion.html")


# ==================== TRACKING VIEWS ====================


def detect_location(request):
    response = requests.get("https://ipwho.is/")
    data = response.json()
    return JsonResponse(
        {
            "country": data.get("country") or "",
            "city": data.get("city") or "",
            "ip": data.get("ip") or "",
        }
    )


def track_visitor(request):
    try:
        data = json.loads(request.body)
        ip = request.META.get("REMOTE_ADDR")

        visitor, created = Visitor.objects.get_or_create(
            visitor_id=data.get("visitor_id"),
            defaults={
                "ip_address": ip,
                "user_agent": data.get("user_agent"),
                "country": data.get("country"),
                "city": data.get("city"),
                "visit_count": data.get("visit_count", 1),
                "utm_source": data.get("utm_source"),
                "utm_medium": data.get("utm_medium"),
                "utm_campaign": data.get("utm_campaign"),
                "device_type": data.get("deviceType"),
                "browser": data.get("browser"),
                "operating_system": data.get("operating_system"),
                "current_page": data.get("current_page"),
                "page_title": data.get("page_title"),
                "referrer": data.get("referrer"),
            },
        )

        if not created:
            visitor.visit_count += 1
            visitor.last_visit = timezone.now()
            visitor.save()

        # Track page view
        PageView.objects.create(
            visitor=visitor,
            page_url=data.get("current_page"),
            page_title=data.get("page_title"),
            scroll_depth=data.get("scroll_depth", 0),
        )

        return JsonResponse({"status": "saved"})

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


# ==================== DASHBOARD AUTH VIEWS ====================


def dashboard_login(request):
    if request.user.is_authenticated:
        return redirect("portfolio:dashboard_analytics")

    if request.method == "POST":
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            email = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")

            try:
                user = User.objects.get(email=email)
                user = authenticate(request, username=user.username, password=password)
                if user is not None:
                    login(request, user)
                    user.last_login_ip = request.META.get("REMOTE_ADDR")
                    user.save()
                    messages.success(
                        request, f"Welcome back, {user.first_name or user.email}!"
                    )
                    return redirect("portfolio:dashboard_analytics")
                else:
                    messages.error(request, "Invalid email or password.")
            except User.DoesNotExist:
                messages.error(request, "No account found with this email.")
    else:
        form = CustomAuthenticationForm()

    return render(request, "Portfolio/dashboard/login.html", {"form": form})


def dashboard_register(request):
    if request.user.is_authenticated:
        return redirect("portfolio:dashboard_analytics")

    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # First user becomes admin
            if User.objects.count() == 1:
                user.user_type = "admin"
                user.save()

            login(request, user)
            messages.success(
                request, "Account created successfully! Welcome to the dashboard."
            )
            return redirect("portfolio:dashboard_analytics")
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = CustomUserCreationForm()

    return render(request, "Portfolio/dashboard/register.html", {"form": form})


def dashboard_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("portfolio:dashboard_login")


@login_required
def change_password(request):
    if request.method == "POST":
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Your password was successfully updated!")
            return redirect("portfolio:dashboard_analytics")
        else:
            messages.error(request, "Please correct the error below.")
    else:
        form = CustomPasswordChangeForm(request.user)

    return render(request, "Portfolio/dashboard/change_password.html", {"form": form})


def password_reset_request(request):
    if request.method == "POST":
        form = CustomPasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            try:
                user = User.objects.get(email=email)
                token = secrets.token_urlsafe(32)
                user.reset_password_token = token
                user.reset_password_expires = timezone.now() + timedelta(hours=24)
                user.save()

                reset_url = request.build_absolute_uri(
                    f"/portfolio/dashboard/password-reset/confirm/{user.id}/{token}/"
                )

                # Send email
                html_message = render_to_string(
                    "Portfolio/dashboard/password_reset_email.html",
                    {
                        "user": user,
                        "reset_url": reset_url,
                    },
                )

                send_mail(
                    subject="Password Reset Request",
                    message=f"Click the link to reset your password: {reset_url}",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email],
                    html_message=html_message,
                    fail_silently=False,
                )

                messages.success(
                    request, "Password reset link has been sent to your email."
                )
                return redirect("portfolio:dashboard_login")
            except User.DoesNotExist:
                messages.error(request, "No account found with this email.")
    else:
        form = CustomPasswordResetForm()

    return render(request, "Portfolio/dashboard/password_reset.html", {"form": form})


def password_reset_confirm(request, uidb64, token):
    try:
        user = User.objects.get(id=uidb64)
        if (
            user.reset_password_token != token
            or user.reset_password_expires < timezone.now()
        ):
            messages.error(request, "Password reset link is invalid or has expired.")
            return redirect("portfolio:password_reset")
    except User.DoesNotExist:
        messages.error(request, "Invalid user.")
        return redirect("portfolio:password_reset")

    if request.method == "POST":
        form = CustomSetPasswordForm(user, request.POST)
        if form.is_valid():
            form.save()
            user.reset_password_token = None
            user.reset_password_expires = None
            user.save()
            messages.success(
                request,
                "Password has been reset. You can now login with your new password.",
            )
            return redirect("portfolio:dashboard_login")
        else:
            messages.error(request, "Please correct the error below.")
    else:
        form = CustomSetPasswordForm(user)

    return render(
        request, "Portfolio/dashboard/password_reset_confirm.html", {"form": form}
    )


# ==================== DASHBOARD ANALYTICS VIEWS ====================


@login_required
def dashboard_analytics(request):
    engine = AnalyticsEngine(days=30)

    context = {
        # Overview metrics
        "overview": engine.get_overview_metrics(),
        "engagement": engine.get_engagement_metrics(),
        # Chart data
        "traffic_chart": engine.get_daily_traffic(),
        "device_chart": engine.get_device_breakdown(),
        "geo_chart": engine.get_geographic_distribution(),
        "funnel_chart": engine.get_conversion_funnel(),
        "sources_chart": engine.get_referrer_sources(),
        # Real-time
        "real_time": engine.get_real_time_activity(),
        # Top pages
        "top_pages": engine.get_top_pages(),
        # Time range
        "date_range": {
            "start": engine.start_date.strftime("%Y-%m-%d"),
            "end": engine.end_date.strftime("%Y-%m-%d"),
        },
    }

    return render(request, "Portfolio/dashboard/analytics.html", context)


# ==================== DASHBOARD BLOG VIEWS ====================


@login_required
@editor_required
def dashboard_blogs(request):
    blogs = BlogPost.objects.all().order_by("-created_at")
    paginator = Paginator(blogs, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "Portfolio/dashboard/blogs.html", {"blogs": page_obj})


@login_required
@editor_required
def blog_create(request):
    if request.method == "POST":
        form = BlogPostForm(request.POST, request.FILES)
        if form.is_valid():
            blog = form.save(commit=False)
            blog.author = request.user
            blog.save()
            form.save_m2m()
            messages.success(request, "Blog post created successfully!")
            return redirect("portfolio:dashboard_blogs")
    else:
        form = BlogPostForm()

    categories = Category.objects.all()
    return render(
        request,
        "Portfolio/dashboard/blog_form.html",
        {"form": form, "categories": categories},
    )


@login_required
@editor_required
def blog_edit(request, slug):
    blog = get_object_or_404(BlogPost, slug=slug)

    if request.method == "POST":
        form = BlogPostForm(request.POST, request.FILES, instance=blog)
        if form.is_valid():
            form.save()
            messages.success(request, "Blog post updated successfully!")
            return redirect("portfolio:dashboard_blogs")
    else:
        form = BlogPostForm(instance=blog)

    categories = Category.objects.all()
    return render(
        request,
        "Portfolio/dashboard/blog_form.html",
        {"form": form, "categories": categories, "blog": blog},
    )


@login_required
@admin_required
def blog_delete(request, slug):
    blog = get_object_or_404(BlogPost, slug=slug)
    blog.delete()
    messages.success(request, "Blog post deleted.")
    return redirect("portfolio:dashboard_blogs")


# ==================== DASHBOARD CONVERSION VIEWS ====================


@login_required
def conversions_list(request):
    conversions = Conversion.objects.all().order_by("-created_at")
    paginator = Paginator(conversions, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    stats = {
        "total": conversions.count(),
        "new": conversions.filter(status="new").count(),
        "contacted": conversions.filter(status="contacted").count(),
        "qualified": conversions.filter(status="qualified").count(),
        "converted": conversions.filter(status="converted").count(),
        "lost": conversions.filter(status="lost").count(),
    }

    return render(
        request,
        "Portfolio/dashboard/conversions_list.html",
        {"conversions": page_obj, "stats": stats},
    )


@login_required
def conversion_update(request, pk):
    conversion = get_object_or_404(Conversion, pk=pk)

    if request.method == "POST":
        new_status = request.POST.get("status")
        assigned_to = request.POST.get("assigned_to")

        conversion.status = new_status
        if assigned_to:
            conversion.assigned_to_id = assigned_to
        conversion.save()

        messages.success(request, "Conversion updated!")
        return redirect("portfolio:conversions_list")

    users = User.objects.all()
    return render(
        request,
        "Portfolio/dashboard/conversion_update.html",
        {"conversion": conversion, "users": users},
    )


# ==================== DASHBOARD VISITOR VIEWS ====================


@login_required
def visitors_list(request):
    visitors = Visitor.objects.all().order_by("-last_visit")
    paginator = Paginator(visitors, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    stats = {
        "total": visitors.count(),
        "today": visitors.filter(last_visit__date=timezone.now().date()).count(),
        "this_week": visitors.filter(
            last_visit__gte=timezone.now() - timedelta(days=7)
        ).count(),
        "returning": visitors.filter(visit_count__gt=1).count(),
    }

    return render(
        request,
        "Portfolio/dashboard/visitors_list.html",
        {"visitors": page_obj, "stats": stats},
    )


@login_required
def visitor_detail(request, visitor_ids):
    visitor = get_object_or_404(Visitor, visitor_ids=visitor_ids)
    page_views = PageView.objects.filter(visitor=visitor).order_by("-viewed_at")

    return render(
        request,
        "Portfolio/dashboard/visitor_detail.html",
        {"visitor": visitor, "page_views": page_views},
    )
