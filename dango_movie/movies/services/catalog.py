"""영화 목록. 외부에서 받아 저장해 두고, 유효 시간이 지났을 때만 다시 받는다."""
import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, timedelta
from functools import partial

from django.db import transaction
from django.utils import timezone

from movies import clients
from movies.clients import kobis, weather
from movies.models import Actor, ListSnapshot, Playlist
from movies.services.movies import movie_card, movie_detail, save_movies, write_lock

logger = logging.getLogger(__name__)

HOURS_6 = timedelta(hours=6)
MINUTES_30 = timedelta(minutes=30)
RETRY_AFTER = timedelta(minutes=5)


@dataclass(frozen=True)
class MovieList:
    title: str
    playlist_type: str
    # 영화와 추가 값의 묶음. [(TMDB 영화, {"rank": 1}), ...]
    fetch: Callable[[], list[tuple[dict, dict]]]
    ttl: timedelta = HOURS_6
    weather_type: str | None = None
    message: str = ""


def _plain(items):
    return [(item, {}) for item in items]


def _new_releases():
    today = timezone.localdate()
    return _plain(clients.catalog().discover(**{
        "region": "KR",
        "release_date.gte": today - timedelta(days=30),
        "release_date.lte": today,
        "sort_by": "popularity.desc",
    }))


def _upcoming(genres):
    today = timezone.localdate()
    return _plain(clients.catalog().discover(**{
        "region": "KR",
        "release_date.gte": today + timedelta(days=1),
        "release_date.lte": today + timedelta(days=90),
        "with_genres": genres,
        "sort_by": "popularity.desc",
    }))


def _by_genre(genres, limit):
    movies = clients.catalog().discover(**{
        "with_genres": genres,
        "sort_by": "popularity.desc",
        "vote_average.gte": 7,
        "vote_count.gte": 100,
    })
    return _plain(movies[:limit])


def _shorts():
    provider = clients.catalog()
    movies = provider.discover(**{
        "with_runtime.gte": 1,
        "with_runtime.lte": 30,
        "vote_count.gte": 100,
        "sort_by": "vote_average.desc",
    })
    # 목록에는 상영 시간이 없어 한 편씩 확인한다.
    return [(m, {"runtime": provider.movie(m["id"]).get("runtime")}) for m in movies[:10]]


def _top_rated():
    return [(m, {"rank": i}) for i, m in enumerate(clients.catalog().top_rated(), 1)]


ROMAN = {"1": "Ⅰ", "2": "Ⅱ", "3": "Ⅲ", "4": "Ⅳ", "5": "Ⅴ", "6": "Ⅵ", "7": "Ⅶ", "8": "Ⅷ", "9": "Ⅸ", "10": "Ⅹ"}


def title_variations(title):
    """KOBIS와 TMDB의 제목 표기 차이를 맞춘 검색어. 원래 제목이 항상 먼저다."""
    result = []
    for base in (title, title.split(":")[0].strip()):
        result.append(base)
        for number, roman in ROMAN.items():
            if roman in base:
                result.append(base.replace(roman, number))
            if number in base.split():
                result.append(base.replace(number, roman))
    return list(dict.fromkeys(filter(None, result)))


def _find_boxoffice_movie(entry):
    title = entry["movieNm"]
    for query in title_variations(title):
        found = clients.catalog().search(query)
        if ":" in title and ":" not in query:
            # 부제를 뺀 검색은 시리즈의 다른 편이 나올 수 있어 개봉일을 비교한다.
            found = [m for m in found if _is_near(m.get("release_date"), entry.get("openDt"))]
        if found:
            return found[0]
    return None


def _is_near(first, second):
    try:
        return abs(date.fromisoformat(first) - date.fromisoformat(second)) < timedelta(days=365)
    except (TypeError, ValueError):
        return False


def _boxoffice():
    if clients.demo_flags()["boxoffice"]:
        return [(m, {"rank": i}) for i, m in enumerate(clients.catalog().now_playing()[:10], 1)]
    movies = []
    for entry in kobis.daily_boxoffice():
        found = _find_boxoffice_movie(entry)
        if found:
            movies.append((found, {"rank": int(entry["rank"]), "title": entry["movieNm"]}))
    return movies


WEATHERS = {
    "clear": ("35,12", "맑은 날엔 코미디와 모험 영화!"),
    "clouds": ("9648,80", "흐린 날엔 미스터리와 범죄 영화!"),
    "rain": ("10749,18", "비 오는 날엔 로맨스와 드라마!"),
    "snow": ("14,878", "눈 오는 날엔 판타지와 SF 영화!"),
    "drizzle": ("10402,10749", "이슬비에는 음악과 로맨스 영화!"),
    "thunderstorm": ("27,53", "천둥번개가 칠 땐 공포와 스릴러 영화!"),
    "mist": ("9648,27", "안개 낀 날엔 미스터리와 공포 영화!"),
    "dust": ("28,37", "흙먼지 날리는 날엔 액션과 서부 영화!"),
}

UPCOMING = {
    "comedy": ("코미디", "NEW_GENRE", "35"),
    "romance": ("로맨스", "NEW_GENRE", "10749"),
    "action": ("액션", "NEW_GENRE", "28"),
    "documentary": ("다큐멘터리", "NEW_GENRE", "99"),
    "music": ("음악", "NEW_GENRE", "10402"),
    "drama": ("드라마", "NEW_GENRE", "18"),
    "thriller": ("스릴러/공포", "NEW_THRILLER", "27|9648|53|80"),
    "fantasy": ("판타지/SF", "NEW_FANTASY", "14|878"),
    "war": ("전쟁/역사", "NEW_WAR", "10752|36"),
    "animation": ("애니메이션", "NEW_ANIMATION", "16|12"),
}

