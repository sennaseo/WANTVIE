from datetime import timedelta
from unittest import mock

import requests
from django.test import override_settings
from django.utils import timezone

from movies.models import ListSnapshot, Movie, Playlist
from movies.services import catalog
from mypjt.test_base import ApiTestCase

REAL = override_settings(TMDB_API_KEY="tmdb-secret", KOBIS_API_KEY="k", WEATHER_API_KEY="w", OPENAI_API_KEY="o")


def movie(movie_id, **extra):
    return {
        "id": movie_id, "title": f"영화 {movie_id}", "overview": "줄거리", "poster_path": "/a.jpg",
        "release_date": "2026-12-01", "vote_average": 7.77, **extra,
    }


def response(payload, status=200):
    return mock.Mock(status_code=status, ok=status < 400, json=mock.Mock(return_value=payload))


@REAL
class ListTests(ApiTestCase):
    def reply(self, *movies):
        self.http.side_effect = None
        self.http.return_value = response({"results": list(movies)})

    def fail(self):
        self.http.side_effect = requests.ConnectionError("https://api/?api_key=tmdb-secret")

    def ids(self, url="/api/v1/new_movies/"):
        return [m["id"] for m in self.client.get(url).data["movies"]]

    def test_second_request_uses_saved_list(self):
        self.reply(movie(1), movie(2))
        self.assertEqual(self.ids(), [1, 2])
        self.assertEqual(self.ids(), [1, 2])
        self.assertEqual(self.http.call_count, 1)

    def test_movie_shape(self):
        self.reply(movie(1))
        data = self.client.get("/api/v1/new_movies/").data
        self.assertEqual(data["movies"][0], {
            "id": 1, "title": "영화 1", "poster": "https://image.tmdb.org/t/p/w500/a.jpg",
            "overview": "줄거리", "release_date": "2026-12-01", "vote_average": 7.8,
        })
        self.assertTrue(Playlist.objects.filter(pk=data["playlist_id"]).exists())

    def test_expired_list_is_replaced_and_keeps_likes(self):
        self.reply(movie(1))
        playlist_id = self.client.get("/api/v1/new_movies/").data["playlist_id"]
        Playlist.objects.get(pk=playlist_id).like_users.add(self.user("a"))
        ListSnapshot.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        self.reply(movie(2))
        data = self.client.get("/api/v1/new_movies/").data
        self.assertEqual([m["id"] for m in data["movies"]], [2])
        self.assertEqual((data["playlist_id"], data["like_count"]), (playlist_id, 1))

    def test_failure_returns_previous_list_and_backs_off(self):
        self.reply(movie(1))
        self.ids()
        ListSnapshot.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        self.fail()
        self.assertEqual(self.ids(), [1])
        calls = self.http.call_count
        self.assertEqual(self.ids(), [1])
        self.assertEqual(self.http.call_count, calls)

    def test_failure_without_saved_list_is_502_without_secret(self):
        self.fail()
        with self.assertLogs("movies", "WARNING") as logs:
            result = self.client.get("/api/v1/new_movies/")
        self.assertEqual(result.status_code, 502)
        self.assertNotIn("tmdb-secret", result.content.decode() + "".join(logs.output))
        self.assertFalse(Playlist.objects.exists())

    def test_movie_without_release_date_is_skipped(self):
        self.reply(movie(1, release_date=""), movie(2, release_date=None), movie(3))
        self.assertEqual(self.ids(), [3])

    def test_each_list_keeps_its_own_order(self):
        self.reply(movie(1), movie(2), movie(3))
        self.assertEqual(self.ids(), [1, 2, 3])
        self.reply(movie(3), movie(1), movie(2))
        self.assertEqual(self.ids("/api/v1/new_movies/drama/"), [3, 1, 2])
        self.assertEqual(self.ids(), [1, 2, 3])

    def test_short_movies_with_already_saved_movie(self):
        """예전에는 이미 저장된 영화가 있으면 500 오류가 났다."""
        Movie.objects.create(movie_id=1, title="옛 제목", release_date="2020-01-01")
        self.http.side_effect = [response({"results": [movie(1)]}), response(movie(1, runtime=12))]
        result = self.client.get("/api/v1/short/")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.data["movies"][0]["runtime"], 12)

    def test_boxoffice_tries_original_title_first(self):
        self.http.side_effect = [
            response({"boxOfficeResult": {"dailyBoxOfficeList": [{"rank": "1", "movieNm": "베테랑 2"}]}}),
            response({"results": []}),
            response({"results": [movie(9)]}),
        ]
        movies = self.client.get("/api/v1/boxoffice/").data["movies"]
        self.assertEqual((movies[0]["rank"], movies[0]["id"], movies[0]["title"]), (1, 9, "베테랑 2"))
        self.assertEqual(self.http.call_args_list[1].kwargs["params"]["query"], "베테랑 2")

    def test_boxoffice_skips_other_movie_of_series(self):
        dune = movie(5, title="듄", release_date="2021-10-20")
        entry = {"rank": "1", "movieNm": "듄: 새 외전", "openDt": "2026-12-20"}
        self.http.side_effect = [
            response({"boxOfficeResult": {"dailyBoxOfficeList": [entry]}}),
            response({"results": []}),
            response({"results": [dune, movie(6, title="Dune Tale")]}),
        ]
        self.assertEqual(self.client.get("/api/v1/boxoffice/").data["movies"][0]["id"], 6)
        self.assertEqual(Movie.objects.get(movie_id=6).title, "Dune Tale")

    def test_changing_unrelated_key_keeps_playlist(self):
        self.reply(movie(1))
        before = self.client.get("/api/v1/new_movies/").data["playlist_id"]
        with override_settings(WEATHER_API_KEY="", OPENAI_API_KEY=""):
            self.assertEqual(self.client.get("/api/v1/new_movies/").data["playlist_id"], before)

    def test_search_asks_upstream_first(self):
        Movie.objects.create(movie_id=1, title="스타", release_date="2020-01-01")
        self.login(self.user("a"))
        self.reply(movie(2), movie(3))
        self.assertEqual([m["id"] for m in self.client.get("/api/v1/movies/search/?query=스").data], [2, 3])
        self.fail()
        self.assertEqual([m["id"] for m in self.client.get("/api/v1/movies/search/?query=스").data], [1])

    def test_title_variations(self):
        self.assertEqual(catalog.title_variations("듄: 파트 2")[0], "듄: 파트 2")
        self.assertIn("베테랑 Ⅱ", catalog.title_variations("베테랑 2"))
        self.assertNotIn("Ⅱ0Ⅱ2", catalog.title_variations("2022"))

    def test_unknown_movie_is_404(self):
        self.http.side_effect = None
        self.http.return_value = response({}, status=404)
        self.assertEqual(self.client.get("/api/v1/movies/1/").status_code, 404)

    def test_popular_actors_skips_other_jobs(self):
        actor = {"id": 7, "name": "배우", "known_for_department": "Acting", "profile_path": "/p.jpg"}
        director = {**actor, "id": 8, "known_for_department": "Directing"}
        self.reply(director, actor)
        data = self.client.get("/api/v1/actors/").data
        self.assertEqual([a["id"] for a in data["actors"]], [7])
        self.client.get("/api/v1/actors/")
        self.assertEqual(self.http.call_count, 1)

    def test_today_weather(self):
        self.http.side_effect = [
            response({"weather": [{"main": "Fog"}], "main": {"temp": 3.14}}),
            response({"results": [movie(1)]}),
        ]
        data = self.client.get("/api/v1/daily_weather_movies/").data
        self.assertEqual(data["weather"], {"condition": "mist", "temperature": "3.1°C"})
        self.assertEqual(data["movies"][0]["id"], 1)


