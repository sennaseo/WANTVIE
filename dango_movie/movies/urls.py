from django.urls import path
from . import views

urlpatterns = [
    path("boxoffice/", views.daily_boxoffice, name="daily_boxoffice"),
    path("boxoffice/<int:movie_id>/", views.movie_detail, name="movie_detail"),
    path("genres/", views.genre_list, name="genre_list"),
    path("recommend/", views.recommend_movies, name="recommend_movies"),
    path("<int:movie_id>/like/", views.toggle_like, name="toggle_like"),
    path("short/", views.short_movies, name="short_movies"),
]
