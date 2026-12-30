"""외부 API 호출은 이 패키지에서만 한다. 키가 없으면 예시 데이터를 쓴다."""
from django.conf import settings

from . import demo, tmdb
from .http import NotFound, UpstreamError

__all__ = ["NotFound", "UpstreamError", "catalog", "demo_flags"]


def catalog():
    """영화 정보 제공자. tmdb와 demo는 같은 함수를 갖는다."""
    return tmdb if settings.TMDB_API_KEY else demo


def demo_flags():
    """어떤 기능이 예시 데이터로 동작하는지 알려 준다."""
    return {
        "catalog": not settings.TMDB_API_KEY,
        "boxoffice": not (settings.TMDB_API_KEY and settings.KOBIS_API_KEY),
        "weather": not settings.WEATHER_API_KEY,
        "summary": not settings.OPENAI_API_KEY,
    }
