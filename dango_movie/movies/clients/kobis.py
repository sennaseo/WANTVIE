from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .http import UpstreamError, get_json

URL = "https://www.kobis.or.kr/kobisopenapi/webservice/rest/boxoffice/searchDailyBoxOfficeList.json"


def daily_boxoffice():
    """어제 박스오피스. [{"rank": "1", "movieNm": "제목", ...}]"""
    yesterday = timezone.localdate() - timedelta(days=1)
    data = get_json(URL, {"key": settings.KOBIS_API_KEY, "targetDt": f"{yesterday:%Y%m%d}"})
    try:
        return data["boxOfficeResult"]["dailyBoxOfficeList"]
    except KeyError:
        raise UpstreamError("박스오피스 응답 형식 오류") from None