LISTS = {
    "new": MovieList("신작 영화", "NEW", _new_releases),
    "short": MovieList("점심시간 단편 영화", "SHORT", _shorts),
    "top_rated": MovieList("평점순 영화", "TOP_RATED", _top_rated),
    "boxoffice": MovieList("박스오피스", "BOXOFFICE", _boxoffice),
    **{
        f"weather:{key}": MovieList(
            f"날씨별 추천: {Playlist.WeatherType[key.upper()].label}",
            "WEATHER_DETAIL",
            partial(_by_genre, genres, 8),
            weather_type=key.upper(),
            message=message,
        )
        for key, (genres, message) in WEATHERS.items()
    },
    **{
        f"upcoming:{key}": MovieList(f"{name} 개봉 예정", kind, partial(_upcoming, genres))
        for key, (name, kind, genres) in UPCOMING.items()
    },
}


def snapshot_key(key):
    """예시 목록과 실제 목록을 따로 저장해, 키를 넣으면 바로 실제 목록으로 바뀐다."""
    # 관계없는 키를 바꿨을 때 목록과 좋아요가 새로 시작하지 않도록 쓰는 기능만 본다.
    uses = {"boxoffice": ["catalog", "boxoffice"], "weather_now": ["weather"]}.get(key, ["catalog"])
    flags = clients.demo_flags()
    return f"{','.join(name for name in uses if flags[name])}|{key}"


def current_playlists():
    """지금 화면에 나오는 자동 목록."""
    return Playlist.objects.filter(listsnapshot__key__in=[snapshot_key(key) for key in LISTS])


def _load(key, ttl, build):
    """저장된 값이 유효하면 그대로, 아니면 build()로 새로 만든다.

    외부 API가 실패하면 마지막 값을 쓰고, 그것도 없으면 UpstreamError를 낸다.
    """
    key = snapshot_key(key)
    snapshot = ListSnapshot.objects.filter(key=key).first()
    if snapshot and snapshot.expires_at > timezone.now():
        return snapshot
    try:
        save = build()
    except clients.NotFound:
        raise
    except clients.UpstreamError:
        if snapshot is None:
            raise
        logger.warning("%s: 외부 API 실패로 이전 목록 사용", key)
        # 실패가 이어질 때 요청마다 기다리지 않도록 잠시 뒤에 다시 시도한다.
        ListSnapshot.objects.filter(pk=snapshot.pk).update(expires_at=timezone.now() + RETRY_AFTER)
        return snapshot
    with write_lock, transaction.atomic():
        snapshot, _ = ListSnapshot.objects.get_or_create(key=key, defaults={"expires_at": timezone.now()})
        snapshot.payload = save(snapshot)
        snapshot.expires_at = timezone.now() + ttl
        snapshot.save()
    return snapshot


def _load_value(key, ttl, fetch):
    def build():
        value = fetch()
        return lambda snapshot: value

    return _load(key, ttl, build).payload


def get_list(key):
    spec = LISTS[key]

    def build():
        entries = spec.fetch()

        def save(snapshot):
            extras = {item.get("id"): extra for item, extra in reversed(entries)}
            movies = save_movies([item for item, _ in entries])
            if snapshot.playlist is None:
                snapshot.playlist = Playlist.objects.create(
                    title=spec.title, playlist_type=spec.playlist_type, weather_type=spec.weather_type
                )
            snapshot.playlist.movies.set(movies)
            return [movie_card(movie, **extras[movie.movie_id]) for movie in movies]

        return save

    snapshot = _load(key, spec.ttl, build)
    return {
        "playlist_id": snapshot.playlist_id,
        "title": spec.title,
        "message": spec.message,
        "like_count": snapshot.playlist.like_users.count(),
        "movies": snapshot.payload,
    }


def today_weather():
    now = _load_value("weather_now", MINUTES_30, weather.current)
    return {"weather": now, **get_list(f"weather:{now['condition']}")}


def genre_movies(genre_id):
    def fetch():
        return [movie_card(m) for m in save_movies([item for item, _ in _by_genre(genre_id, 10)])]

    return _load_value(f"genre:{genre_id}", HOURS_6, fetch)


def detail(movie_id):
    # ponytail: 영화마다 한 줄씩 쌓인다. 수만 편을 넘으면 만료된 줄을 지우는 작업을 추가한다.
    return _load_value(f"movie:{movie_id}", HOURS_6, lambda: movie_detail(movie_id))


def popular_actors(page=1):
    def fetch():
        return _save_actors(page)

    data = _load_value(f"actors:{page}", HOURS_6, fetch)
    actors = Actor.objects.in_bulk(data["ids"], field_name="actor_id")
    return {**data, "actors": [actors[i] for i in data["ids"] if i in actors]}


def _save_actors(page):
    data = clients.catalog().popular_people(page)
    people = {p["id"]: p for p in data["results"]}
    with write_lock:
        Actor.objects.bulk_create(
            [
                Actor(actor_id=p["id"], name=p["name"], profile_path=p.get("profile_path"))
                for p in people.values()
            ],
            update_conflicts=True,
            unique_fields=["actor_id"],
            update_fields=["name", "profile_path"],
        )
    return {
        "ids": list(people),
        "page": data.get("page", 1),
        "total_pages": data.get("total_pages", 1),
    }


def actor_movies(actor_id):
    """최근 개봉한 출연작부터."""
    def fetch():
        credits = {m["id"]: m for m in clients.catalog().person_movies(actor_id)}
        movies = save_movies(credits.values())
        movies.sort(key=lambda m: m.release_date, reverse=True)
        return [movie_card(m, character=credits[m.movie_id].get("character") or "") for m in movies]

    return _load_value(f"actor:{actor_id}", HOURS_6, fetch)

