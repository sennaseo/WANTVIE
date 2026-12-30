from rest_framework.permissions import SAFE_METHODS, IsAuthenticatedOrReadOnly


class IsOwnerOrReadOnly(IsAuthenticatedOrReadOnly):
    """조회는 누구나, 수정과 삭제는 작성자만. 작성자 필드 이름은 뷰의 owner_field로 바꾼다."""

    def has_object_permission(self, request, view, obj):
        owner = getattr(obj, getattr(view, "owner_field", "user"))
        return request.method in SAFE_METHODS or owner == request.user
