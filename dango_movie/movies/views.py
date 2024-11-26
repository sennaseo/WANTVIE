from rest_framework.response import Response
from rest_framework import status, generics, filters
from datetime import datetime, timedelta
from .models import Movie, Review, Comment, Genre, Actor, Playlist
from .serializers import (
    ReviewSerializer,
    ReviewWithCommentsSerializer,
    CommentSerializer,
    ReviewSerializer,
    MovieSerializer,
    ActorSerializer,
    MovieSearchSerializer,
    PlaylistListSerializer,
    PlaylistDetailSerializer,
    PlaylistCreateSerializer,
    UserProfileSerializer,
)
from django.contrib.auth import get_user_model
from openai import OpenAI
from django.conf import settings
from dotenv import load_dotenv

# from googletrans import Translator
from deep_translator import GoogleTranslator

from datetime import datetime
import random
from django.db.models import Avg, Count

# permission Decorators
from rest_framework.decorators import permission_classes, api_view
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404, get_list_or_404
from django.db.models import Q
import requests


# 환경변수 로드
load_dotenv()

TMDB_API_KEY = settings.TMDB_API_KEY
KOBIS_API_KEY = settings.KOBIS_API_KEY
WEATHER_API_KEY = settings.WEATHER_API_KEY
OPENAI_API_KEY = settings.OPENAI_API_KEY
TMDB_BASE_URL = "https://api.themoviedb.org/3"
KOBIS_BASE_URL = "http://www.kobis.or.kr/kobisopenapi/webservice/rest/boxoffice/searchDailyBoxOfficeList.json"


#  제목(로마자) 변형
def modify_title(title):
    """
    영화 제목 변형 - 로마자 <-> 숫자 변환 및 부가적인 변형을 처리

    Args:
        title (str): 원본 영화 제목

    Returns:
        list: 변형된 제목들의 리스트
    """
    title_variations = [title]  # 원본 제목

    # 로마자 -> 숫자 매핑
    roman_to_number = {
        "Ⅰ": ["1", "I"],
        "Ⅱ": ["2", "II"],
        "Ⅲ": ["3", "III"],
        "Ⅳ": ["4", "IV"],
        "Ⅴ": ["5", "V"],
        "Ⅵ": ["6", "VI"],
        "Ⅶ": ["7", "VII"],
        "Ⅷ": ["8", "VIII"],
        "Ⅸ": ["9", "IX"],
        "Ⅹ": ["10", "X"],
    }

    # 숫자 -> 로마자 매핑
    number_to_roman = {
        "1": ["Ⅰ", "I"],
        "2": ["Ⅱ", "II"],
        "3": ["Ⅲ", "III"],
        "4": ["Ⅳ", "IV"],
        "5": ["Ⅴ", "V"],
        "6": ["Ⅵ", "VI"],
        "7": ["Ⅶ", "VII"],
        "8": ["Ⅷ", "VIII"],
        "9": ["Ⅸ", "IX"],
        "10": ["Ⅹ", "X"],
    }

    # 로마자 -> 숫자 변환
    for roman, numbers in roman_to_number.items():
        if roman in title:
            for number in numbers:
                title_variations.append(title.replace(roman, number))

    # 숫자 -> 로마자 변환
    for number, romans in number_to_roman.items():
        if number in title:
            for roman in romans:
                # 숫자가 단독으로 있는 경우에만 변환
                # 예: "2" -> "Ⅱ", but "2022" 는 변환하지 않음
                if number in title.split():
                    title_variations.append(title.replace(number, roman))

    # 콜론 제거 버전 추가
    if ":" in title:
        base_title = title.split(":")[0].strip()
        title_variations.append(base_title)

        # 콜론이 제거된 버전에 대해서도 숫자/로마자 변환 적용
        for roman, numbers in roman_to_number.items():
            if roman in base_title:
                for number in numbers:
                    title_variations.append(base_title.replace(roman, number))

        for number, romans in number_to_roman.items():
            if number in base_title:
                for roman in romans:
                    if number in base_title.split():
                        title_variations.append(base_title.replace(number, roman))

    # 중복 제거 및 빈 문자열 제거
    title_variations = list(set(filter(None, title_variations)))

    return title_variations


# 장르 리스트
@api_view(["GET"])
def genre_list(request):
    """TMDB에서 제공하는 전체 장르 목록 가져오기"""
    # TMDB 장르 목록 API 호출
    url = f"{TMDB_BASE_URL}/genre/movie/list"
    response = requests.get(
        url, params={"api_key": TMDB_API_KEY, "language": "ko-KR"}  # 한글 장르명
    )

    # API 응답 처리
    if response.status_code == 200:
        genres = response.json().get("genres", [])
        return Response(genres)

    return Response({"error": "장르 정보를 가져올 수 없습니다."}, status=404)


# 신작 리스트
@api_view(["GET"])
@permission_classes([AllowAny])
def new_movies(request):
    """최근 한달 전후의 신작 영화 목록을 제공하는 API"""

    # 1. 신작 플레이리스트 확인 또는 생성
    playlist = Playlist.objects.filter(playlist_type="NEW", title="신작 영화").first()

    if not playlist:
        playlist = Playlist.objects.create(
            title="신작 영화",
            description="최근 한달 전후의 신작 영화 목록",
            playlist_type="NEW",
            creator=request.user if request.user.is_authenticated else None,
        )

    # 2. 날짜 설정
    today = datetime.now()
    one_month_ago = today - timedelta(days=30)
    one_month_later = today

    # 3. 기존 플레이리스트의 영화가 오래되었는지 확인
    needs_update = False
    if not playlist.movies.exists():
        needs_update = True
    else:
        # 마지막 업데이트가 하루 이상 지났으면 업데이트
        if (today - playlist.updated_at.replace(tzinfo=None)).days >= 1:
            needs_update = True

    # 4. 업데이트가 필요한 경우 TMDB에서 새로운 데이터 가져오기
    if needs_update:
        # 기존 영화들 제거
        playlist.movies.clear()

        response = requests.get(
            "https://api.themoviedb.org/3/discover/movie",
            params={
                "api_key": TMDB_API_KEY,
                "language": "ko-KR",
                "region": "KR",
                "release_date.gte": one_month_ago.strftime("%Y-%m-%d"),
                "release_date.lte": one_month_later.strftime("%Y-%m-%d"),
                "sort_by": "release_date.desc",
            },
        )

        if response.status_code == 200:
            movies_data = response.json().get("results", [])

            for idx, movie_data in enumerate(movies_data):
                if movie_data.get("release_date"):
                    # 영화 데이터 저장 또는 업데이트
                    movie, created = Movie.objects.update_or_create(
                        movie_id=movie_data["id"],
                        defaults={
                            "title": movie_data["title"],
                            "overview": movie_data.get(
                                "overview", "줄거리 정보가 없습니다."
                            ),
                            "poster_path": movie_data.get("poster_path"),
                            "release_date": datetime.strptime(
                                movie_data["release_date"], "%Y-%m-%d"
                            ).date(),
                            "vote_average": movie_data.get("vote_average", 0),
                            "playlist_order": idx,
                        },
                    )

                    # 플레이리스트에 영화 추가
                    playlist.movies.add(movie)

            # 플레이리스트 업데이트 시간 갱신
            playlist.save()

    # 5. 영화 목록 반환
    movies_list = [
        {
            "id": movie.movie_id,
            "title": movie.title,
            "release_date": movie.release_date,
            "overview": movie.overview,
            "poster": (
                f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                if movie.poster_path
                else None
            ),
            "vote_average": round(movie.vote_average, 1) if movie.vote_average else 0,
            "status": (
                "상영중"
                if one_month_ago.date() <= movie.release_date <= today.date()
                else "개봉예정"
            ),
        }
        for movie in playlist.movies.all()
    ]

    return Response(movies_list)


