from django.db import models
from django.conf import settings


class Genre(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Playlist(models.Model):
    """좋아요를 누를 수 있는 영화 묶음. 자동 목록과 사용자가 만든 목록을 함께 담는다."""

    class Kind(models.TextChoices):
        CUSTOM = "CUSTOM", "사용자"
        BOXOFFICE = "BOXOFFICE", "박스오피스"
        TOP_RATED = "TOP_RATED", "평점순"
        SHORT = "SHORT", "단편영화"
        NEW = "NEW", "신작"
        NEW_GENRE = "NEW_GENRE", "장르별 신작"
        NEW_THRILLER = "NEW_THRILLER", "공포/미스터리/스릴러/범죄 신작"
        NEW_FANTASY = "NEW_FANTASY", "판타지/SF 신작"
        NEW_WAR = "NEW_WAR", "전쟁/역사 신작"
        NEW_ANIMATION = "NEW_ANIMATION", "애니메이션/모험 신작"
        WEATHER_DETAIL = "WEATHER_DETAIL", "날씨별"

    class WeatherType(models.TextChoices):
        CLEAR = "CLEAR", "맑음"
        CLOUDS = "CLOUDS", "흐림"
        RAIN = "RAIN", "비"
        SNOW = "SNOW", "눈"
        DRIZZLE = "DRIZZLE", "이슬비"
        THUNDERSTORM = "THUNDERSTORM", "천둥번개"
        MIST = "MIST", "안개"
        DUST = "DUST", "미세먼지"

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    playlist_type = models.CharField(max_length=20, choices=Kind.choices)
    weather_type = models.CharField(
        max_length=20, choices=WeatherType.choices, null=True, blank=True
    )
    genre = models.ForeignKey(Genre, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_playlists",
    )
    like_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="liked_playlists", blank=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.get_playlist_type_display()})"

    def ordered_movies(self):
        """담은 순서대로."""
        links = Movie.playlists.through.objects.filter(playlist=self).select_related("movie")
        return [link.movie for link in links.order_by("pk")]


class Movie(models.Model):
    movie_id = models.IntegerField(unique=True)
    title = models.CharField(max_length=255)
    overview = models.TextField(null=True, blank=True)
    poster_path = models.TextField(null=True, blank=True)
    release_date = models.DateField()
    vote_average = models.FloatField(null=True)
    vote_count = models.IntegerField(default=0)
    runtime = models.IntegerField(null=True, blank=True)
    like_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="like_movies"
    )
    genres = models.ManyToManyField(Genre)
    playlists = models.ManyToManyField(Playlist, related_name="movies")

    def __str__(self):
        return self.title


class Actor(models.Model):
    actor_id = models.IntegerField(unique=True)
    name = models.CharField(max_length=200)
    profile_path = models.CharField(max_length=200, null=True, blank=True)
    like_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="liked_actors", blank=True
    )

    def __str__(self):
        return self.name


class Review(models.Model):
    title = models.CharField(max_length=100, default="")
    content = models.TextField()
    rank = models.IntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("movie", "user")

    def __str__(self):
        return f"{self.user.username}'s review for {self.movie.title}"


class Comment(models.Model):
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    review = models.ForeignKey(
        Review, on_delete=models.CASCADE, related_name="comments"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="review_comments",
    )

    class Meta:
        ordering = ["-created_at"]


class ListSnapshot(models.Model):
    """외부 API에서 받은 결과. 유효 시간 안에는 외부를 다시 부르지 않는다."""

    key = models.CharField(max_length=100, unique=True)
    payload = models.JSONField(default=list)
    playlist = models.OneToOneField(Playlist, on_delete=models.SET_NULL, null=True, blank=True)
    expires_at = models.DateTimeField()

    def __str__(self):
        return self.key


class ReviewSummary(models.Model):
    """영화별 AI 리뷰 요약. fingerprint가 같으면 리뷰가 그대로라는 뜻이다."""

    movie = models.OneToOneField(Movie, on_delete=models.CASCADE, related_name="review_summary")
    content = models.TextField()
    review_count = models.PositiveIntegerField()
    fingerprint = models.CharField(max_length=64)
    is_demo = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.movie.title} 리뷰 요약"
