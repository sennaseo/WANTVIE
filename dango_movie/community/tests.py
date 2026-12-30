from unittest import mock

from django.core.management import call_command

from community.models import TicketPost
from movies.models import Playlist, Review
from mypjt.test_base import ApiTestCase

TICKET = {
    "category": "exchange", "movie_title": "듄", "theater": "용산", "showing_at": "2027-01-02T19:30",
    "seats": "A1", "price": 15000, "content": "교환해요",
}


class CommunityTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.kim, self.lee = self.user("kim"), self.user("lee")

    def test_ticket_owner_rules_and_comments(self):
        self.login(self.kim)
        created = self.client.post("/api/v1/tickets/", TICKET)
        self.assertEqual((created.status_code, created.data["username"]), (201, "kim"))
        url = f"/api/v1/tickets/{created.data['id']}/"

        self.login(self.lee)
        self.assertEqual(self.client.patch(url, {"is_completed": True}).status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.assertEqual(self.client.post(url + "comments/", {"content": "저요"}).status_code, 201)

        self.login(self.kim)
        self.assertTrue(self.client.patch(url, {"is_completed": True}).data["is_completed"])
        self.client.logout()
        self.assertEqual(self.client.get(url).data["comments"][0]["username"], "lee")
        self.assertEqual(self.client.post(url + "comments/", {"content": "저도"}).status_code, 401)

    def test_ticket_filter(self):
        self.login(self.kim)
        self.client.post("/api/v1/tickets/", TICKET)
        self.client.post("/api/v1/tickets/", {**TICKET, "category": "transfer", "movie_title": "기생충"})
        for query, title in (("category=exchange", "듄"), ("search=기생", "기생충")):
            data = self.client.get(f"/api/v1/tickets/?{query}").data
            self.assertEqual([t["movie_title"] for t in data["results"]], [title])

    def test_invalid_values(self):
        self.login(self.kim)
        self.assertEqual(self.client.post("/api/v1/tickets/", {**TICKET, "price": -1}).status_code, 400)
        review = {"movie_title": "듄", "theater": "용산", "rating": 6, "content": "좋아요"}
        self.assertEqual(self.client.post("/api/v1/theater-reviews/", review).status_code, 400)
        self.assertEqual(self.client.post("/api/v1/theater-reviews/", {**review, "rating": 5}).status_code, 201)

    def test_read_is_public_and_write_is_not(self):
        for url in ("tickets", "theater-reviews"):
            self.assertEqual(self.client.get(f"/api/v1/{url}/").status_code, 200, url)
            self.assertEqual(self.client.post(f"/api/v1/{url}/").status_code, 401, url)

    def test_seed_twice_keeps_counts(self):
        call_command("seed_demo", verbosity=0, stdout=mock.Mock())
        before = (Review.objects.count(), Playlist.objects.count(), TicketPost.objects.count())
        call_command("seed_demo", verbosity=0, stdout=mock.Mock())
        self.assertEqual(before, (Review.objects.count(), Playlist.objects.count(), TicketPost.objects.count()))
