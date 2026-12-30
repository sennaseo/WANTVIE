import threading
from datetime import date

from movies.clients import UpstreamError, catalog
from movies.models import Movie

IMAGE_URL = "https://image.tmdb.org/t/p"

# 메인 화면은 목록 20여 개를 동시에 요청한다. SQLite 쓰기가 겹치지 않게 줄을 세운다.
# ponytail: 프로세스 하나 기준의 잠금. 작업 프로세스를 늘리면 PostgreSQL로 옮긴다.
write_lock = threading.RLock()


def image_url(path, size="w500"):
    if not path:
        return None
    # 예시 단편 영화의 포스터는 화면 쪽 public 폴더에 있다.
    return path if path.startswith("/demo/") else f"{IMAGE_URL}/{size}{path}"


def _release_date(item):
    try:
        return date.fromisoformat(item.get("release_date") or "")
    except ValueError:
        return None


def save_movies(items):
    """TMDB 형식의 영화를 저장하고 받은 순서대로 돌려준다. 개봉일이 없으면 제외한다."""
    rows = {}
    for item in items:
        released = _release_date(item)
        if not (item.get("id") and item.get("title") and released):
            continue
        rows.setdefault(
            item["id"],
            Movie(
                movie_id=item["id"],
                title=item["title"][:255],
                overview=item.get("overview") or "",
                poster_path=item.get("poster_path"),
                release_date=released,
                vote_average=round(item.get("vote_average") or 0, 1),
                vote_count=item.get("vote_count") or 0,
            ),
        )
    with write_lock:
        Movie.objects.bulk_create(
            rows.values(),
            update_conflicts=True,
            unique_fields=["movie_id"],
            update_fields=["title", "overview", "poster_path", "release_date", "vote_average", "vote_count"],
        )
    saved = Movie.objects.in_bulk(list(rows), field_name="movie_id")
    return [saved[movie_id] for movie_id in rows]


def movie_card(movie, **extra):
    """모든 화면이 함께 쓰는 영화 항목."""
    return {
        "id": movie.movie_id,
        "title": movie.title,
        "poster": image_url(movie.poster_path),
        "overview": movie.overview or "",
        "release_date": movie.release_date.isoformat(),
        "vote_average": movie.vote_average or 0,
        **extra,
    }


def movie_detail(movie_id):
    data = catalog().movie(movie_id)
    saved = save_movies([data])
    card = movie_card(saved[0]) if saved else {
        "id": data["id"],
        "title": data["title"],
        "poster": image_url(data.get("poster_path")),
        "overview": data.get("overview") or "",
        "release_date": None,
        "vote_average": round(data.get("vote_average") or 0, 1),
    }
    return {
        **card,
        "original_title": data.get("original_title") or data["title"],
        "runtime": data.get("runtime"),
        "genres": [genre["name"] for genre in data.get("genres", [])],
        "stills": [
            image_url(image["file_path"], "w1280")
            for image in data.get("images", {}).get("backdrops", [])[:5]
        ],
        "cast": [
            {
                "name": person["name"],
                "character": person.get("character") or "",
                "profile": image_url(person.get("profile_path"), "w185"),
            }
            for person in data.get("credits", {}).get("cast", [])[:5]
        ],
    }


def search_movies(query):
    """외부에서 찾아 저장한다. 외부 API가 실패하면 저장된 영화에서 찾는다."""
    if not query:
        return list(Movie.objects.order_by("-release_date")[:10])
    try:
        return save_movies(catalog().search(query))[:20]
    except UpstreamError:
        return list(Movie.objects.filter(title__icontains=query).order_by("-vote_average")[:20])
