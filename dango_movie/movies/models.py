from django.db import models
from django.conf import settings
# Create your models here.
class Genre(models.Model):
    pass

class Tag(models.Model):
    pass

class Movie(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)