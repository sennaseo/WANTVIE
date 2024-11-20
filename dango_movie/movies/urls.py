from django.urls import path
from . import views

urlpatterns = [
    # 박스오피스(DB저장)
    path("boxoffice/", views.daily_boxoffice, name="daily_boxoffice"),
    path("boxoffice/<int:movie_id>/", views.boxoffice_detail, name="movie_detail"),

    # 플레이 리스트
    path("short/", views.short_movies, name="short_movies"),

    path("recommend/", views.recommend_movies, name="recommend_movies"),

    path("new_movies/", views.new_movies, name="new_movies"),
    path("movies/<int:movie_id>/", views.movie_detail),

    # 날씨 플레이 리스트
    path("daily_weather_movies/", views.daily_weather_movies, name="daily_weather_movies"),
    path("clear_weather_movies/", views.clear_weather_movies, name="clear_weather_movies"),
    path("clouds_weather_movies/", views.clouds_weather_movies, name="clouds_weather_movies"),
    path("rain_weather_movies/", views.rain_weather_movies, name="rain_weather_movies"),
    path("snow_weather_movies/", views.snow_weather_movies, name="snow_weather_movies"),
    path("drizzle_weather_movies/", views.drizzle_weather_movies, name="drizzle_weather_movies"),
    path("thunderstorm_weather_movies/", views.thunderstorm_weather_movies, name="thunderstorm_weather_movies"),


    # 좋아요
    path("movies/<int:movie_id>/like/", views.toggle_like, name="toggle_like"),
    path('movies/liked/', views.liked_movies, name='liked_movies'),

    # 장르
    path("genres/", views.genre_list, name="genre_list"),
    path('genres/<int:genre_id>/movies/', views.movies_by_genre, name='movies_by_genre'),

    # 리뷰 생성, 수정, 삭제
    path('movies/<int:movie_id>/create_review/', views.create_review, name='create_review'),
    path('reviews/<int:review_id>/', views.review_update_delete, name='review_update_delete'),

    # 댓글  생성, 수정, 삭제
    path('reviews/<int:review_id>/create_comment/', views.create_comment, name='create_comment'),
    path('comments/<int:comment_id>/', views.comment_update_delete, name='comment_update_delete'),

    # 리뷰와 댓글 조회
    path('movies/<int:movie_id>/reviews_comments/', views.movie_reviews_with_comments, name='movie_reviews_with_comments'),
    path('user/reviews_comments/', views.user_reviews_with_comments, name='user_reviews_with_comments'),

]
