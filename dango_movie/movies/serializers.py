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

# class MovieSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Movie
#         fields = "__all__"

class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    movie_title = serializers.CharField(source='movie.title', read_only=True)
    created_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M", read_only=True)
    updated_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M", read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Review
        fields = [
            'id', 
            'title',
            'content', 
            'rank', 
            'created_at', 
            'updated_at',
            'user',
            'username',
            'movie_title',
        ]
        read_only_fields = ['user', 'movie']

    # 평점 유효성 검사
    def validate_rank(self, value):
        if not (1 <= value <= 5):
            raise serializers.ValidationError("평점은 1점에서 5점 사이여야 합니다.")
        return value


class CommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Comment
        fields = (
            'id', 
            'content', 
            'created_at', 
            'updated_at', 
            'review', 
            'user',
            'username'
        )
        read_only_fields = ('user','review')



# 댓글을 포함한 리뷰 시리얼라이저
class ReviewWithCommentsSerializer(ReviewSerializer):
    comments = CommentSerializer(many=True, read_only=True)
    
    class Meta(ReviewSerializer.Meta):
        fields = ReviewSerializer.Meta.fields + ['comments']
    
