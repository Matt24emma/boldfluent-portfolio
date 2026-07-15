# Portfolio/models.py

from django.db import models
import uuid
import secrets

from django.utils import timezone
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from ckeditor_uploader.fields import RichTextUploadingField


class User(AbstractUser):
    """Custom User model with additional fields"""

    USER_TYPES = [
        ("admin", "Administrator"),
        ("editor", "Editor"),
        ("viewer", "Viewer"),
    ]

    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPES,
        default="viewer",
    )

    email_verified = models.BooleanField(default=False)
    email_verification_token = models.CharField(max_length=100, blank=True)

    reset_password_token = models.CharField(max_length=100, blank=True)
    reset_password_expires = models.DateTimeField(null=True, blank=True)

    google_id = models.CharField(max_length=100, blank=True, null=True)
    github_id = models.CharField(max_length=100, blank=True, null=True)

    avatar = models.URLField(blank=True)

    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def generate_email_verification_token(self):
        token = secrets.token_urlsafe(32)
        self.email_verification_token = token
        self.save()
        return token

    def send_verification_email(self):
        token = self.generate_email_verification_token()
        verification_url = f"/auth/verify-email/{token}/"

        # Email sending logic can be added here

    def __str__(self):
        return self.email


class Conversion(models.Model):
    fullname = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    company = models.CharField(max_length=100)

    website = models.URLField()

    project_goal = models.CharField(max_length=500)

    budget = models.IntegerField()

    project_timeline = models.CharField(max_length=100)

    project_description = models.CharField(max_length=1000)

    status = models.CharField(
        max_length=50,
        choices=[
            ("new", "New"),
            ("contacted", "Contacted"),
            ("qualified", "Qualified"),
            ("lost", "Lost"),
            ("converted", "Converted"),
        ],
        default="new",
    )

    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.fullname} - {self.company}"


class Visitor(models.Model):
    visitor_ids = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
    )

    visitor_id = models.CharField(max_length=100)

    ip_address = models.GenericIPAddressField(null=True, blank=True)

    user_agent = models.TextField(blank=True, null=True)

    first_visit = models.DateField(auto_now_add=True)

    last_visit = models.DateTimeField(auto_now=True)

    visit_count = models.IntegerField(default=1)

    browser = models.CharField(max_length=50, blank=True)

    operating_system = models.CharField(max_length=50, blank=True)

    current_page = models.URLField(blank=True)

    page_title = models.CharField(max_length=255, blank=True)

    referrer = models.URLField(blank=True)

    country = models.CharField(max_length=100, blank=True)

    city = models.CharField(max_length=100, blank=True)

    utm_source = models.CharField(max_length=100, blank=True)

    utm_medium = models.CharField(max_length=100, blank=True)

    utm_campaign = models.CharField(max_length=100, blank=True)

    device_type = models.CharField(
        max_length=20,
        choices=[
            ("desktop", "Desktop"),
            ("mobile", "Mobile"),
            ("tablet", "Tablet"),
        ],
        default="desktop",
    )

    # Session tracking
    session_duration = models.IntegerField(default=0)

    pages_per_session = models.IntegerField(default=0)

    bounce = models.BooleanField(default=False)

    def __str__(self):
        return f"Visitor {self.visitor_id} - {self.country}"


class PageView(models.Model):
    """Track individual page views for heatmaps and behavior analysis"""

    visitor = models.ForeignKey(
        Visitor,
        on_delete=models.CASCADE,
        related_name="page_views",
    )

    page_url = models.URLField()

    page_title = models.CharField(max_length=255)

    time_spent = models.IntegerField(default=0)

    scroll_depth = models.IntegerField(default=0)

    clicked_element = models.CharField(max_length=255, blank=True)

    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-viewed_at"]

    def __str__(self):
        return f"{self.visitor.visitor_id} - {self.page_url}"


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    slug = models.SlugField(unique=True)

    description = models.TextField(blank=True)

    post_count = models.IntegerField(default=0)

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name


class BlogPost(models.Model):
    title = models.CharField(max_length=200)

    slug = models.SlugField(unique=True)

    excerpt = models.TextField(
        max_length=300,
        help_text="Short summary for blog listing",
    )

    content = RichTextUploadingField(config_name="default")

    featured_image = models.ImageField(
        upload_to="blog/featured/",
        blank=True,
        null=True,
    )

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="posts",
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name="posts",
    )

    tags = models.ManyToManyField(
        Tag,
        blank=True,
        related_name="posts",
    )

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("published", "Published"),
        ("scheduled", "Scheduled"),
    ]

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    published_at = models.DateTimeField(null=True, blank=True)

    scheduled_at = models.DateTimeField(null=True, blank=True)

    meta_title = models.CharField(max_length=60, blank=True)

    meta_description = models.CharField(max_length=160, blank=True)

    focus_keyword = models.CharField(max_length=100, blank=True)

    readability_score = models.IntegerField(default=0)

    seo_score = models.IntegerField(default=0)

    view_count = models.IntegerField(default=0)

    download_count = models.IntegerField(default=0)

    like_count = models.IntegerField(default=0)

    comment_count = models.IntegerField(default=0)

    pdf_file = models.FileField(
        upload_to="blog/pdfs/",
        blank=True,
        null=True,
    )

    class Meta:
        ordering = ["-published_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if self.status == "published" and not self.published_at:
            self.published_at = timezone.now()

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse

        return reverse("blog_detail", args=[self.slug])


class ConversionMetric(models.Model):
    """Track conversion funnels and goals"""

    visitor = models.ForeignKey(
        Visitor,
        on_delete=models.CASCADE,
    )

    conversion_type = models.CharField(max_length=100)

    value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.conversion_type} - {self.visitor.visitor_id}"
