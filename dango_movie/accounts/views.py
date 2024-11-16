from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import User
from movies.models import Genre, Movie


@api_view(["POST"])
def signup(request):
    username = request.data.get("username")
    password = request.data.get("password")
    genre_ids = request.data.get("preferred_genres", [])
    movie_ids = request.data.get("preferred_movies", [])

    user = User.objects.create_user(username=username, password=password)

    # 선호 장르 설정
    genres = Genre.objects.filter(id__in=genre_ids)
    user.preferred_genres.set(genres)

    # 선호 영화 설정
    movies = Movie.objects.filter(tmdb_id__in=movie_ids)
    user.preferred_movies.set(movies)

    return Response({"message": "회원가입이 완료되었습니다."})
