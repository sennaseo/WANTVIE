from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from movies.models import Playlist
from mypjt.test_base import ApiTestCase

User = get_user_model()


class AccountTests(ApiTestCase):
    def test_signup_login_logout(self):
        signup = self.client.post(
            "/api/v1/auth/signup/", {"username": "kim", "password1": "Wantvie-23x", "password2": "Wantvie-23x"}
        )
        self.assertEqual(signup.status_code, 201)
        login = self.client.post("/api/v1/auth/login/", {"username": "kim", "password": "Wantvie-23x"})
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {login.data['key']}")
        self.assertEqual(self.client.get("/api/v1/auth/user/").data["username"], "kim")
        self.client.post("/api/v1/auth/logout/")
        self.assertEqual(self.client.get("/api/v1/auth/user/").status_code, 401)

    def test_guests_are_separate_and_expire(self):
        first, second = self.client.post("/api/v1/guest/"), self.client.post("/api/v1/guest/")
        self.assertNotEqual(first.data["key"], second.data["key"])
        guest = User.objects.filter(is_guest=True).first()
        Playlist.objects.create(title="임시", playlist_type="CUSTOM", creator=guest)
        User.objects.filter(is_guest=True).update(date_joined=timezone.now() - timedelta(days=2))
        # 이름이 guest_로 시작해도 직접 가입한 계정은 지우지 않는다.
        member = self.user("guest_member")
        User.objects.filter(pk=member.pk).update(date_joined=timezone.now() - timedelta(days=2))
        self.client.post("/api/v1/guest/")
        self.assertEqual(User.objects.filter(is_guest=True).count(), 1)
        self.assertTrue(User.objects.filter(pk=member.pk).exists())
        self.assertFalse(Playlist.objects.exists())

    def test_follow(self):
        kim, lee = self.login(self.user("kim")), self.user("lee")
        self.assertTrue(self.client.post(f"/api/v1/follow/{lee.pk}").data["is_following"])
        self.assertEqual(self.client.get(f"/api/v1/users/{lee.pk}/").data["followers_count"], 1)
        self.assertFalse(self.client.post(f"/api/v1/follow/{lee.pk}").data["is_following"])
        self.assertEqual(self.client.post(f"/api/v1/follow/{kim.pk}").status_code, 400)