# 무작위 배우 출연작 리스트
@api_view(["GET"])
@permission_classes([AllowAny])
def random_actor_movies(request):
    """무작위 배우의 출연작품 조회"""
    try:
        # 1. DB에서 무작위 배우 선택
        actors = Actor.objects.all()
        if not actors.exists():
            # DB에 배우가 없는 경우 TMDB에서 인기 배우 데이터 먼저 가져오기
            url = f"https://api.themoviedb.org/3/person/popular"
            params = {"api_key": TMDB_API_KEY, "language": "ko-KR", "page": 1}

            response = requests.get(url, params=params)
            data = response.json()

            for actor_data in data["results"]:
                Actor.objects.get_or_create(
                    actor_id=actor_data["id"],
                    defaults={
                        "name": actor_data["name"],
                        "profile_path": actor_data.get("profile_path"),
                    },
                )

            actors = Actor.objects.all()

        random_actor = random.choice(actors)

        # 2. 선택된 배우의 정보를 시리얼라이즈
        actor_serializer = ActorSerializer(random_actor, context={"request": request})

        # 3. 배우의 출연작 정보 가져오기
        movies_url = (
            f"https://api.themoviedb.org/3/person/{random_actor.actor_id}/movie_credits"
        )
        params = {"api_key": TMDB_API_KEY, "language": "ko-KR"}

        response = requests.get(movies_url, params=params)
        data = response.json()

        # 4. 출연작 정보 처리
        movies = []
        for movie in data.get("cast", []):
            if movie.get("release_date"):  # 개봉일이 있는 영화만
                movies.append(
                    {
                        "movie_id": movie["id"],
                        "title": movie["title"],
                        "poster_path": movie.get("poster_path"),
                        "poster_url": (
                            f"https://image.tmdb.org/t/p/w500{movie.get('poster_path')}"
                            if movie.get("poster_path")
                            else None
                        ),
                        "release_date": movie.get("release_date"),
                        "character": movie.get("character", ""),
                        "vote_average": round(float(movie.get("vote_average", 0)), 1),
                    }
                )

        # 5. 개봉일 기준 정렬
        movies.sort(key=lambda x: x["release_date"], reverse=True)

        return Response(
            {
                "actor": {
                    "id": random_actor.actor_id,
                    "name": random_actor.name,
                    "profile_path": random_actor.profile_path,
                    "profile_url": (
                        f"https://image.tmdb.org/t/p/w500{random_actor.profile_path}"
                        if random_actor.profile_path
                        else None
                    ),
                },
                "total_movies": len(movies),
                "movies": movies,
            }
        )

    except Exception as e:
        return Response(
            {"error": "배우 정보를 불러오는데 실패했습니다.", "detail": str(e)},
            status=500,
        )


# 무작위 장르 플레이 리스트
@api_view(["GET"])
@permission_classes([AllowAny])
def random_genre_movies(request):
    """무작위 장르의 영화 목록 조회"""
    try:
        # 1. TMDB 장르 목록
        genres = [
            {"id": 28, "name": "액션"},
            {"id": 12, "name": "모험"},
            {"id": 16, "name": "애니메이션"},
            {"id": 35, "name": "코미디"},
            {"id": 80, "name": "범죄"},
            {"id": 99, "name": "다큐멘터리"},
            {"id": 18, "name": "드라마"},
            {"id": 10751, "name": "가족"},
            {"id": 14, "name": "판타지"},
            {"id": 36, "name": "역사"},
            {"id": 27, "name": "공포"},
            {"id": 10402, "name": "음악"},
            {"id": 9648, "name": "미스터리"},
            {"id": 10749, "name": "로맨스"},
            {"id": 878, "name": "SF"},
            {"id": 10770, "name": "TV 영화"},
            {"id": 53, "name": "스릴러"},
            {"id": 10752, "name": "전쟁"},
            {"id": 37, "name": "서부"},
        ]

        # 2. 랜덤으로 장르 선택
        random_genre = random.choice(genres)

        # 3. 선택된 장르의 영화 목록 가져오기
        url = f"{TMDB_BASE_URL}/discover/movie"
        params = {
            "api_key": TMDB_API_KEY,
            "language": "ko-KR",
            "with_genres": random_genre["id"],
            "sort_by": "popularity.desc",  # 인기도순 정렬
            "vote_average.gte": 7,  # 평점 7점 이상
            "page": 1,
        }

        response = requests.get(url, params=params)
        data = response.json()

        # 4. 영화 정보 가공
        movies = []
        for movie in data.get("results", [])[:10]:  # 상위 10개만
            movies.append(
                {
                    "movie_id": movie["id"],
                    "title": movie["title"],
                    "overview": movie.get("overview", ""),
                    "poster_path": movie.get("poster_path"),
                    "poster_url": (
                        f"https://image.tmdb.org/t/p/w500{movie.get('poster_path')}"
                        if movie.get("poster_path")
                        else None
                    ),
                    "release_date": movie.get("release_date"),
                    "vote_average": round(float(movie.get("vote_average", 0)), 1),
                }
            )

        return Response(
            {
                "genre": {"id": random_genre["id"], "name": random_genre["name"]},
                "total_movies": len(movies),
                "movies": movies,
            }
        )

    except Exception as e:
        return Response(
            {"error": "영화 정보를 불러오는데 실패했습니다.", "detail": str(e)},
            status=500,
        )


# 랜덤 추천 플레이 리스트
@api_view(["GET"])
def recommend_movies(request):
    """무작위 플레이리스트 추천"""
    try:
        # 1. 인증 확인
        if not request.user.is_authenticated:
            return Response(
                {
                    "playlist_title": "로그인 필요",
                    "playlist_creator": "시스템",
                    "count": 0,
                    "movies": [],
                }
            )

        # 2. 영화가 있는 플레이리스트 조회
        playlists = (
            Playlist.objects.annotate(movie_count=Count("movies"))
            .filter(movie_count__gt=0)  # 영화가 1개 이상인 플레이리스트만
            .select_related("creator")
        )  # creator 정보를 미리 로드

        # 3. 플레이리스트가 없는 경우
        if not playlists.exists():
            return Response(
                {
                    "playlist_title": "추천 플레이리스트",
                    "playlist_creator": "시스템",
                    "count": 0,
                    "movies": [],
                }
            )

        # 4. 랜덤으로 하나의 플레이리스트 선택
        random_playlist = random.choice(list(playlists))

        # 5. 선택된 플레이리스트의 영화 정보 구성
        recommended_movies = []
        for movie in random_playlist.movies.all():
            movie_data = {
                "id": movie.movie_id,
                "title": movie.title,
                "overview": movie.overview or "",
                "poster": (
                    f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                    if movie.poster_path
                    else None
                ),
                "vote_average": (
                    round(float(movie.vote_average), 1) if movie.vote_average else 0.0
                ),
            }
            recommended_movies.append(movie_data)

        # 6. creator 정보 안전하게 처리
        creator_name = "시스템"
        if random_playlist.creator:
            try:
                creator_name = random_playlist.creator.username
            except AttributeError:
                pass

        return Response(
            {
                "playlist_title": random_playlist.title or "추천 플레이리스트",
                "playlist_creator": creator_name,
                "count": len(recommended_movies),
                "movies": recommended_movies,
            }
        )

    except Exception as e:
        print(f"Error in recommend_movies: {str(e)}")  # 서버 로그에 에러 출력
        return Response(
            {
                "playlist_title": "추천 플레이리스트",
                "playlist_creator": "시스템",
                "count": 0,
                "movies": [],
            }
        )


# 박스오피스
@api_view(["GET"])
@permission_classes([AllowAny])
def daily_boxoffice(request):
    """일간 박스오피스 영화 목록"""
    try:
        # 1. 박스오피스 플레이리스트 가져오기
        playlist = Playlist.objects.filter(playlist_type="BOXOFFICE").first()
        if not playlist:
            playlist = Playlist.objects.create(
                title="박스오피스", playlist_type="BOXOFFICE"
            )

        # 2. 박스오피스 데이터 가져오기 (영화진흥위원회)
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")
        kobis_response = requests.get(
            KOBIS_BASE_URL, params={"key": KOBIS_API_KEY, "targetDt": yesterday}
        ).json()

        # 3. 기존 영화 제거하고 새로운 영화 추가
        playlist.movies.clear()
        boxoffice_movies = []

        for movie in kobis_response["boxOfficeResult"]["dailyBoxOfficeList"]:
            movie_found = False
            original_title = movie["movieNm"]

            # 제목 변형 목록 생성
            title_variations = modify_title(original_title)

            # 각 제목 변형에 대해 TMDB 검색 시도
            for title in title_variations:
                if movie_found:
                    break

                tmdb_response = requests.get(
                    f"{TMDB_BASE_URL}/search/movie",
                    params={
                        "api_key": TMDB_API_KEY,
                        "query": title,
                        "language": "ko-KR",
                    },
                ).json()

                if tmdb_response.get("results"):
                    movie_found = True
                    tmdb_data = tmdb_response["results"][0]

                    # Movie 객체 생성/업데이트
                    movie_obj, _ = Movie.objects.get_or_create(
                        movie_id=tmdb_data["id"],
                        defaults={
                            "title": original_title,  # 원본 제목 사용
                            "overview": tmdb_data.get("overview", ""),
                            "poster_path": tmdb_data.get("poster_path"),
                            "vote_average": tmdb_data.get("vote_average", 0),
                            "release_date": datetime.strptime(
                                tmdb_data.get("release_date") or "2024-01-01",
                                "%Y-%m-%d",
                            ).date(),
                        },
                    )

                    # 플레이리스트에 영화 추가
                    playlist.movies.add(movie_obj)

                    # 응답용 데이터 추가
                    boxoffice_movies.append(
                        {
                            "rank": movie["rank"],
                            "movie_id": movie_obj.movie_id,  # movie_id 추가
                            "title": movie_obj.title,
                            "poster": (
                                f"https://image.tmdb.org/t/p/w500{movie_obj.poster_path}"
                                if movie_obj.poster_path
                                else "포스터가 준비중입니다"
                            ),
                            "overview": movie_obj.overview,
                            "vote_average": round(movie_obj.vote_average, 1),
                            "release_date": movie_obj.release_date,
                        }
                    )

            # 모든 제목 변형으로 검색해도 찾지 못한 경우
            if not movie_found:
                boxoffice_movies.append(
                    {
                        "rank": movie["rank"],
                        "movie_id": None,  # movie_id를 None으로 설정
                        "title": original_title,
                        "poster": None,
                        "overview": "정보를 찾을 수 없습니다.",
                        "vote_average": 0,
                        "release_date": datetime.now().date(),
                    }
                )

        return Response(boxoffice_movies)

    except Exception as e:
        return Response({"error": str(e)}, status=500)


