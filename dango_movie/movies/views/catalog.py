import random

from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import NotFound
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from movies import clients
from movies.models import Actor, Playlist
from movies.serializers import ActorSerializer, MovieCardSerializer, MovieListSerializer
from movies.services import catalog
from movies.services.movies import search_movies


@extend_schema(responses=dict)
@api_view(["GET"])
def service_status(request):
    """기능별 예시 데이터 사용 여부."""
    flags = clients.demo_flags()
    return Response({"demo": any(flags.values()), **flags})


@extend_schema(responses=list[dict])
@api_view(["GET"])
def genre_list(request):
    return Response([{"id": i, "name": name} for i, name in clients.catalog().GENRES.items()])


def _list_view(key, description):
    @extend_schema(responses=MovieListSerializer, description=description)
    @api_view(["GET"])
    def view(request):
        return Response(catalog.get_list(key))

    return view


new_movies = _list_view("new", "최근 한 달 신작")
short_movies = _list_view("short", "30분 이하 단편 영화")
top_rated_movies = _list_view("top_rated", "평점순")
daily_boxoffice = _list_view("boxoffice", "일간 박스오피스")
new_thriller_movies = _list_view("upcoming:thriller", "공포/미스터리/스릴러/범죄 개봉 예정")
new_fantasy_movies = _list_view("upcoming:fantasy", "판타지/SF 개봉 예정")
new_war_movies = _list_view("upcoming:war", "전쟁/역사 개봉 예정")
new_animation_movies = _list_view("upcoming:animation", "애니메이션/모험 개봉 예정")


def _get_list_or_404(key):
    if key not in catalog.LISTS:
        raise NotFound("없는 목록입니다.")
    return Response(catalog.get_list(key))


@extend_schema(responses=MovieListSerializer)
@api_view(["GET"])
def new_movies_by_genre(request, genre):
    """장르별 개봉 예정 영화."""
    return _get_list_or_404(f"upcoming:{genre}")


@extend_schema(responses=MovieListSerializer)
@api_view(["GET"])
def weather_movies(request, weather):
    """날씨별 추천 영화."""
    return _get_list_or_404(f"weather:{weather.lower()}")


@extend_schema(responses=MovieListSerializer)
@api_view(["GET"])
def daily_weather_movies(request):
    """서울의 현재 날씨와 어울리는 영화."""
    return Response(catalog.today_weather())


@extend_schema(responses=dict)
@api_view(["GET"])
def random_actor_movies(request):
    """무작위 배우의 출연작."""
    actors = catalog.popular_actors()["actors"]
    if not actors:
        raise NotFound("배우 정보가 없습니다.")
    actor = random.choice(actors)
    movies = catalog.actor_movies(actor.actor_id)
    return Response({
        "actor": ActorSerializer(actor, context={"request": request}).data,
        "total_movies": len(movies),
        "movies": movies,
    })


@extend_schema(responses=dict)
@api_view(["GET"])
def random_genre_movies(request):
    """무작위 장르의 인기 영화."""
    genre_id, name = random.choice(list(clients.catalog().GENRES.items()))
    movies = catalog.genre_movies(genre_id)
    return Response({
        "genre": {"id": genre_id, "name": name},
        "total_movies": len(movies),
        "movies": movies,
    })


@extend_schema(responses=dict)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def recommend_movies(request):
    """무작위 플레이리스트 추천. 내가 만든 것은 제외한다."""
    playlist = (
        Playlist.objects.filter(
            Q(creator__isnull=False) | Q(pk__in=catalog.current_playlists()),
            is_active=True,
            movies__isnull=False,
        )
        .exclude(creator=request.user)
        .select_related("creator")
        .order_by("?")
        .first()
    )
    movies = MovieCardSerializer(playlist.ordered_movies(), many=True).data if playlist else []
    return Response({
        "playlist_id": playlist and playlist.pk,
        "playlist_title": playlist.title if playlist else "추천 플레이리스트",
        "playlist_creator": playlist.creator.username if playlist and playlist.creator else "WANTVIE",
        "count": len(movies),
        "movies": movies,
    })


@extend_schema(responses=dict)
@api_view(["GET"])
def movie_detail(request, movie_id):
    """영화 정보, 출연진, 스틸컷."""
    return Response(catalog.detail(movie_id))


@extend_schema(parameters=[OpenApiParameter("query", str)], responses=MovieCardSerializer(many=True))
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def movie_search(request):
    """제목으로 영화 검색."""
    movies = search_movies(request.GET.get("query", "").strip()[:100])
    return Response(MovieCardSerializer(movies, many=True).data)


@extend_schema(parameters=[OpenApiParameter("page", int)], responses=dict)
@api_view(["GET"])
def actors(request):
    """인기 배우."""
    page = request.GET.get("page", "1")
    # TMDB는 500쪽까지만 준다.
    result = catalog.popular_actors(min(max(int(page), 1), 500) if page.isdecimal() else 1)
    del result["ids"]
    result["actors"] = ActorSerializer(result["actors"], many=True, context={"request": request}).data
    return Response(result)


@extend_schema(responses=dict)
@api_view(["GET"])
def actor_movies(request, actor_id):
    """배우의 출연작."""
    actor = get_object_or_404(Actor, actor_id=actor_id)
    return Response({
        "actor": ActorSerializer(actor, context={"request": request}).data,
        "movies": catalog.actor_movies(actor_id),
    })
