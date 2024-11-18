from django.urls import path
from . import views

urlpatterns = [
    path("boxoffice/", views.daily_boxoffice, name="daily_boxoffice"),
    path("boxoffice/<int:movie_rank>/", views.boxoffice_detail, name="movie_detail"),
    path("short/", views.short_movies, name="short_movies"),
    path("recommend/", views.recommend_movies, name="recommend_movies"),
    path("genres/", views.genre_list, name="genre_list"),
    path('genres/<int:genre_id>/movies/', views.movies_by_genre, name='movies_by_genre'),
    path("movie/<int:movie_id>/", views.movie_detail),
    
    path("movies/<int:movie_id>/like/", views.toggle_like, name="toggle_like"),
    path('movies/liked/', views.liked_movies, name='liked_movies'),
]
