from django.urls import path
from . import views

urlpatterns = [
    # 장르
    path("genres/", views.genre_list, name="genre_list"),

    # 플레이 리스트
    path("random_actor_movies/", views.random_actor_movies, name="random_actor_movies"),
    path("random_genre_movies/", views.random_genre_movies, name="random_genre_movies"),
    path("recommend/", views.recommend_movies, name="recommend_movies"),
    path("boxoffice/", views.daily_boxoffice, name="daily_boxoffice"),
    path("short/", views.short_movies, name="short_movies"),
    path("top_rated_movies/", views.top_rated_movies, name="top_rated_movies"),

    # 신작, 개봉 예정 영화 리스트
    path("new_movies/", views.new_movies, name="new_movies"),
    # 단일 장르
    path("new_movies/<str:genre>/", views.new_movies_by_genre, name='new_movies_by_genre'),
    # 여러 장르
    path("new_thriller_movies/", views.new_thriller_movies, name="new_thriller_movies"),
    path("new_fantasy_movies/", views.new_fantasy_movies, name="new_fantasy_movies"),
    path("new_war_movies/", views.new_war_movies, name="new_war_movies"),
    path("new_animation_movies/", views.new_animation_movies, name="new_animation_movies"),

    # 날씨 플레이 리스트
    path("movies/weather/<str:weather>/",views.weather_movies, name="weather_movies"),
    path("daily_weather_movies/", views.daily_weather_movies, name="daily_weather_movies"),

    # 배우 리스트, 좋아요
    path("actors/", views.actors, name="actors"),
    path("actors/<int:actor_id>/", views.actor_movies, name="actor_movies"),
    path("actors/<int:actor_id>/like/", views.toggle_like_actor, name="toggle_like_actor"),
    path('actors/liked/', views.liked_actors, name='liked_actors'),



    # 플레이 리스트 좋아요
    path("playlists/<int:playlist_id>/like/", views.toggle_like_playlist, name="toggle_like_playlist"),
     path("playlists/liked/", views.liked_playlists, name='liked_playlists'),

    # 영화 상세 페이지, 좋아요
    path("movies/<int:movie_id>/", views.movie_detail, name="movie_detail"),
    path("movies/<int:movie_id>/like/", views.toggle_like_movie, name="toggle_like_movie"),
    path('movies/liked/', views.liked_movies, name='liked_movies'),

    # 리뷰 생성, 수정, 삭제
    path('movies/<int:movie_id>/create_review/', views.create_review, name='create_review'),
    path('reviews/<int:review_id>/', views.review_update_delete, name='review_update_delete'),

    # 댓글  생성, 수정, 삭제
    path('reviews/<int:review_id>/create_comment/', views.create_comment, name='create_comment'),
    path('comments/<int:comment_id>/', views.comment_update_delete, name='comment_update_delete'),

    # 리뷰와 댓글 조회

    path('movies/<int:movie_id>/generate_review_summary_api/', views.generate_review_summary_api, name='generate_review_summary_api'),
    path('movies/<int:movie_id>/reviews_comments/', views.movie_reviews_with_comments, name='movie_reviews_with_comments'),
    path('user/<int:user_id>/reviews_comments/', views.user_reviews_with_comments, name='user_reviews_with_comments'),

    # 팔로잉/팔로우
    path('follow/<int:user_id>',views.toggle_follow),
    path('followers/<int:user_id>',views.follower_list),
    path('followings/<int:user_id>',views.following_list),

    # 커스텀 플레이 리스트
    # 영화 검색 예시
    # GET /movies/search/?query=인터스텔라  # 제목/개요에서 '인터스텔라' 검색
    path('movies/search/', views.movie_search, name='movie_search'),
    path('custom_playlists/', views.playlist_list_or_create, name='playlist_list_or_create'),
    path('custom_playlists/<int:playlist_id>/', views.playlist_detail, name='playlist_detail'),
]
