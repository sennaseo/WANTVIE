from django.db import models
from django.conf import settings


class Genre(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Playlist(models.Model):
    PLAYLIST_TYPES = [
        ("GENRE", "장르별"),
        ("SHORT", "단편영화"),
        ("NEW", "신작"),
        ("NEW_GENRE", "장르별 신작"),
        ("NEW_THRILLER", "공포/미스터리/스릴러/범죄 신작"),
        ("NEW_FANTASY", "판타지/SF 신작"),
        ("NEW_WAR", "전쟁/역사 신작"),
        ("NEW_ANIMATION", "애니메이션/모험 신작"),
        ("WEATHER", "날씨별"),
        ("WEATHER_DETAIL", "상세 날씨별"),
    ]

    WEATHER_TYPES = [
        ("CLEAR", "맑음"),
        ("CLOUDS", "흐림"),
        ("RAIN", "비"),
        ("SNOW", "눈"),
        ("DRIZZLE", "이슬비"),
        ("THUNDERSTORM", "천둥번개"),
        ("MIST", "안개"),
        ("DUST", "미세먼지"),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    playlist_type = models.CharField(max_length=20, choices=PLAYLIST_TYPES)
    weather_type = models.CharField(
        max_length=20, choices=WEATHER_TYPES, null=True, blank=True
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


class Movie(models.Model):
    movie_id = models.IntegerField(unique=True)
    title = models.CharField(max_length=100)
    overview = models.TextField(null=True, blank=True)
    poster_path = models.TextField(null=True, blank=True)
    release_date = models.DateField()
    vote_average = models.FloatField(null=True)
    vote_count = models.IntegerField(default=0)  # 이 필드 추가
    runtime = models.IntegerField(null=True, blank=True)
    playlist_order = models.IntegerField(default=0)
    like_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="like_movies"
    )
    genres = models.ManyToManyField(Genre)
    playlists = models.ManyToManyField(Playlist, related_name="movies")

    class Meta:
        ordering = ["playlist_order"]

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
    tmdb_id = models.CharField(
        max_length=20, db_index=True, default="0"
    )  # default 값 추가
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("movie", "user")

    def __str__(self):
        return f"{self.user.username}'s review for {self.movie.title}"

    def save(self, *args, **kwargs):
        if hasattr(self.movie, "movie_id"):
            self.tmdb_id = self.movie.movie_id
        super().save(*args, **kwargs)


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
        ordering = ["-created_at"]  # 최신 댓글이 먼저 보이도록 정렬
