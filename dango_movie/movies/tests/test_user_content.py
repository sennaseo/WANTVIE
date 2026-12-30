from unittest import mock

from django.test import override_settings

from movies.clients import UpstreamError
from movies.models import Movie, Playlist, Review
from movies.serializers import ReviewSerializer
from mypjt.test_base import ApiTestCase

SUMMARY_URL = "/api/v1/movies/1/generate_review_summary_api/"


class UserContentTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.kim, self.lee = self.user("kim"), self.user("lee")
        self.movie = Movie.objects.create(movie_id=1, title="영화", release_date="2026-01-01", poster_path="/a.jpg")

    def review(self, user, rank=3, content="좋아요"):
        return Review.objects.create(movie=self.movie, user=user, rank=rank, content=content)

    def test_review_keeps_given_rank_and_is_unique(self):
        self.login(self.kim)
        url = "/api/v1/movies/1/create_review/"
        created = self.client.post(url, {"rank": 2, "content": "아쉬워요"})
        self.assertEqual((created.status_code, created.data["rank"]), (201, 2))
        self.assertEqual(self.client.post(url, {"rank": 5, "content": "또"}).status_code, 400)
        self.assertEqual(self.client.post(url, {"content": "별점 없음"}).status_code, 400)

    def test_only_owner_can_change(self):
        review = self.review(self.kim)
        comment = review.comments.create(user=self.kim, content="댓글")
        playlist = Playlist.objects.create(title="내 목록", creator=self.kim, playlist_type="CUSTOM")
        self.login(self.lee)
        for url in (f"reviews/{review.pk}", f"comments/{comment.pk}", f"custom_playlists/{playlist.pk}"):
            with self.subTest(url):
                self.assertEqual(self.client.get(f"/api/v1/{url}/").status_code, 200)
                self.assertEqual(self.client.patch(f"/api/v1/{url}/", {"content": "x"}).status_code, 403)
                self.assertEqual(self.client.delete(f"/api/v1/{url}/").status_code, 403)

    def test_automatic_playlist_cannot_be_deleted(self):
        playlist = Playlist.objects.create(title="자동", playlist_type="NEW")
        self.login(self.lee)
        self.assertEqual(self.client.delete(f"/api/v1/custom_playlists/{playlist.pk}/").status_code, 403)

    def test_everyone_sees_all_comments(self):
        """예전에는 자기 댓글만 보였다."""
        self.review(self.kim).comments.create(user=self.lee, content="동의해요")
        data = self.client.get("/api/v1/movies/1/reviews_comments/").data
        self.assertEqual(data["reviews"][0]["comments"][0]["username"], "lee")

    def test_likes(self):
        self.login(self.kim)
        first = self.client.post("/api/v1/movies/1/like/").data
        self.assertEqual(first, {"is_liked": True, "like_count": 1})
        self.assertEqual(self.client.get("/api/v1/movies/liked/").data["movies"][0]["id"], 1)
        self.assertFalse(self.client.post("/api/v1/movies/1/like/").data["is_liked"])
        actor = self.client.get("/api/v1/actors/").data["actors"][0]
        self.client.post(f"/api/v1/actors/{actor['id']}/like/")
        self.assertEqual(self.client.get("/api/v1/actors/liked/").data["actors"][0]["id"], actor["id"])

    def test_playlist_uses_movie_number_and_keeps_order(self):
        for i in (30, 20):
            Movie.objects.create(movie_id=i, title=str(i), release_date="2026-01-01")
        self.login(self.kim)
        created = self.client.post(
            "/api/v1/custom_playlists/", {"title": "목록", "movie_ids": [30, 1, 20]}, format="json"
        )
        self.assertEqual(created.status_code, 201)
        detail = self.client.get(f"/api/v1/custom_playlists/{created.data['id']}/").data
        self.assertEqual([m["id"] for m in detail["movies"]], [30, 1, 20])
        self.client.delete(f"/api/v1/custom_playlists/{created.data['id']}/")
        self.assertEqual(self.client.get("/api/v1/custom_playlists/").data, [])

    def test_anonymous_cannot_write(self):
        for url in ("movies/1/like", "movies/1/create_review", "custom_playlists"):
            self.assertEqual(self.client.post(f"/api/v1/{url}/").status_code, 401, url)
        self.assertEqual(self.client.post(SUMMARY_URL).status_code, 401)

    # AI 요약
    def test_summary_calls_ai_only_when_reviews_change(self):
        self.review(self.kim)
        self.login(self.kim)
        with override_settings(OPENAI_API_KEY="o"), mock.patch(
            "movies.services.summary.client.summarize", return_value="요약"
        ) as ai:
            self.client.post(SUMMARY_URL)
            self.assertEqual(self.client.post(SUMMARY_URL).data["summary"], "요약")
            self.assertEqual(ai.call_count, 1)
            self.review(self.lee)
            self.assertTrue(self.client.get(SUMMARY_URL).data["is_outdated"])
            self.assertEqual(ai.call_count, 1)
            self.client.post(SUMMARY_URL)
            self.assertEqual(ai.call_count, 2)

    def test_deleted_review_leaves_summary(self):
        review = self.review(self.kim)
        self.login(self.kim)
        self.assertTrue(self.client.post(SUMMARY_URL).data["summary"])
        review.delete()
        self.assertIsNone(self.client.get(SUMMARY_URL).data["summary"])

    def test_ai_404_is_502(self):
        self.review(self.kim)
        self.login(self.kim)
        self.http.side_effect = None
        self.http.return_value = mock.Mock(status_code=404, ok=False)
        with override_settings(OPENAI_API_KEY="o"), self.assertLogs("movies", "WARNING"):
            self.assertEqual(self.client.post(SUMMARY_URL).status_code, 502)

    def test_review_length_limit(self):
        self.assertFalse(ReviewSerializer(data={"content": "a" * 2001, "rank": 3}).is_valid())
        self.assertTrue(ReviewSerializer(data={"content": "a" * 2000, "rank": 3}).is_valid())

    def test_summary_without_reviews_does_not_call_ai(self):
        self.login(self.kim)
        with mock.patch("movies.services.summary.client.summarize") as ai:
            self.assertIsNone(self.client.post(SUMMARY_URL).data["summary"])
        ai.assert_not_called()

    def test_summary_failure_and_limit(self):
        self.review(self.kim)
        self.login(self.kim)
        with mock.patch("movies.services.summary.client.summarize", side_effect=UpstreamError("내부 정보")):
            result = self.client.post(SUMMARY_URL)
        self.assertEqual(result.status_code, 502)
        self.assertNotIn("내부 정보", result.content.decode())
        codes = [self.client.post(SUMMARY_URL).status_code for _ in range(10)]
        self.assertEqual(codes[-1], 429)