class DemoTests(ApiTestCase):
    """키가 하나도 없어도 비로그인으로 모든 공개 주소가 열린다."""

    def test_public_urls(self):
        urls = [
            "genres", "boxoffice", "top_rated_movies", "short", "new_movies", "new_thriller_movies",
            "new_fantasy_movies", "new_war_movies", "new_animation_movies", "daily_weather_movies",
            "random_actor_movies", "random_genre_movies", "actors", "movies/157336",
            "movies/157336/reviews_comments",
            *(f"new_movies/{g}" for g in ("comedy", "romance", "action", "documentary", "music", "drama")),
            *(f"movies/weather/{w}" for w in catalog.WEATHERS),
        ]
        for url in urls:
            with self.subTest(url):
                result = self.client.get(f"/api/v1/{url}/")
                self.assertEqual(result.status_code, 200)
                if "movies" in result.data:
                    self.assertTrue(result.data["movies"])
        self.http.assert_not_called()

    def test_status_reports_demo(self):
        self.assertTrue(self.client.get("/api/v1/status/").data["demo"])
        with REAL:
            self.assertFalse(self.client.get("/api/v1/status/").data["demo"])

    def test_adding_keys_does_not_serve_saved_demo_list(self):
        self.client.get("/api/v1/new_movies/")
        with REAL:
            self.http.side_effect = None
            self.http.return_value = response({"results": [movie(1)]})
            self.assertEqual(len(self.client.get("/api/v1/new_movies/").data["movies"]), 1)

    def test_unknown_names_are_404(self):
        for url in ("new_movies/none", "movies/weather/none", "movies/999999999", "actors/999999"):
            self.assertEqual(self.client.get(f"/api/v1/{url}/").status_code, 404, url)
