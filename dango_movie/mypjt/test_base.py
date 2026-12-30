from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APITestCase

NO_KEYS = {"TMDB_API_KEY": "", "KOBIS_API_KEY": "", "WEATHER_API_KEY": "", "OPENAI_API_KEY": ""}


@override_settings(**NO_KEYS)
class ApiTestCase(APITestCase):
    """키 없는 상태가 기본값. 외부로 나가는 요청은 모두 막는다."""

    def setUp(self):
        cache.clear()
        patcher = mock.patch(
            "movies.clients.http.requests.request", side_effect=AssertionError("외부 API 호출 금지")
        )
        self.http = patcher.start()
        self.addCleanup(patcher.stop)

    def user(self, name):
        return get_user_model().objects.create_user(name, password="test-pass-123")

    def login(self, user):
        self.client.force_authenticate(user)
        return user
