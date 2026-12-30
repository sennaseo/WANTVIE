"""TMDB 키가 없을 때 쓰는 예시 데이터. tmdb.py와 같은 함수를 제공한다."""
import json
from functools import lru_cache
from pathlib import Path

from . import tmdb
from .http import NotFound

DATA = Path(__file__).resolve().parent.parent / "demo_data" / "movies.json"


@lru_cache(maxsize=1)
def _movies():
    return json.loads(DATA.read_text(encoding="utf-8"))


def _person_id(name):
    names = sorted({c["name"] for m in _movies() for c in m["credits"]["cast"]})
    # 실제 TMDB 배우 번호와 겹치지 않는 범위를 쓴다.
    return 900_000_001 + names.index(name)


# 영화가 4편 이상 있는 장르만 고른다.
GENRES = {
    genre_id: name
    for genre_id, name in tmdb.GENRES.items()
    if sum(genre_id in m["genre_ids"] for m in _movies()) >= 4
}


def discover(**params):
    movies = _movies()
    if max_runtime := params.get("with_runtime.lte"):
        return [m for m in movies if m["runtime"] <= max_runtime]
    movies = [m for m in movies if m["runtime"] > 30]
    if genres := params.get("with_genres"):
        wanted = {int(g) for g in str(genres).replace("|", ",").split(",")}
        movies = [m for m in movies if wanted & set(m["genre_ids"])]
        # 조건에 많이 맞는 영화부터, 같으면 첫 번째 장르가 맞는 영화부터
        movies.sort(key=lambda m: (-len(wanted & set(m["genre_ids"])), m["genre_ids"][0] not in wanted))
        return movies[:20]
    return sorted(movies, key=lambda m: m["release_date"], reverse=True)[:20]


def top_rated():
    movies = [m for m in _movies() if m["runtime"] > 30]
    return sorted(movies, key=lambda m: m["vote_average"], reverse=True)[:20]


def now_playing():
    return discover()


def search(query):
    query = query.lower().replace(" ", "")
    return [
        m for m in _movies()
        if query in m["title"].lower().replace(" ", "")
        or query in m["original_title"].lower().replace(" ", "")
    ]


def movie(movie_id):
    for item in _movies():
        if item["id"] == int(movie_id):
            return item
    raise NotFound("예시 데이터에 없는 영화")


def popular_people(page=1):
    names = {}
    for item in _movies():
        for person in item["credits"]["cast"]:
            names[person["name"]] = names.get(person["name"], 0) + 1
    people = [
        {"id": _person_id(name), "name": name, "profile_path": None}
        for name, count in names.items()
        if count >= 2
    ]
    return {"results": people, "page": 1, "total_pages": 1}


def person_movies(person_id):
    return [
        {**m, "character": c["character"]}
        for m in _movies()
        for c in m["credits"]["cast"]
        if _person_id(c["name"]) == int(person_id)
    ]
