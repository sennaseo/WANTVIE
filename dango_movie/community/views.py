from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from community.models import TheaterReview, TicketPost
from community.serializers import TheaterReviewSerializer, TicketCommentSerializer, TicketPostSerializer
from movies.permissions import IsOwnerOrReadOnly


class PostPagination(LimitOffsetPagination):
    default_limit = 20
    max_limit = 100


class PostViewSet(viewsets.ModelViewSet):
    permission_classes = [IsOwnerOrReadOnly]
    pagination_class = PostPagination

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class TheaterReviewViewSet(PostViewSet):
    queryset = TheaterReview.objects.select_related("user")
    serializer_class = TheaterReviewSerializer


class TicketPostViewSet(PostViewSet):
    queryset = TicketPost.objects.select_related("user").prefetch_related("comments__user")
    serializer_class = TicketPostSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if category := self.request.query_params.get("category"):
            queryset = queryset.filter(category=category)
        if keyword := self.request.query_params.get("search"):
            queryset = queryset.filter(movie_title__icontains=keyword)
        return queryset

    @extend_schema(request=TicketCommentSerializer, responses={201: TicketCommentSerializer})
    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def comments(self, request, pk=None):
        """티켓 글에 댓글 작성. 작성자가 아니어도 쓸 수 있다."""
        serializer = TicketCommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(ticket=self.get_object(), user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
