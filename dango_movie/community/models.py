from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Post(models.Model):
    """게시글 공통 항목."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="%(class)ss")
    movie_title = models.CharField(max_length=100)
    theater = models.CharField(max_length=100)
    content = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        return f"{self.movie_title} ({self.theater})"


class TheaterReview(Post):
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])


class TicketPost(Post):
    class Category(models.TextChoices):
        EXCHANGE = "exchange", "교환"
        TRANSFER = "transfer", "양도"
        CANCEL = "cancel", "취소매칭"

    category = models.CharField(max_length=10, choices=Category.choices)
    showing_at = models.DateTimeField()
    seats = models.CharField(max_length=50)
    price = models.PositiveIntegerField()
    is_completed = models.BooleanField(default=False)


class TicketComment(models.Model):
    """전화번호를 공개하지 않고 댓글로 연락한다."""

    ticket = models.ForeignKey(TicketPost, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ticket_comments")
    content = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "pk"]

    def __str__(self):
        return self.content[:30]
