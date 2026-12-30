from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from movies.models import Actor, Movie, Playlist
from movies.serializers import ActorSerializer, LikeSerializer, MovieCardSerializer, PlaylistSerializer


def _toggle(target, user):
    is_liked = not target.like_users.filter(pk=user.pk).exists()
    if is_liked:
        target.like_users.add(user)
    else:
        target.like_users.remove(user)
    return Response({"is_liked": is_liked, "like_count": target.like_users.count()})


@extend_schema(request=None, responses=LikeSerializer)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def toggle_like_movie(request, movie_id):
    return _toggle(get_object_or_404(Movie, movie_id=movie_id), request.user)


@extend_schema(request=None, responses=LikeSerializer)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def toggle_like_actor(request, actor_id):
    return _toggle(get_object_or_404(Actor, actor_id=actor_id), request.user)


@extend_schema(request=None, responses=LikeSerializer)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def toggle_like_playlist(request, playlist_id):
    return _toggle(get_object_or_404(Playlist, pk=playlist_id, is_active=True), request.user)


@extend_schema(responses=dict)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def liked_movies(request):
    movies = MovieCardSerializer(request.user.like_movies.all(), many=True).data
    return Response({"count": len(movies), "movies": movies})


@extend_schema(responses=dict)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def liked_actors(request):
    actors = ActorSerializer(request.user.liked_actors.all(), many=True, context={"request": request}).data
    return Response({"count": len(actors), "actors": actors})


@extend_schema(responses=dict)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def liked_playlists(request):
    liked = request.user.liked_playlists.filter(is_active=True).select_related("creator")
    playlists = PlaylistSerializer(liked, many=True).data
    return Response({"count": len(playlists), "playlists": playlists})
