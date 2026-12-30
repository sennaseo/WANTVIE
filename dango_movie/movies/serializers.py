from django.db import transaction
from rest_framework import serializers

from movies.models import Actor, Comment, Movie, Playlist, Review
from movies.services.movies import image_url


class MovieCardSerializer(serializers.Serializer):
    """모든 목록이 함께 쓰는 영화 항목. API 문서에도 이 형식이 표시된다."""

    id = serializers.IntegerField(source="movie_id")
    title = serializers.CharField()
    poster = serializers.SerializerMethodField()
    overview = serializers.CharField()
    release_date = serializers.DateField()
    vote_average = serializers.FloatField()

    def get_poster(self, movie) -> str | None:
        return image_url(movie.poster_path)


class ListedMovieSerializer(serializers.Serializer):
    """API 문서용. 저장된 목록은 이미 이 형식이라 다시 변환하지 않는다."""

    id = serializers.IntegerField()
    title = serializers.CharField()
    poster = serializers.CharField(allow_null=True)
    overview = serializers.CharField()
    release_date = serializers.DateField()
    vote_average = serializers.FloatField()
    rank = serializers.IntegerField(required=False)
    runtime = serializers.IntegerField(required=False, allow_null=True)
    character = serializers.CharField(required=False)


class MovieListSerializer(serializers.Serializer):
    playlist_id = serializers.IntegerField()
    title = serializers.CharField()
    message = serializers.CharField()
    like_count = serializers.IntegerField()
    movies = ListedMovieSerializer(many=True)


class ActorSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="actor_id")
    profile = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()

    class Meta:
        model = Actor
        fields = ["id", "name", "profile", "is_liked"]

    def get_profile(self, actor) -> str | None:
        return image_url(actor.profile_path, "w185")

    def get_is_liked(self, actor) -> bool:
        user = self.context["request"].user
        return user.is_authenticated and actor.like_users.filter(pk=user.pk).exists()


class CommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "review", "user", "username", "content", "created_at", "updated_at"]
        read_only_fields = ["review", "user"]
        extra_kwargs = {"content": {"max_length": 1000}}


class ReviewSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    movie = MovieCardSerializer(read_only=True)
    comments = CommentSerializer(many=True, read_only=True)
    rank = serializers.IntegerField(min_value=1, max_value=5)

    class Meta:
        model = Review
        fields = [
            "id", "user", "username", "movie", "content", "rank",
            "comments", "created_at", "updated_at",
        ]
        read_only_fields = ["user"]
        extra_kwargs = {"content": {"max_length": 2000}}


class PlaylistSerializer(serializers.ModelSerializer):
    creator_name = serializers.CharField(source="creator.username", default=None, read_only=True)
    like_count = serializers.IntegerField(source="like_users.count", read_only=True)
    movie_count = serializers.IntegerField(source="movies.count", read_only=True)
    thumbnail = serializers.SerializerMethodField()

    class Meta:
        model = Playlist
        fields = [
            "id", "title", "description", "creator", "creator_name",
            "like_count", "movie_count", "thumbnail", "created_at",
        ]
        read_only_fields = ["creator"]

    def get_thumbnail(self, playlist) -> str | None:
        movies = playlist.ordered_movies()
        return image_url(movies[0].poster_path) if movies else None


class PlaylistDetailSerializer(PlaylistSerializer):
    title = serializers.CharField(max_length=200)
    movies = serializers.SerializerMethodField()
    # 화면은 TMDB 영화 번호를 보낸다.
    movie_ids = serializers.SlugRelatedField(
        many=True, slug_field="movie_id", source="movies", queryset=Movie.objects.all(), write_only=True
    )

    class Meta(PlaylistSerializer.Meta):
        fields = [*PlaylistSerializer.Meta.fields, "movies", "movie_ids"]

    def get_movies(self, playlist) -> list[dict]:
        return MovieCardSerializer(playlist.ordered_movies(), many=True).data

    def _set_movies(self, playlist, movies):
        # 담은 순서를 남기기 위해 비우고 한 편씩 넣는다.
        playlist.movies.clear()
        for movie in movies:
            playlist.movies.add(movie)

    @transaction.atomic
    def create(self, validated_data):
        movies = validated_data.pop("movies")
        playlist = Playlist.objects.create(**validated_data)
        self._set_movies(playlist, movies)
        return playlist

    @transaction.atomic
    def update(self, playlist, validated_data):
        movies = validated_data.pop("movies", None)
        playlist = super().update(playlist, validated_data)
        if movies is not None:
            self._set_movies(playlist, movies)
        return playlist


class LikeSerializer(serializers.Serializer):
    is_liked = serializers.BooleanField()
    like_count = serializers.IntegerField()


class SummarySerializer(serializers.Serializer):
    summary = serializers.CharField(allow_null=True)
    review_count = serializers.IntegerField()
    is_demo = serializers.BooleanField()
    is_outdated = serializers.BooleanField(help_text="요약한 뒤 리뷰가 바뀌었는지")
    updated_at = serializers.DateTimeField(allow_null=True)
