from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    preferred_genres = models.ManyToManyField(
        "movies.Genre", related_name="preferred_users"
    )
    preferred_movies = models.ManyToManyField(
        "movies.Movie", related_name="preferred_users"
    )
    followings = models.ManyToManyField(
        'self',
        symmetrical=False,
        related_name='followers',
        blank=True
    )
    # 둘러보기용 임시 계정. 하루가 지나면 지운다.
    is_guest = models.BooleanField(default=False)