# 단편 영화(점심시간)
@api_view(["GET"])
@permission_classes([AllowAny])
def short_movies(request):
    """30분 이하의 단편 영화 목록을 제공하는 API"""
    page = int(request.GET.get("page", 1))

    # 1. 기존 단편영화 플레이리스트 확인
    playlist = Playlist.objects.filter(
        playlist_type="SHORT", title="단편영화 (점심시간)"
    ).first()

    # 2. 플레이리스트가 없거나 영화가 없는 경우 TMDB에서 데이터 가져오기
    if not playlist or not playlist.movies.exists():
        # 2-1. 플레이리스트 생성
        playlist = Playlist.objects.create(
            title="단편영화 (점심시간)",
            description="30분 이하로 즐길 수 있는 단편영화 모음",
            playlist_type="SHORT",
            creator=request.user if request.user.is_authenticated else None,
        )

        # 2-2. TMDB에서 영화 검색
        translator = GoogleTranslator(source="en", target="ko")
        found_movies = []

        response = requests.get(
            f"{TMDB_BASE_URL}/search/movie",
            params={
                "api_key": TMDB_API_KEY,
                "language": "ko-KR",
                "query": "short film",
                "page": page,
                "include_adult": False,
            },
        )

        for movie_data in response.json().get("results", []):
            # 영화 상세 정보 가져오기
            detail = requests.get(
                f"{TMDB_BASE_URL}/movie/{movie_data['id']}",
                params={"api_key": TMDB_API_KEY, "language": "ko-KR"},
            ).json()

            runtime = detail.get("runtime", 0)
            if 0 < runtime <= 30:
                # 줄거리 번역
                overview = movie_data.get("overview") or detail.get("overview", "")
                if overview and not any(0xAC00 <= ord(c) <= 0xD7A3 for c in overview):
                    try:
                        overview = translator.translate(overview, dest="ko").text
                    except:
                        overview = "줄거리 정보가 없습니다."

                # 영화 저장
                movie = Movie.objects.create(
                    movie_id=movie_data["id"],
                    title=movie_data["title"],
                    overview=overview,
                    poster_path=movie_data.get("poster_path"),
                    release_date=datetime.strptime(
                        movie_data["release_date"], "%Y-%m-%d"
                    ).date(),
                    vote_average=movie_data.get("vote_average", 0),
                    runtime=runtime,
                    playlist_order=len(found_movies),
                )

                # 플레이리스트에 추가
                playlist.movies.add(movie)
                found_movies.append(movie)

                if len(found_movies) >= 10:
                    break

    # 3. 저장된 영화 목록 반환
    movies = playlist.movies.all()
    start_idx = (page - 1) * 10
    end_idx = start_idx + 10
    movies_page = movies[start_idx:end_idx]

    return Response(
        {
            "current_page": page,
            "total_count": movies.count(),
            "movies": [
                {
                    "id": movie.movie_id,
                    "title": movie.title,
                    "release_date": movie.release_date,
                    "runtime": movie.runtime,
                    "overview": movie.overview,
                    "vote_average": (
                        round(movie.vote_average, 1) if movie.vote_average else 0
                    ),
                    "poster": (
                        f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                        if movie.poster_path
                        else None
                    ),
                }
                for movie in movies_page
            ],
        }
    )


