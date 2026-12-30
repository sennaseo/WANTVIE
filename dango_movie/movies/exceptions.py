from rest_framework.response import Response
from rest_framework.views import exception_handler

from movies.clients import NotFound, UpstreamError


def handle(error, context):
    """외부 API 오류를 정해진 문구로 바꾼다. 자세한 내용은 서버 로그에만 남는다."""
    if isinstance(error, NotFound):
        return Response({"detail": "영화를 찾을 수 없습니다."}, status=404)
    if isinstance(error, UpstreamError):
        return Response({"detail": "외부 서비스 응답이 없습니다. 잠시 후 다시 시도해 주세요."}, status=502)
    return exception_handler(error, context)
