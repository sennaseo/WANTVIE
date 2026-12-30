from django.urls import path

from accounts import views

urlpatterns = [
    path("guest/", views.guest_login),
    path("users/<int:user_id>/", views.profile),
    path("users/<int:user_id>/playlists/", views.user_playlists),
    path("follow/<int:user_id>", views.toggle_follow),
    path("followers/<int:user_id>", views.follower_list),
    path("followings/<int:user_id>", views.following_list),
]