# 평점순 플레이리스트
@api_view(["GET"])
@permission_classes([AllowAny])
def top_rated_movies(request):
    """TMDB 평점이 높은 영화 목록을 제공하는 API"""

    try:
        # 1. 평점순 플레이리스트 확인 또는 생성
        playlist = Playlist.objects.filter(
            playlist_type="TOP_RATED", title="평점순 영화"
        ).first()

        if not playlist:
            playlist = Playlist.objects.create(
                title="평점순 영화",
                description="TMDB 평점이 높은 영화 목록",
                playlist_type="TOP_RATED",
                creator=request.user if request.user.is_authenticated else None,
            )

        # 2. 업데이트 필요 여부 확인
        needs_update = False
        if not playlist.movies.exists():
            needs_update = True
        else:
            # 마지막 업데이트가 하루 이상 지났으면 업데이트
            today = datetime.now()
            if (today - playlist.updated_at.replace(tzinfo=None)).days >= 1:
                needs_update = True

        # 3. 업데이트가 필요한 경우 TMDB에서 새로운 데이터 가져오기
        if needs_update:
            # 기존 영화들 제거
            playlist.movies.clear()

            # TMDB API 호출
            response = requests.get(
                "https://api.themoviedb.org/3/movie/top_rated",
                params={
                    "api_key": TMDB_API_KEY,
                    "language": "ko-KR",
                    "region": "KR",
                    "page": 1,
                    "vote_count.gte": 1000,
                },
            )

            if response.status_code != 200:
                return Response(
                    {
                        "error": f"TMDB API 오류 (상태 코드: {response.status_code})",
                        "detail": response.json(),
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

            movies_data = response.json().get("results", [])
            if not movies_data:
                return Response(
                    {"error": "TMDB API에서 영화 데이터를 받아오지 못했습니다."},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

            # 영화 데이터 저장 및 플레이리스트에 추가
            for idx, movie_data in enumerate(movies_data):
                try:
                    movie, created = Movie.objects.update_or_create(
                        movie_id=movie_data["id"],
                        defaults={
                            "title": movie_data["title"],
                            "overview": movie_data.get(
                                "overview", "줄거리 정보가 없습니다."
                            ),
                            "poster_path": movie_data.get("poster_path"),
                            "release_date": datetime.strptime(
                                movie_data.get("release_date", "1900-01-01"), "%Y-%m-%d"
                            ).date(),
                            "vote_average": movie_data.get("vote_average", 0),
                            "vote_count": movie_data.get("vote_count", 0),
                            "playlist_order": idx,
                        },
                    )
                    playlist.movies.add(movie)
                except Exception as e:
                    print(f"영화 데이터 처리 중 오류 발생: {str(e)}")
                    print(f"문제가 된 영화 데이터: {movie_data}")
                    continue

            playlist.save()

        # 4. 영화 목록 반환
        movies = playlist.movies.all().order_by("playlist_order")
        movies_list = []

        for idx, movie in enumerate(movies):
            movies_list.append(
                {
                    "id": movie.movie_id,
                    "title": movie.title,
                    "release_date": movie.release_date,
                    "overview": movie.overview,
                    "poster": (
                        f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                        if movie.poster_path
                        else None
                    ),
                    "vote_average": (
                        round(movie.vote_average, 1) if movie.vote_average else 0
                    ),
                    "vote_count": movie.vote_count,
                    "rank": idx + 1,
                }
            )

        return Response(movies_list)

    except Exception as e:
        print(f"예상치 못한 오류 발생: {str(e)}")
        return Response(
            {
                "error": "영화 데이터를 가져오는 중 오류가 발생했습니다.",
                "detail": str(e),
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


# 신작 리스트
@api_view(["GET"])
@permission_classes([AllowAny])
def new_movies(request):
    """최근 한달 전후의 신작 영화 목록을 제공하는 API"""

    # 1. 신작 플레이리스트 확인 또는 생성
    playlist = Playlist.objects.filter(playlist_type="NEW", title="신작 영화").first()

    if not playlist:
        playlist = Playlist.objects.create(
            title="신작 영화",
            description="최근 한달 전후의 신작 영화 목록",
            playlist_type="NEW",
            creator=request.user if request.user.is_authenticated else None,
        )

    # 2. 날짜 설정
    today = datetime.now()
    one_month_ago = today - timedelta(days=30)
    one_month_later = today

    # 3. 기존 플레이리스트의 영화가 오래되었는지 확인
    needs_update = False
    if not playlist.movies.exists():
        needs_update = True
    else:
        # 마지막 업데이트가 하루 이상 지났으면 업데이트
        if (today - playlist.updated_at.replace(tzinfo=None)).days >= 1:
            needs_update = True

    # 4. 업데이트가 필요한 경우 TMDB에서 새로운 데이터 가져오기
    if needs_update:
        # 기존 영화들 제거
        playlist.movies.clear()

        response = requests.get(
            "https://api.themoviedb.org/3/discover/movie",
            params={
                "api_key": TMDB_API_KEY,
                "language": "ko-KR",
                "region": "KR",
                "release_date.gte": one_month_ago.strftime("%Y-%m-%d"),
                "release_date.lte": one_month_later.strftime("%Y-%m-%d"),
                "sort_by": "release_date.desc",
            },
        )

        if response.status_code == 200:
            movies_data = response.json().get("results", [])

            for idx, movie_data in enumerate(movies_data):
                if movie_data.get("release_date"):
                    # 영화 데이터 저장 또는 업데이트
                    movie, created = Movie.objects.update_or_create(
                        movie_id=movie_data["id"],
                        defaults={
                            "title": movie_data["title"],
                            "overview": movie_data.get(
                                "overview", "줄거리 정보가 없습니다."
                            ),
                            "poster_path": movie_data.get("poster_path"),
                            "release_date": datetime.strptime(
                                movie_data["release_date"], "%Y-%m-%d"
                            ).date(),
                            "vote_average": movie_data.get("vote_average", 0),
                            "playlist_order": idx,
                        },
                    )

                    # 플레이리스트에 영화 추가
                    playlist.movies.add(movie)

            # 플레이리스트 업데이트 시간 갱신
            playlist.save()

    # 5. 영화 목록 반환
    movies_list = [
        {
            "id": movie.movie_id,
            "title": movie.title,
            "release_date": movie.release_date,
            "overview": movie.overview,
            "poster": (
                f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                if movie.poster_path
                else None
            ),
            "vote_average": round(movie.vote_average, 1) if movie.vote_average else 0,
            "status": (
                "상영중"
                if one_month_ago.date() <= movie.release_date <= today.date()
                else "개봉예정"
            ),
        }
        for movie in playlist.movies.all()
    ]

    return Response(movies_list)


GENRE_IDS = {
    "comedy": 35,
    "romance": 10749,
    "action": 28,
    "documentary": 99,
    "music": 10402,
    "drama": 18,
}


# 단일 장르 개봉 예정 영화
@api_view(["GET"])
@permission_classes([AllowAny])
def new_movies_by_genre(request, genre):
    """특정 장르의 개봉 예정 영화 목록 조회"""

    # 1. 장르 확인
    if genre not in GENRE_IDS:
        return Response({"error": "지원하지 않는 장르입니다."}, status=400)

    # 2. 플레이리스트 확인 또는 생성
    playlist = Playlist.objects.filter(
        playlist_type="NEW_GENRE", title=f"장르별 신작: {genre}"
    ).first()

    if not playlist:
        playlist = Playlist.objects.create(
            title=f"장르별 신작: {genre}",
            playlist_type="NEW_GENRE",
            creator=request.user if request.user.is_authenticated else None,
        )

    # 3. TMDB에서 영화 가져오기
    today = datetime.now()

    response = requests.get(
        "https://api.themoviedb.org/3/discover/movie",
        params={
            "api_key": TMDB_API_KEY,
            "language": "ko-KR",
            "region": "KR",
            "release_date.gte": today.strftime("%Y-%m-%d"),
            "release_date.lte": (today + timedelta(days=90)).strftime("%Y-%m-%d"),
            "sort_by": "popularity.desc",
            "with_genres": GENRE_IDS[genre],
        },
    )

    if response.status_code == 200:
        # 기존 영화 제거
        playlist.movies.clear()

        # 새로운 영화 추가
        for idx, movie_data in enumerate(response.json().get("results", [])):
            if movie_data.get("release_date"):
                # create 대신 get_or_create 사용
                movie, _ = Movie.objects.get_or_create(
                    movie_id=movie_data["id"],
                    defaults={
                        "title": movie_data["title"],
                        "overview": movie_data.get(
                            "overview", "줄거리 정보가 없습니다."
                        ),
                        "poster_path": movie_data.get("poster_path"),
                        "release_date": datetime.strptime(
                            movie_data["release_date"], "%Y-%m-%d"
                        ).date(),
                        "vote_average": movie_data.get("vote_average", 0),
                        "playlist_order": idx,
                    },
                )
                playlist.movies.add(movie)

    # 4. 영화 목록 반환
    movies = [
        {
            "id": movie.movie_id,
            "title": movie.title,
            "release_date": movie.release_date,
            "overview": movie.overview,
            "poster": (
                f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                if movie.poster_path
                else "포스터가 준비되지 않았습니다"
            ),
            "vote_average": round(movie.vote_average, 1) if movie.vote_average else 0,
            "status": "개봉 예정",
        }
        for movie in playlist.movies.all().order_by("playlist_order")
    ]

    return Response(movies)


# 개봉 예정 영화(공포,미스테리,스릴러,범죄)
@api_view(["GET"])
@permission_classes([AllowAny])
def new_thriller_movies(request):
    """공포/미스테리/스릴러/범죄 장르의 개봉 예정 영화 목록 조회"""
    # 1. 플레이리스트 확인 또는 생성
    playlist = Playlist.objects.filter(
        playlist_type="NEW_THRILLER", title="스릴러 신작 영화"
    ).first()

    if not playlist:
        playlist = Playlist.objects.create(
            title="스릴러 신작 영화",
            description="공포/미스테리/스릴러/범죄 장르의 개봉 예정작",
            playlist_type="NEW_THRILLER",
            creator=request.user if request.user.is_authenticated else None,
        )

    # 2. TMDB API 호출 준비
    today = datetime.now().strftime("%Y-%m-%d")
    three_months = (datetime.now() + timedelta(days=90)).strftime("%Y-%m-%d")

    genre_ids = {"공포": 27, "미스테리": 9648, "스릴러": 53, "범죄": 80}

    # 3. 영화 데이터 수집 및 저장
    playlist.movies.clear()  # 기존 영화 제거

    for genre_name, genre_id in genre_ids.items():
        response = requests.get(
            "https://api.themoviedb.org/3/discover/movie",
            params={
                "api_key": TMDB_API_KEY,
                "language": "ko-KR",
                "region": "KR",
                "release_date.gte": today,
                "release_date.lte": three_months,
                "with_genres": genre_id,
                "sort_by": "popularity.desc",
            },
        )

        if response.status_code == 200:
            for movie_data in response.json().get("results", []):
                if not movie_data.get("release_date"):
                    continue

                # 영화 저장 또는 가져오기
                movie, _ = Movie.objects.get_or_create(
                    movie_id=movie_data["id"],
                    defaults={
                        "title": movie_data["title"],
                        "overview": movie_data.get(
                            "overview", "줄거리 정보가 없습니다."
                        ),
                        "poster_path": movie_data.get("poster_path"),
                        "release_date": datetime.strptime(
                            movie_data["release_date"], "%Y-%m-%d"
                        ).date(),
                        "vote_average": movie_data.get("vote_average", 0),
                    },
                )

                # 플레이리스트에 추가
                playlist.movies.add(movie)

    # 4. 영화 목록 반환
    movies = [
        {
            "id": movie.movie_id,
            "title": movie.title,
            "release_date": movie.release_date,
            "overview": movie.overview,
            "poster": (
                f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                if movie.poster_path
                else "포스터가 준비되지 않았습니다"
            ),
            "vote_average": round(movie.vote_average, 1) if movie.vote_average else 0,
            "status": "개봉 예정",
        }
        for movie in playlist.movies.all().order_by("-release_date")
    ]

    return Response(movies)


# 개봉 예정 영화(판타지,SF)
@api_view(["GET"])
@permission_classes([AllowAny])
def new_fantasy_movies(request):
    """판타지/SF 장르의 개봉 예정 영화 목록 조회"""
    # 1. 플레이리스트 확인 또는 생성
    playlist = Playlist.objects.filter(playlist_type="NEW_FANTASY").first()
    if not playlist:
        playlist = Playlist.objects.create(
            title="판타지/SF 신작 영화", playlist_type="NEW_FANTASY"
        )

    # 2. TMDB API로 영화 가져오기
    today = datetime.now()
    response = requests.get(
        "https://api.themoviedb.org/3/discover/movie",
        params={
            "api_key": TMDB_API_KEY,
            "language": "ko-KR",
            "region": "KR",
            "release_date.gte": today.strftime("%Y-%m-%d"),
            "release_date.lte": (today + timedelta(days=90)).strftime("%Y-%m-%d"),
            "with_genres": "14|878",  # 판타지(14) 또는 SF(878)
            "sort_by": "popularity.desc",
        },
    )

    # 3. 영화 저장 및 플레이리스트 업데이트
    if response.status_code == 200:
        # 기존 영화 제거
        playlist.movies.clear()

        # 새 영화 추가
        for movie_data in response.json().get("results", []):
            if movie_data.get("release_date"):
                movie, _ = Movie.objects.get_or_create(
                    movie_id=movie_data["id"],
                    defaults={
                        "title": movie_data["title"],
                        "overview": movie_data.get(
                            "overview", "줄거리 정보가 없습니다."
                        ),
                        "poster_path": movie_data.get("poster_path"),
                        "release_date": datetime.strptime(
                            movie_data["release_date"], "%Y-%m-%d"
                        ).date(),
                        "vote_average": movie_data.get("vote_average", 0),
                    },
                )
                playlist.movies.add(movie)

    # 4. 영화 목록 반환
    movies = [
        {
            "id": movie.movie_id,
            "title": movie.title,
            "release_date": movie.release_date,
            "overview": movie.overview,
            "poster": (
                f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                if movie.poster_path
                else "포스터가 준비되지 않았습니다"
            ),
            "vote_average": round(movie.vote_average, 1) if movie.vote_average else 0,
            "status": "개봉 예정",
        }
        for movie in playlist.movies.all().order_by("-release_date")
    ]

    return Response(movies)


# 개봉 예정 영화(전쟁, 역사)
@api_view(["GET"])
@permission_classes([AllowAny])
def new_war_movies(request):
    """전쟁/역사 장르의 개봉 예정 영화 목록 조회"""
    # 1. 플레이리스트 확인 또는 생성
    playlist = Playlist.objects.filter(playlist_type="NEW_WAR").first()
    if not playlist:
        playlist = Playlist.objects.create(
            title="전쟁/역사 신작 영화", playlist_type="NEW_WAR"
        )

    # 2. TMDB API로 영화 가져오기
    today = datetime.now()
    response = requests.get(
        "https://api.themoviedb.org/3/discover/movie",
        params={
            "api_key": TMDB_API_KEY,
            "language": "ko-KR",
            "region": "KR",
            "release_date.gte": today.strftime("%Y-%m-%d"),
            "release_date.lte": (today + timedelta(days=90)).strftime("%Y-%m-%d"),
            "with_genres": "10752|36",  # 전쟁(10752) 또는 역사(36)
            "sort_by": "popularity.desc",
        },
    )

    # 3. 영화 저장 및 플레이리스트 업데이트
    if response.status_code == 200:
        # 기존 영화 제거
        playlist.movies.clear()

        # 새 영화 추가
        for movie_data in response.json().get("results", []):
            if movie_data.get("release_date"):
                movie, _ = Movie.objects.get_or_create(
                    movie_id=movie_data["id"],
                    defaults={
                        "title": movie_data["title"],
                        "overview": movie_data.get(
                            "overview", "줄거리 정보가 없습니다."
                        ),
                        "poster_path": movie_data.get("poster_path"),
                        "release_date": datetime.strptime(
                            movie_data["release_date"], "%Y-%m-%d"
                        ).date(),
                        "vote_average": movie_data.get("vote_average", 0),
                    },
                )
                playlist.movies.add(movie)

    # 4. 영화 목록 반환
    movies = [
        {
            "id": movie.movie_id,
            "title": movie.title,
            "release_date": movie.release_date,
            "overview": movie.overview,
            "poster": (
                f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                if movie.poster_path
                else "포스터가 준비되지 않았습니다"
            ),
            "vote_average": round(movie.vote_average, 1) if movie.vote_average else 0,
            "status": "개봉 예정",
        }
        for movie in playlist.movies.all().order_by("-release_date")
    ]

    return Response(movies)


# 개봉 예정 영화(애니메이션, 모험)
@api_view(["GET"])
@permission_classes([AllowAny])
def new_animation_movies(request):
    """애니메이션/모험 장르의 개봉 예정 영화 목록 조회"""
    # 1. 플레이리스트 확인 또는 생성
    playlist = Playlist.objects.filter(playlist_type="NEW_ANIMATION").first()
    if not playlist:
        playlist = Playlist.objects.create(
            title="애니메이션/모험 신작 영화", playlist_type="NEW_ANIMATION"
        )

    # 2. TMDB API로 영화 가져오기
    today = datetime.now()
    response = requests.get(
        "https://api.themoviedb.org/3/discover/movie",
        params={
            "api_key": TMDB_API_KEY,
            "language": "ko-KR",
            "region": "KR",
            "release_date.gte": today.strftime("%Y-%m-%d"),
            "release_date.lte": (today + timedelta(days=90)).strftime("%Y-%m-%d"),
            "with_genres": "16|12",  # 애니메이션(16) 또는 모험(12)
            "sort_by": "popularity.desc",
        },
    )

    # 3. 영화 저장 및 플레이리스트 업데이트
    if response.status_code == 200:
        # 기존 영화 제거
        playlist.movies.clear()

        # 새 영화 추가
        for movie_data in response.json().get("results", []):
            if movie_data.get("release_date"):
                movie, _ = Movie.objects.get_or_create(
                    movie_id=movie_data["id"],
                    defaults={
                        "title": movie_data["title"],
                        "overview": movie_data.get(
                            "overview", "줄거리 정보가 없습니다."
                        ),
                        "poster_path": movie_data.get("poster_path"),
                        "release_date": datetime.strptime(
                            movie_data["release_date"], "%Y-%m-%d"
                        ).date(),
                        "vote_average": movie_data.get("vote_average", 0),
                    },
                )
                playlist.movies.add(movie)

    # 4. 영화 목록 반환
    movies = [
        {
            "id": movie.movie_id,
            "title": movie.title,
            "release_date": movie.release_date,
            "overview": movie.overview,
            "poster": (
                f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                if movie.poster_path
                else "포스터가 준비되지 않았습니다"
            ),
            "vote_average": round(movie.vote_average, 1) if movie.vote_average else 0,
            "status": "개봉 예정",
        }
        for movie in playlist.movies.all().order_by("-release_date")
    ]

    return Response(movies)


# 오늘 날씨 영화 추천
@api_view(["GET"])
@permission_classes([AllowAny])
def daily_weather_movies(request):
    """현재 날씨에 맞는 두 장르의 영화 추천"""
    try:
        # 1. 날씨 확인
        weather = requests.get(
            "http://api.openweathermap.org/data/2.5/weather",
            params={"q": "Seoul", "appid": WEATHER_API_KEY, "units": "metric"},
        ).json()

        weather_type = weather["weather"][0]["main"]
        temperature = weather["main"]["temp"]

        # 2. 날씨별 장르 선택 (각 날씨마다 2개 장르의 영화 2개씩)
        genre_pairs = {
            "Clear": ([35], [12]),  # 맑음: (코미디), (모험)
            "Clouds": ([9648], [80]),  # 흐림: (미스터리), (범죄)
            "Rain": ([10749], [18]),  # 비: (로맨스), (드라마)
            "Snow": ([14], [878]),  # 눈: (판타지), (SF)
        }.get(
            weather_type, ([28], [35])
        )  # 기본: (액션), (코미디)

        # 3. 플레이리스트 가져오기
        playlist = Playlist.objects.filter(
            playlist_type="WEATHER", weather_type=weather_type
        ).first()

        if not playlist:
            playlist = Playlist.objects.create(
                title=f"날씨별 추천: {weather_type}",
                playlist_type="WEATHER",
                weather_type=weather_type,
            )

        # 4. 두 장르별로 영화 가져오기
        playlist.movies.clear()
        selected_movies = []

        for genre_id in genre_pairs:  # 각 장르별로 반복
            response = requests.get(
                "https://api.themoviedb.org/3/discover/movie",
                params={
                    "api_key": TMDB_API_KEY,
                    "language": "ko-KR",
                    "with_genres": ",".join(map(str, genre_id)),
                    "sort_by": "popularity.desc",
                },
            )

            if response.status_code == 200:
                # 각 장르당 2개씩 랜덤 선택
                movies = response.json()["results"][:6]
                if movies:
                    selected = random.sample(movies, min(2, len(movies)))
                    selected_movies.extend(selected)

        # 5. 선택된 영화 저장
        for movie_data in selected_movies:
            movie, _ = Movie.objects.get_or_create(
                movie_id=movie_data["id"],
                defaults={
                    "title": movie_data["title"],
                    "overview": movie_data.get("overview", "줄거리 정보가 없습니다."),
                    "poster_path": movie_data.get("poster_path"),
                    "release_date": datetime.strptime(
                        movie_data["release_date"], "%Y-%m-%d"
                    ).date(),
                    "vote_average": movie_data.get("vote_average", 0),
                },
            )
            playlist.movies.add(movie)

        # 6. 응답 데이터
        weather_messages = {
            "Clear": "맑은 날엔 코미디와 모험 영화!",
            "Clouds": "흐린 날엔 미스터리와 범죄 영화!",
            "Rain": "비 오는 날엔 로맨스와 드라마!",
            "Snow": "눈 오는 날엔 판타지와 SF 영화!",
        }

        return Response(
            {
                "weather": {
                    "condition": weather_type,
                    "temperature": f"{temperature}°C",
                },
                "message": weather_messages.get(
                    weather_type, "오늘은 이런 영화 어때요?"
                ),
                "movies": [
                    {
                        "id": movie.movie_id,
                        "title": movie.title,
                        "poster": (
                            f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                            if movie.poster_path
                            else None
                        ),
                        "overview": movie.overview,
                        "rating": round(movie.vote_average, 1),
                        "release_date": movie.release_date,
                    }
                    for movie in playlist.movies.all()
                ],
            }
        )

    except Exception as e:
        return Response({"error": str(e)}, status=500)


# 날씨별 영화(장르)추천
@api_view(["GET"])
@permission_classes([AllowAny])
def weather_movies(request, weather):
    """특정 날씨에 맞는 영화 추천"""
    try:
        # 1. 날씨별 장르 매핑
        weather_data = {
            "clear": {
                "genres": [35, 12],
                "message": "맑은 날엔 코미디와 모험 영화!",
            },  # 코미디, 모험
            "clouds": {
                "genres": [9648, 80],
                "message": "흐린 날엔 미스터리와 범죄 영화!",
            },  # 미스터리, 범죄
            "rain": {
                "genres": [10749, 18],
                "message": "비 오는 날엔 로맨스와 드라마!",
            },  # 로맨스, 드라마
            "snow": {
                "genres": [14, 878],
                "message": "눈 오는 날엔 판타지와 SF 영화!",
            },  # 판타지, SF
            "drizzle": {
                "genres": [10402, 10749],
                "message": "이슬비에는 음악과 로맨스 영화!",
            },  # 음악, 로맨스
            "thunderstorm": {
                "genres": [27, 53],
                "message": "천둥번개가 칠 땐 공포와 스릴러 영화!",
            },  # 공포, 스릴러
            "mist": {
                "genres": [9648, 27],
                "message": "안개 낀 날엔 미스터리와 공포 영화!",
            },  # 미스터리, 공포
            "dust": {
                "genres": [28, 37],
                "message": "흙먼지 날리는 날엔 액션과 서부 영화!",
            },  # 액션, 서부
        }

        if weather.lower() not in weather_data:
            return Response({"error": "지원하지 않는 날씨입니다."}, status=400)

        # 2. 플레이리스트 가져오기 또는 생성
        playlist = Playlist.objects.filter(
            playlist_type="WEATHER_DETAIL", weather_type=weather.upper()
        ).first()

        if not playlist:
            playlist = Playlist.objects.create(
                title=f"날씨별 추천: {weather}",
                playlist_type="WEATHER_DETAIL",
                weather_type=weather.upper(),
            )

        # 3. TMDB에서 영화 가져오기
        response = requests.get(
            "https://api.themoviedb.org/3/discover/movie",
            params={
                "api_key": settings.TMDB_API_KEY,
                "language": "ko-KR",
                "with_genres": ",".join(
                    map(str, weather_data[weather.lower()]["genres"])
                ),
                "sort_by": "popularity.desc",
                "vote_average.gte": 7.0,
            },
        )

        if response.status_code == 200:
            # 기존 영화 제거하고 새로운 영화 추가
            playlist.movies.clear()

            # 상위 8개 중 4개 랜덤 선택
            movies = random.sample(response.json()["results"][:8], 4)

            for movie_data in movies:
                movie, _ = Movie.objects.get_or_create(
                    movie_id=movie_data["id"],
                    defaults={
                        "title": movie_data["title"],
                        "overview": movie_data.get(
                            "overview", "줄거리 정보가 없습니다."
                        ),
                        "poster_path": movie_data.get("poster_path"),
                        "release_date": datetime.strptime(
                            movie_data["release_date"], "%Y-%m-%d"
                        ).date(),
                        "vote_average": movie_data.get("vote_average", 0),
                    },
                )
                playlist.movies.add(movie)

        # 4. 응답 데이터
        return Response(
            {
                "message": weather_data[weather.lower()]["message"],
                "movies": [
                    {
                        "id": movie.movie_id,
                        "title": movie.title,
                        "poster": (
                            f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                            if movie.poster_path
                            else None
                        ),
                        "overview": movie.overview,
                        "rating": round(movie.vote_average, 1),
                        "release_date": movie.release_date,
                    }
                    for movie in playlist.movies.all()
                ],
            }
        )

    except Exception as e:
        return Response({"error": str(e)}, status=500)


# 배우 전체 리스트
@api_view(["GET"])
def actors(request):
    """인기 배우 목록 조회"""
    api_key = TMDB_API_KEY
    page = request.GET.get("page", 1)

    url = f"https://api.themoviedb.org/3/person/popular?api_key={api_key}&language=ko-KR&page={page}"

    try:
        response = requests.get(url)
        data = response.json()

        actors = []
        for actor_data in data["results"]:
            actor, created = Actor.objects.get_or_create(
                actor_id=actor_data["id"],
                defaults={
                    "name": actor_data["name"],
                    "profile_path": actor_data.get("profile_path"),
                },
            )

            serializer = ActorSerializer(actor, context={"request": request})
            actors.append(serializer.data)

        return Response(
            {"actors": actors, "page": data["page"], "total_pages": data["total_pages"]}
        )
    except:
        return Response({"error": "배우 목록을 불러오는데 실패했습니다."}, status=400)


#  배우 출연작
@api_view(["GET"])
def actor_movies(request, actor_id):
    api_key = TMDB_API_KEY

    try:
        # 배우 기본 정보
        actor = get_object_or_404(Actor, actor_id=actor_id)
        serializer = ActorSerializer(actor, context={"request": request})

        # 출연작 정보 가져오기
        movies_url = f"https://api.themoviedb.org/3/person/{actor_id}/movie_credits?api_key={api_key}&language=ko-KR"
        response = requests.get(movies_url)
        data = response.json()

        # 출연작 정보 처리
        movies = []
        for movie in data.get("cast", []):
            if movie.get("release_date"):  # 개봉일이 있는 영화만
                movies.append(
                    {
                        "movie_id": movie["id"],
                        "title": movie["title"],
                        "poster_path": movie.get("poster_path"),
                        "release_date": movie.get("release_date"),
                        "character": movie.get("character", ""),
                        "vote_average": movie.get("vote_average", 0),
                    }
                )

        # 개봉일 기준 정렬
        movies.sort(key=lambda x: x["release_date"], reverse=True)

        return Response({"actor": serializer.data, "movies": movies})
    except:
        return Response({"error": "출연작 정보를 불러오는데 실패했습니다."}, status=400)


# 배우 좋아요 기능
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def toggle_like_actor(request, actor_id):
    actor = get_object_or_404(Actor, actor_id=actor_id)

    if request.user in actor.like_users.all():
        actor.like_users.remove(request.user)
        is_liked = False
    else:
        actor.like_users.add(request.user)
        is_liked = True

    return Response(
        {
            "is_liked": is_liked,
        }
    )


# 유저가 좋아요한 배우 리스트
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def liked_actors(request):
    actors = Actor.objects.filter(likes=request.user)
    serializer = ActorSerializer(actors, many=True)

    return Response({"count": len(actors), "actors": serializer.data})


# 플레이 리스트 좋아요 기능
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def toggle_like_playlist(request, playlist_id):
    """플레이리스트 좋아요 토글"""
    playlist = get_object_or_404(Playlist, id=playlist_id)

    if request.user in playlist.like_users.all():
        playlist.like_users.remove(request.user)
        is_liked = False
    else:
        playlist.like_users.add(request.user)
        is_liked = True

    return Response({"is_liked": is_liked, "like_count": playlist.like_users.count()})


# 유저가 좋아요한 플레이리스트 목록
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def liked_playlists(request):
    playlists = Playlist.objects.filter(like_users=request.user)

    return Response(
        {
            "count": len(playlists),
            "playlists": [
                {
                    "id": playlist.id,
                    "title": playlist.title,
                    "playlist_type": playlist.playlist_type,
                    "weather_type": playlist.weather_type,
                    "movie_count": playlist.movies.count(),
                    "created_at": playlist.created_at,
                    "movies": [
                        {
                            "id": movie.movie_id,
                            "title": movie.title,
                            "poster": (
                                f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                                if movie.poster_path
                                else "포스터가 준비되지 않았습니다"
                            ),
                            "vote_average": round(movie.vote_average, 1),
                        }
                        for movie in playlist.movies.all()[:4]
                    ],  # 미리보기용 4개만
                }
                for playlist in playlists
            ],
        }
    )


# 영화 디테일
@api_view(["GET"])
def movie_detail(request, movie_id):
    try:
        # 1. TMDB 영화 정보 가져오기
        response = requests.get(
            f"{TMDB_BASE_URL}/movie/{movie_id}",
            params={"api_key": TMDB_API_KEY, "language": "ko-KR"},
        )

        if response.status_code != 200:
            return Response({"error": "영화를 찾을 수 없습니다."}, status=404)

        movie_data = response.json()

        # 2. Movie 모델에 저장
        movie, _ = Movie.objects.get_or_create(
            movie_id=movie_id,
            defaults={
                "title": movie_data["title"],
                "overview": movie_data.get("overview", "줄거리 정보가 없습니다."),
                "poster_path": movie_data.get("poster_path"),
                "release_date": datetime.strptime(
                    movie_data.get("release_date", "2024-01-01"), "%Y-%m-%d"
                ).date(),
                "vote_average": movie_data.get("vote_average", 0),
            },
        )

        # 3. 응답 데이터 구성
        movie_info = {
            "id": movie.movie_id,
            "title": movie.title,
            "original_title": movie_data["original_title"],
            "overview": movie.overview,
            "release_date": movie.release_date,
            "runtime": movie_data.get("runtime"),
            "vote_average": round(movie.vote_average, 1),
            "genres": [genre["name"] for genre in movie_data.get("genres", [])],
            "poster": (
                f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                if movie.poster_path
                else "포스터가 준비되지 않았습니다"
            ),
        }

        # 4. 선택적으로 추가 정보 가져오기
        # 스틸컷
        images_response = requests.get(
            f"{TMDB_BASE_URL}/movie/{movie_id}/images", params={"api_key": TMDB_API_KEY}
        )
        if images_response.status_code == 200:
            movie_info["stills"] = [
                f"https://image.tmdb.org/t/p/original{img['file_path']}"
                for img in images_response.json().get("backdrops", [])[:5]
            ]

        # 출연진
        credits_response = requests.get(
            f"{TMDB_BASE_URL}/movie/{movie_id}/credits",
            params={"api_key": TMDB_API_KEY},
        )
        if credits_response.status_code == 200:
            movie_info["cast"] = [
                {
                    "name": actor["name"],
                    "character": actor["character"],
                    "profile_path": (
                        f"https://image.tmdb.org/t/p/w185{actor['profile_path']}"
                        if actor.get("profile_path")
                        else None
                    ),
                }
                for actor in credits_response.json().get("cast", [])[:5]
            ]

        return Response(movie_info)

    except Exception as e:
        return Response({"error": str(e)}, status=500)


# 영화 좋아요 기능
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def toggle_like_movie(request, movie_id):
    movie = get_object_or_404(Movie, movie_id=movie_id)

    if request.user in movie.like_users.all():
        movie.like_users.remove(request.user)
        is_liked = False
    else:
        movie.like_users.add(request.user)
        is_liked = True

    return Response(
        {
            "is_liked": is_liked,
        }
    )


# 유저가 좋아요한 영화 리스트
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def liked_movies(request):
    movies = Movie.objects.filter(like_users=request.user)
    serializer = MovieSerializer(movies, many=True)

    return Response({"count": len(movies), "movies": serializer.data})


# 리뷰 작성
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_review(request, movie_id):
    """영화 리뷰 작성 API"""
    # 영화 존재 여부 확인
    movie = get_object_or_404(Movie, movie_id=movie_id)

    # 이미 리뷰를 작성했는지 확인(리뷰는 한사람당 하나만 작성가능)
    if Review.objects.filter(movie=movie, user=request.user).exists():
        return Response(
            {"error": "이미 리뷰를 작성하셨습니다."}, status=status.HTTP_400_BAD_REQUEST
        )

    serializer = ReviewSerializer(data=request.data)
    if serializer.is_valid():
        # tmdb_id로 저장
        review = serializer.save(
            movie=movie, tmdb_id=movie_id, user=request.user  # tmdb_id로 저장
        )
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# 리뷰 수정, 삭제
@api_view(["PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def review_update_delete(request, review_id):
    review = get_object_or_404(Review, id=review_id)

    # 리뷰 작성자 확인
    if review.user != request.user:
        return Response({"error": "권한이 없습니다."}, status=status.HTTP_403_FORBIDDEN)

    if request.method == "PUT":
        serializer = ReviewSerializer(review, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == "DELETE":
        review.delete()
        return Response(
            {"message": "리뷰가 삭제되었습니다."}, status=status.HTTP_204_NO_CONTENT
        )


# 댓글 작성
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_comment(request, review_id):
    review = get_object_or_404(Review, id=review_id)

    serializer = CommentSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(review=review, user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# 댓글 수정 및 삭제
@api_view(["PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def comment_update_delete(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    # 댓글 작성자 확인
    if comment.user != request.user:
        return Response({"error": "권한이 없습니다."}, status=status.HTTP_403_FORBIDDEN)

    if request.method == "PUT":
        serializer = CommentSerializer(comment, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == "DELETE":
        comment.delete()
        return Response(
            {"message": "댓글이 삭제되었습니다."}, status=status.HTTP_204_NO_CONTENT
        )


# AI 리뷰 요약 API
@api_view(["GET", "POST"])
def generate_review_summary_api(request, movie_id):
    """특정 영화의 리뷰들을 AI로 요약하는 API"""
    try:
        # tmdb_id로 리뷰 조회
        reviews = Review.objects.filter(tmdb_id=movie_id)

        if not reviews.exists():
            return Response({"summary": "리뷰가 없습니다."})

        # 리뷰 텍스트 결합
        review_texts = [
            f"리뷰 {i+1}: {review.content}" for i, review in enumerate(reviews)
        ]
        combined_reviews = "\n\n".join(review_texts)

        # OpenAI API 호출
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-4-1106-preview",
            messages=[
                {
                    "role": "system",
                    "content": """
영화 리뷰 요약 전문가입니다. 해당 영화의 리뷰들을 종합적으로 분석하여 아래 형식으로 요약해주세요:

1. 전체적인 평가: 리뷰들의 전반적인 의견을 한 문단으로 요약
2. 장점 (2-3개): 리뷰어들이 공통적으로 언급한 긍정적인 요소
3. 단점 (2-3개): 리뷰어들이 지적한 아쉬운 점
4. 추천 대상: 이 영화가 특히 좋을 것 같은 관객층

객관적이고 명확한 어조로 작성하되, 리뷰어들의 의견을 균형있게 반영해주세요.""",
                },
                {
                    "role": "user",
                    "content": f"다음 영화 리뷰들을 분석하여 요약해주세요:\n\n{combined_reviews}",
                },
            ],
            max_tokens=600,
            temperature=0.2,
        )

        summary = response.choices[0].message.content.strip()

        return Response({"review_count": reviews.count(), "summary": summary})

    except Exception as e:
        return Response(
            {"error": f"오류가 발생했습니다: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


# 영화 리뷰 전체 조회
@api_view(["GET"])
def movie_reviews_with_comments(request, movie_id):
    """영화 정보와 리뷰/댓글을 조회하는 API"""
    try:
        # 영화 검색
        movie = Movie.objects.filter(movie_id=movie_id).first()

        # 영화가 없는 경우 TMDB API 호출
        if not movie:
            tmdb_url = f"{TMDB_BASE_URL}/movie/{movie_id}"
            params = {
                "api_key": TMDB_API_KEY,
                "language": "ko-KR",
            }

            response = requests.get(tmdb_url, params=params)

            if response.status_code == 200:
                data = response.json()

                movie = Movie.objects.create(
                    movie_id=movie_id,
                    title=data.get("title", ""),
                    overview=data.get("overview", ""),
                    poster_path=data.get("poster_path", ""),
                    release_date=datetime.strptime(
                        data.get("release_date", "2024-01-01"), "%Y-%m-%d"
                    ).date(),
                    vote_average=data.get("vote_average", 0),
                )
            else:
                return Response(
                    {"error": "해당 영화를 찾을 수 없습니다."},
                    status=status.HTTP_404_NOT_FOUND,
                )

        # 리뷰와 댓글 조회
        reviews = (
            Review.objects.filter(movie=movie)
            .prefetch_related("comments")
            .order_by("-created_at")
        )
        serializer = ReviewSerializer(reviews, many=True)

        response_data = {
            "movie": {
                "title": movie.title,
                "poster_path": movie.poster_path,
                "vote_average": movie.vote_average,
                "overview": movie.overview,
            },
            "reviews": serializer.data,
        }

        return Response(response_data)

    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


# 유저가 작성한 리뷰, 댓글 조회
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def user_reviews_with_comments(request):
    reviews = (
        Review.objects.filter(user=request.user)
        .select_related("movie", "user")
        .prefetch_related("comments")
        .order_by("-created_at")
    )

    comments = (
        Comment.objects.filter(user=request.user)
        .select_related("review__movie", "user")
        .order_by("-created_at")
    )

    review_serializer = ReviewWithCommentsSerializer(reviews, many=True)
    comments_serializer = CommentSerializer(comments, many=True)

    return Response(
        {"reviews": review_serializer.data, "comments": comments_serializer.data}
    )


User = get_user_model()


# 팔로우/언팔로우
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def toggle_follow(request, user_id):
    if request.user.id == user_id:
        return Response(
            {"error": "자기 자신을 팔로우할 수 없습니다."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    you = get_object_or_404(User, id=user_id)
    me = request.user

    if me.followings.filter(id=you.id).exists():
        me.followings.remove(you)
        is_following = False
    else:
        me.followings.add(you)
        is_following = True

    return Response(
        {
            "is_following": is_following,
            "followers_count": you.followers.count(),
            "followings_count": you.followings.count(),
        }
    )


# 팔로워 목록
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def follower_list(request, user_id):
    user = get_object_or_404(User, id=user_id)
    followers = user.followers.all()
    serializer = UserProfileSerializer(
        followers, many=True, context={"request": request}
    )
    return Response(serializer.data)


#  팔로잉 목록
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def following_list(request, user_id):
    user = get_object_or_404(User, id=user_id)
    followings = user.followings.all()
    serializer = UserProfileSerializer(
        followings, many=True, context={"request": request}
    )
    return Response(serializer.data)


# TMDB API를 통해 영화 검색 및 데이터 저장
def fetch_tmdb_movie_data(title):
    """
    TMDB API에서 영화 정보 가져오기
    """
    if not TMDB_API_KEY:
        print("TMDB API 키가 설정되지 않았습니다.")
        return []

    search_url = f"{TMDB_BASE_URL}/search/movie"
    search_params = {
        "api_key": TMDB_API_KEY,
        "query": title,
        "language": "ko-KR",
        "page": 1,
    }

    try:
        print(f"TMDB 검색 시작: {title}")
        search_response = requests.get(search_url, params=search_params)
        search_response.raise_for_status()
        movies_data = search_response.json().get("results", [])

        if not movies_data:
            return []

        print(f"검색된 영화 수: {len(movies_data)}")
        saved_movies = []

        # 상위 5개만 처리
        for movie_data in movies_data[:5]:
            movie_id = movie_data["id"]

            # 이미 DB에 있는지 확인
            existing_movie = Movie.objects.filter(movie_id=movie_id).first()
            if existing_movie:
                saved_movies.append(existing_movie)
                continue

            # 영화 상세 정보 가져오기
            detail_url = f"{TMDB_BASE_URL}/movie/{movie_id}"
            detail_params = {"api_key": TMDB_API_KEY, "language": "ko-KR"}

            detail_response = requests.get(detail_url, params=detail_params)
            detail_response.raise_for_status()
            movie_details = detail_response.json()

            print(f"영화 상세 정보 가져옴: {movie_details.get('title')}")

            # 장르 처리 - bulk create/update 사용
            genre_objs = []
            for genre_data in movie_details.get("genres", []):
                genre_objs.append(Genre(id=genre_data["id"], name=genre_data["name"]))
            Genre.objects.bulk_create(genre_objs, ignore_conflicts=True)

            # 영화 저장
            movie = Movie.objects.create(
                movie_id=movie_details["id"],
                title=movie_details["title"],
                overview=movie_details.get("overview", ""),
                poster_path=movie_details.get("poster_path", ""),
                release_date=movie_details.get("release_date"),
                vote_average=movie_details.get("vote_average", 0.0),
                runtime=movie_details.get("runtime", 0),
            )

            # 장르 연결
            genre_ids = [genre["id"] for genre in movie_details.get("genres", [])]
            movie.genres.set(genre_ids)

            saved_movies.append(movie)
            print(f"영화 생성됨: {movie.title}")

        return saved_movies

    except requests.RequestException as e:
        print(f"TMDB API 오류: {str(e)}")
        return []


# 영화 검색
# 영화 검색 예시
# GET /movies/search/?query=인터스텔라  # 제목/개요에서 '인터스텔라' 검색
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def movie_search(request):
    """영화 검색 및 필터링"""
    search_query = request.GET.get("query", "")

    print(f"검색 요청 - 검색어: {search_query}")

    # 검색어가 없으면 바로 최신 영화 반환
    if not search_query:
        movies = Movie.objects.all().order_by("-release_date")[:10]
        serializer = MovieSearchSerializer(movies, many=True)
        return Response(serializer.data)

    # 1. DB에서 먼저 검색 (원본 검색어로만)
    movies = Movie.objects.filter(
        Q(title__icontains=search_query) | Q(overview__icontains=search_query)
    )

    # DB에 결과가 없으면 TMDB 검색
    if not movies.exists():
        print("DB에서 결과를 찾지 못해 TMDB 검색 시작")
        movies = fetch_tmdb_movie_data(search_query)

    # 결과 반환
    serializer = MovieSearchSerializer(movies, many=True)
    result_data = serializer.data
    print(f"최종 검색 결과 수: {len(result_data)}")
    return Response(result_data)


# 커스텀 플레이 리스트 조회, 생성
@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def playlist_list_or_create(request):
    """
    GET: 사용자의 커스텀 플레이리스트 목록 조회
    POST: 새로운 커스텀 플레이리스트 생성
    """
    if request.method == "GET":
        # 검색, 정렬 파라미터 처리
        search_query = request.GET.get("search", "")
        ordering = request.GET.get("ordering", "-created_at")

        playlists = Playlist.objects.filter(
            creator=request.user, playlist_type="CUSTOM", is_active=True
        )

        if search_query:
            playlists = playlists.filter(
                Q(title__icontains=search_query)
                | Q(description__icontains=search_query)
            )

        playlists = playlists.order_by(ordering)
        serializer = PlaylistListSerializer(playlists, many=True)
        return Response(serializer.data)

    elif request.method == "POST":
        serializer = PlaylistCreateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(creator=request.user, playlist_type="CUSTOM")
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# 플레이 리스트 상세정보 조회, 수정, 삭제
@api_view(["GET", "PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def playlist_detail(request, playlist_id):
    """
    GET: 플레이리스트 상세 정보 조회
    PUT: 플레이리스트 수정
    DELETE: 플레이리스트 삭제 (soft delete)
    """
    playlist = get_object_or_404(
        Playlist,
        id=playlist_id,
        creator=request.user,
        playlist_type="CUSTOM",
        is_active=True,
    )

    if request.method == "GET":
        serializer = PlaylistDetailSerializer(playlist)
        return Response(serializer.data)

    elif request.method == "PUT":
        serializer = PlaylistCreateSerializer(playlist, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == "DELETE":
        playlist.is_active = False
        playlist.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
