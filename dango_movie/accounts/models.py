# accounts/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    preferred_genres = models.ManyToManyField(
        "movies.Genre", related_name="preferred_users"
    )
    preferred_movies = models.ManyToManyField(
        "movies.Movie", related_name="preferred_users"
    )
