import logging

import requests

logger = logging.getLogger(__name__)
TIMEOUT = 5


class UpstreamError(Exception):
    """외부 API가 응답하지 않거나 잘못된 값을 준 경우."""

    status = None


class NotFound(UpstreamError):
    """찾는 영화나 배우가 없는 경우."""


def request_json(method, url, *, timeout=TIMEOUT, **kwargs):
    # requests 예외 문구에는 API 키가 든 주소가 들어가므로 그대로 남기지 않는다.
    service = url.split("/")[2]
    try:
        response = requests.request(method, url, timeout=timeout, **kwargs)
    except requests.RequestException as error:
        logger.warning("%s 연결 실패: %s", service, type(error).__name__)
        raise UpstreamError(f"{service} 연결 실패") from None

    if not response.ok:
        logger.warning("%s 응답 오류: %s", service, response.status_code)
        error = UpstreamError(f"{service} 응답 오류")
        error.status = response.status_code
        raise error
    try:
        return response.json()
    except ValueError:
        raise UpstreamError(f"{service} 응답 형식 오류") from None


def get_json(url, params):
    return request_json("GET", url, params=params)
