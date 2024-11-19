from rest_framework import serializers
from .models import Movie, Review, Comment
from django.contrib.auth import get_user_model


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = (
            "id",
            "username",
        )

# class MovielistSerializer(serializers.ModelSerializer):

#     class Meta:
#         model = Movie
#         fields = "__all__"


class MovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = "__all__"


# class ReviewlistSerializer(serializers.ModelSerializer):
#     user = UserInfoSerializer()
#     movie = MovieSerializer()

#     class Meta:
#         model = Review
#         fields = (
#             "id",
#             "title",
#             "rank",
#             "content",
#             "created_at",
#             "user",
#             "movie_id",
#             "movie",
#         )


# class ReviewDetailSerializer(serializers.ModelSerializer):
#     user = UserInfoSerializer()
#     movie = MovieSerializer()

#     class Meta:
#         model = Review
#         fields = (
#             "id",
#             "user",
#             "rank",
#             "movie",
#             "title",
#             "content",
#             "created_at",
#             "updated_at",
#         )

class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    movie_title = serializers.CharField(source='movie.title', read_only=True)
    created_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M", read_only=True)
    updated_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M", read_only=True)
    
    class Meta:
        model = Review
        fields = (
            'id', 
            'title',
            'content', 
            'rank', 
            'created_at', 
            'updated_at',
            'username',
            'movie_title',
            'movie',
            'user'
        )
        read_only_fields = ('user', 'movie')

    def validate_rank(self, value):
        # """평점 유효성 검사"""
        if not (1 <= value <= 5):
            raise serializers.ValidationError("평점은 1점에서 5점 사이여야 합니다.")
        return value


# class CommentlistSerializer(serializers.ModelSerializer):
#     user = UserInfoSerializer()

#     class Meta:
#         model = Comment
#         fields = ("id", "content", "user", "created_at")


# class CommentSerializer(serializers.ModelSerializer):

#     class Meta:
#         model = Comment
#         fields = ("id", "content", "user", "created_at")
