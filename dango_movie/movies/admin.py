from django.contrib import admin

from movies.models import Actor, Comment, ListSnapshot, Movie, Playlist, Review, ReviewSummary

admin.site.register([Movie, Actor, Playlist, Review, Comment, ReviewSummary, ListSnapshot])
