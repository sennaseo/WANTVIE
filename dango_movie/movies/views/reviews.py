from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle
from rest_framework.views import APIView

from movies.models import Comment, Movie, Review
from movies.permissions import IsOwnerOrReadOnly
from movies.serializers import CommentSerializer, ReviewSerializer, SummarySerializer
from movies.services import summary

REVIEWS = Review.objects.select_related("user", "movie").prefetch_related("comments__user")


@extend_schema(responses=ReviewSerializer(many=True))
@api_view(["GET"])
def movie_reviews(request, movie_id):
    """영화의 리뷰와 댓글. 최신순."""
    reviews = REVIEWS.filter(movie__movie_id=movie_id).order_by("-created_at")
    return Response({"reviews": ReviewSerializer(reviews, many=True).data})


@extend_schema(responses=ReviewSerializer(many=True))
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_reviews(request):
    """내가 쓴 리뷰."""
    reviews = REVIEWS.filter(user=request.user).order_by("-created_at")
    return Response({"reviews": ReviewSerializer(reviews, many=True).data})


@extend_schema(request=ReviewSerializer, responses={201: ReviewSerializer})
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_review(request, movie_id):
    """리뷰 작성. 영화마다 한 사람당 하나."""
    movie = get_object_or_404(Movie, movie_id=movie_id)
    serializer = ReviewSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        with transaction.atomic():
            serializer.save(movie=movie, user=request.user)
    except IntegrityError:
        raise ValidationError({"detail": "이미 리뷰를 작성했습니다."}) from None
    return Response(serializer.data, status=status.HTTP_201_CREATED)


class ReviewDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = REVIEWS
    serializer_class = ReviewSerializer
    permission_classes = [IsOwnerOrReadOnly]


@extend_schema(request=CommentSerializer, responses={201: CommentSerializer})
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_comment(request, review_id):
    review = get_object_or_404(Review, pk=review_id)
    serializer = CommentSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(review=review, user=request.user)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


class CommentDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Comment.objects.select_related("user")
    serializer_class = CommentSerializer
    permission_classes = [IsOwnerOrReadOnly]


class SummaryThrottle(UserRateThrottle):
    scope = "summary"


class ReviewSummaryView(APIView):
    """AI 리뷰 요약. 조회는 저장된 값만 주고, 생성은 로그인한 사용자만 할 수 있다."""

    def get_throttles(self):
        return [SummaryThrottle()] if self.request.method == "POST" else super().get_throttles()

    @extend_schema(responses=SummarySerializer)
    def get(self, request, movie_id):
        return Response(summary.get(movie_id))

    @extend_schema(request=None, responses=SummarySerializer)
    def post(self, request, movie_id):
        get_object_or_404(Movie, movie_id=movie_id)
        return Response(summary.generate(movie_id))
