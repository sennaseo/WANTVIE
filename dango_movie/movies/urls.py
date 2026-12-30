from django.urls import path

from movies.views import catalog, likes, playlists, reviews

urlpatterns = [
    path("status/", catalog.service_status),
    path("genres/", catalog.genre_list),

    # 자동 목록
    path("boxoffice/", catalog.daily_boxoffice),
    path("top_rated_movies/", catalog.top_rated_movies),
    path("short/", catalog.short_movies),
    path("new_movies/", catalog.new_movies),
    path("new_movies/<str:genre>/", catalog.new_movies_by_genre),
    path("new_thriller_movies/", catalog.new_thriller_movies),
    path("new_fantasy_movies/", catalog.new_fantasy_movies),
    path("new_war_movies/", catalog.new_war_movies),
    path("new_animation_movies/", catalog.new_animation_movies),
    path("daily_weather_movies/", catalog.daily_weather_movies),
    path("movies/weather/<str:weather>/", catalog.weather_movies),

    # 추천
    path("recommend/", catalog.recommend_movies),
    path("random_actor_movies/", catalog.random_actor_movies),
    path("random_genre_movies/", catalog.random_genre_movies),

    # 배우
    path("actors/", catalog.actors),
    path("actors/liked/", likes.liked_actors),
    path("actors/<int:actor_id>/", catalog.actor_movies),
    path("actors/<int:actor_id>/like/", likes.toggle_like_actor),

    # 영화
    path("movies/search/", catalog.movie_search),
    path("movies/liked/", likes.liked_movies),
    path("movies/<int:movie_id>/", catalog.movie_detail),
    path("movies/<int:movie_id>/like/", likes.toggle_like_movie),

    # 리뷰, 댓글, AI 요약
    path("movies/<int:movie_id>/reviews_comments/", reviews.movie_reviews),
    path("movies/<int:movie_id>/create_review/", reviews.create_review),
    path("movies/<int:movie_id>/generate_review_summary_api/", reviews.ReviewSummaryView.as_view()),
    path("reviews/<int:pk>/", reviews.ReviewDetail.as_view()),
    path("reviews/<int:review_id>/create_comment/", reviews.create_comment),
    path("comments/<int:pk>/", reviews.CommentDetail.as_view()),
    path("user/reviews_comments/", reviews.my_reviews),

    # 플레이리스트
    path("playlists/liked/", likes.liked_playlists),
    path("playlists/<int:playlist_id>/like/", likes.toggle_like_playlist),
    path("custom_playlists/", playlists.PlaylistListCreate.as_view()),
    path("custom_playlists/<int:pk>/", playlists.PlaylistDetail.as_view()),
]
