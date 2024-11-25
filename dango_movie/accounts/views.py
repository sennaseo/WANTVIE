from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import User
from movies.models import Genre, Movie
from rest_framework.permissions import IsAuthenticated
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from rest_framework import status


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

@api_view(['POST'])
def login(request):
    username = request.data.get('username')
    password = request.data.get('password')
    
    if username is None or password is None:
        return Response({'error': 'Please provide both username and password'},
                        status=status.HTTP_400_BAD_REQUEST)
    
    user = authenticate(username=username, password=password)
    
    if not user:
        return Response({'error': 'Invalid credentials'},
                        status=status.HTTP_401_UNAUTHORIZED)
    
    # 토큰 생성 또는 가져오기
    token, _ = Token.objects.get_or_create(user=user)
    
    return Response({
        'token': token.key,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email
        }
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_info(request):
    """현재 로그인한 사용자 정보를 반환"""
    user = request.user
    return Response({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        # 필요한 다른 사용자 정보들...
    })