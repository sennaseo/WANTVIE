from django.conf import settings

from .http import NotFound, UpstreamError, get_json

BASE_URL = "https://api.themoviedb.org/3"

GENRES = {
    28: "액션", 12: "모험", 16: "애니메이션", 35: "코미디", 80: "범죄",
    99: "다큐멘터리", 18: "드라마", 10751: "가족", 14: "판타지", 36: "역사",
    27: "공포", 10402: "음악", 9648: "미스터리", 10749: "로맨스", 878: "SF",
    10770: "TV 영화", 53: "스릴러", 10752: "전쟁", 37: "서부",
}


def _get(path, **params):
    try:
        return get_json(
            f"{BASE_URL}/{path}",
            {"api_key": settings.TMDB_API_KEY, "language": "ko-KR", **params},
        )
    except UpstreamError as error:
        if error.status == 404:
            raise NotFound(path) from None
        raise


def discover(**params):
    return _get("discover/movie", **params).get("results", [])


def top_rated():
    # 투표가 적은 영화가 1위가 되지 않도록 최소 투표 수를 둔다.
    return discover(**{"sort_by": "vote_average.desc", "vote_count.gte": 1000})


def now_playing():
    return _get("movie/now_playing", region="KR").get("results", [])


def search(query):
    return _get("search/movie", query=query).get("results", [])


def movie(movie_id):
    """출연진과 스틸컷까지 한 번에 가져온다."""
    return _get(
        f"movie/{movie_id}",
        append_to_response="credits,images",
        include_image_language="null",
    )


def popular_people(page=1):
    data = _get("person/popular", page=page)
    return {
        **data,
        "results": [
            person for person in data.get("results", [])
            if person.get("known_for_department") == "Acting" and person.get("profile_path")
        ],
    }


def person_movies(person_id):
    return _get(f"person/{person_id}/movie_credits").get("cast", [])
