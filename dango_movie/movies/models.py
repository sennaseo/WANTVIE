from django.db import models
from django.conf import settings


class Genre(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Movie(models.Model):
    movie_id = models.IntegerField(unique=True)
    title = models.CharField(max_length=100)
    overview = models.TextField(null=True, blank=True)
    poster_path = models.TextField(null=True, blank=True)
    release_date = models.DateField()
    vote_average = models.FloatField(null=True)
    like_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="like_movies"
    )
    genres = models.ManyToManyField(Genre)

    def __str__(self):
        return self.title
    
class Actor(models.Model):
    actor_id = models.IntegerField(unique=True)
    name = models.CharField(max_length=200)
    profile_path = models.CharField(max_length=200, null=True, blank=True)
    like_users = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_actors', blank=True)

    def __str__(self):
        return self.name



class Review(models.Model):
    title = models.CharField(max_length=100, default="")
    content = models.TextField()
    rank = models.IntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )

    class Meta:
        unique_together = ('movie', 'user')

    def __str__(self):
        return f"{self.user.username}'s review for {self.movie.title}"


class Comment(models.Model):
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name='review_comments'
    )

    class Meta:
        ordering = ['-created_at']  # 최신 댓글이 먼저 보이도록 정렬