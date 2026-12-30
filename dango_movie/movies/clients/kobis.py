from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .http import UpstreamError, get_json

URL = "https://www.kobis.or.kr/kobisopenapi/webservice/rest/boxoffice/searchDailyBoxOfficeList.json"


def daily_boxoffice():
    """어제 박스오피스. [{"rank": "1", "movieNm": "제목", ...}]"""
    yesterday = timezone.localdate() - timedelta(days=1)
    data = get_json(URL, {"key": settings.KOBIS_API_KEY, "targetDt": f"{yesterday:%Y%m%d}"})
    entries = data.get("boxOfficeResult", {}).get("dailyBoxOfficeList")
    # 집계 전 빈 응답이 이전 목록을 덮어쓰지 않게 한다.
    if not entries:
        raise UpstreamError("박스오피스 결과 없음")
    return entries
