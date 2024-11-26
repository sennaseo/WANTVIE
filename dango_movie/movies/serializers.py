from rest_framework import serializers
from .models import Movie, Review, Comment, Actor, Playlist
from django.contrib.auth import get_user_model


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = (
            "id",
            "username",
        )

class UserProfileSerializer(serializers.ModelSerializer):
    followers_count = serializers.SerializerMethodField()
    followings_count = serializers.SerializerMethodField()
    is_following = serializers.SerializerMethodField()
    preferred_genres = serializers.StringRelatedField(many=True)
    
    class Meta:
        model = get_user_model()
        fields = (
            'id',
            'username',
            'preferred_genres',
            'followers_count',
            'followings_count',
            'is_following',
        )
    
    def get_followers_count(self, obj):
        return obj.followers.count()
    
    def get_followings_count(self, obj):
        return obj.followings.count()
    
    def get_is_following(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.followers.filter(id=request.user.id).exists()
        return False

class MovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ['movie_id', 'title', 'poster_path', 'release_date', 'vote_average']

class ActorSerializer(serializers.ModelSerializer):
    is_liked = serializers.SerializerMethodField()

    class Meta:
        model = Actor
        fields = ['actor_id', 'name', 'profile_path','is_liked']
        
    def get_is_liked(self, obj):
        user = self.context.get('request').user
        if user.is_authenticated:
            return obj.like_users.filter(id=user.id).exists()
        return False

class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    movie_title = serializers.CharField(source='movie.title', read_only=True)
    created_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M", read_only=True)
    movie_id = serializers.IntegerField(source='movie.movie_id', read_only=True)  # 추가
    movie_poster = serializers.CharField(source='movie.poster_path', read_only=True)  # 추가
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
            'movie_id',      # 추가
            'movie_poster',  # 추가
        ]
        read_only_fields = ['user', 'movie']

    # 평점 유효성 검사
    def validate_rank(self, value):
        if not (1 <= value <= 5):
            raise serializers.ValidationError("평점은 1점에서 5점 사이여야 합니다.")
        return value


class CommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    movie_id = serializers.IntegerField(source='review.movie.movie_id', read_only=True)  # 추가
    movie_title = serializers.CharField(source='review.movie.title', read_only=True)  # 추가
    movie_poster = serializers.CharField(source='review.movie.poster_path', read_only=True)  # 추가
    
    class Meta:
        model = Comment
        fields = (
            'id', 
            'content', 
            'created_at', 
            'updated_at', 
            'review', 
            'user',
            'username',
            'movie_id',      # 추가
            'movie_title',   # 추가
            'movie_poster'   # 추가
        )
        read_only_fields = ('user','review')


# 댓글을 포함한 리뷰 시리얼라이저
class ReviewWithCommentsSerializer(ReviewSerializer):
    comments = CommentSerializer(many=True, read_only=True)
    
    class Meta(ReviewSerializer.Meta):
        fields = ReviewSerializer.Meta.fields + ['comments']












class MovieSearchSerializer(serializers.ModelSerializer):
    """
    영화 검색 결과를 위한 Serializer
    """
    genre_names = serializers.SerializerMethodField()
    
    class Meta:
        model = Movie
        fields = [
            'movie_id',
            'title',
            'overview',
            'poster_path',
            'release_date',
            'vote_average',
            'genre_names'
        ]
    
    def get_genre_names(self, obj):
        return [genre.name for genre in obj.genres.all()]

class MovieListSerializer(serializers.ModelSerializer):
    """
    플레이리스트 내 영화 목록을 위한 간단한 Serializer
    """
    genre_names = serializers.SerializerMethodField()
    
    class Meta:
        model = Movie
        fields = [
            'movie_id',
            'title',
            'poster_path',
            'release_date',
            'vote_average',
            'genre_names',
            'playlist_order'
        ]
    
    def get_genre_names(self, obj):
        return [genre.name for genre in obj.genres.all()]

class PlaylistListSerializer(serializers.ModelSerializer):
    """
    플레이리스트 목록 조회를 위한 Serializer
    """
    movie_count = serializers.SerializerMethodField()
    creator_name = serializers.CharField(source='creator.username', read_only=True)
    thumbnail = serializers.SerializerMethodField()
    
    class Meta:
        model = Playlist
        fields = [
            'id',
            'title',
            'description',
            'creator_name',
            'created_at',
            'movie_count',
            'thumbnail'
        ]
    
    def get_movie_count(self, obj):
        return obj.movies.count()
    
    def get_thumbnail(self, obj):
        # 첫 번째 영화의 포스터를 썸네일로 사용
        first_movie = obj.movies.first()
        return first_movie.poster_path if first_movie else None

class PlaylistDetailSerializer(serializers.ModelSerializer):
    """
    플레이리스트 상세 정보를 위한 Serializer
    """
    movies = serializers.SerializerMethodField()
    creator_name = serializers.CharField(source='creator.username', read_only=True)
    
    class Meta:
        model = Playlist
        fields = [
            'id',
            'title',
            'description',
            'creator_name',
            'created_at',
            'updated_at',
            'movies'
        ]
    
    def get_movies(self, obj):
        movies = obj.movies.all().order_by('playlist_order')
        return MovieListSerializer(movies, many=True).data

class PlaylistCreateSerializer(serializers.ModelSerializer):
    """
    플레이리스트 생성 및 수정을 위한 Serializer
    """
    movies = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Movie.objects.all(),
        required=False
    )
    
    class Meta:
        model = Playlist
        fields = [
            'title',
            'description',
            'movies'
        ]
    
    def validate_title(self, value):
        if len(value.strip()) == 0:
            raise serializers.ValidationError("제목은 비워둘 수 없습니다.")
        return value
    
    def create(self, validated_data):
        movies = validated_data.pop('movies', [])
        playlist = Playlist.objects.create(**validated_data)
        
        # 영화들을 순서대로 추가
        for index, movie in enumerate(movies):
            playlist.movies.add(
                movie,
                through_defaults={'playlist_order': index}
            )
        
        return playlist
    
    def update(self, instance, validated_data):
        movies = validated_data.pop('movies', None)
        
        # 기본 필드 업데이트
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # 영화 목록이 전달된 경우 업데이트
        if movies is not None:
            # 기존 영화 연결 제거
            instance.movies.clear()
            # 새로운 영화들을 순서대로 추가
            for index, movie in enumerate(movies):
                instance.movies.add(
                    movie,
                    through_defaults={'playlist_order': index}
                )
        
        return instance