from rest_framework.response import Response
from rest_framework import status
from datetime import datetime, timedelta
from .models import Movie, Review, Comment, Genre

# permission Decorators
from rest_framework.decorators import permission_classes, api_view
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404, get_list_or_404
import requests
import re
from django.conf import settings
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()

TMDB_API_KEY = settings.TMDB_API_KEY
KOBIS_API_KEY = settings.KOBIS_API_KEY
TMDB_BASE_URL = "https://api.themoviedb.org/3"
KOBIS_BASE_URL = "http://www.kobis.or.kr/kobisopenapi/webservice/rest/boxoffice/searchDailyBoxOfficeList.json"


def modify_title(title):
    """영화 제목 변형"""
    # 숫자 변환 (로마자 -> 숫자)
    title_variations = [title]  # 원본 제목

    # 로마자 숫자 변환
    if "Ⅰ" in title:
        title_variations.append(title.replace("Ⅰ", "1"))
        title_variations.append(title.replace("Ⅰ", "I"))
    if "Ⅱ" in title:
        title_variations.append(title.replace("Ⅱ", "2"))
        title_variations.append(title.replace("Ⅱ", "II"))
    if "Ⅲ" in title:
        title_variations.append(title.replace("Ⅲ", "3"))
        title_variations.append(title.replace("Ⅲ", "III"))

    # 콜론 제거 버전 추가
    if ":" in title:
        title_variations.append(title.split(":")[0])

    return title_variations


@api_view(["GET"])
def daily_boxoffice(request):
    # 어제 날짜 구하기 (YYYYMMDD 형식)
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")

    # 영화진흥위원회 API 파라미터
    kobis_url = KOBIS_BASE_URL
    kobis_params = {"key": KOBIS_API_KEY, "targetDt": yesterday}

    response = requests.get(kobis_url, params=kobis_params)
    movies = response.json()["boxOfficeResult"]["dailyBoxOfficeList"]

    movie_data = []

    for movie in movies:
        movie_info = {
            "rank": movie["rank"],
            "title": movie["movieNm"],
        }

        # 2. 영화 제목 변형
        search_titles = modify_title(movie["movieNm"])

        found = False
        for search_title in search_titles:
            if found:
                break

            # 3. TMDB 검색
            tmdb_url = f"{TMDB_BASE_URL}/search/movie"
            params = {
                "api_key": TMDB_API_KEY,
                "query": search_title,
                "language": "ko-KR",
            }

            r = requests.get(tmdb_url, params=params)
            data = r.json()

            if data["results"]:
                result = data["results"][0]  # 첫 번째 결과 사용

                # 4. 영화 정보 추가
                movie_info.update(
                    {
                        "poster": (
                            f"https://image.tmdb.org/t/p/w500{result['poster_path']}"
                            if result.get("poster_path")
                            else None
                        ),
                    }
                )
                found = True
        # 검색 결과가 없는 경우
        if not found:
            movie_info.update(
                {
                    "poster": None,
                    "overview": "정보를 찾을 수 없습니다.",
                }
            )

        movie_data.append(movie_info)

    return Response(movie_data)

@api_view(["GET"])
def movie_detail(request, movie_id):
    # 어제 날짜 구하기 (YYYYMMDD 형식)
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")

    # 영화진흥위원회 API 파라미터
    kobis_url = KOBIS_BASE_URL
    kobis_params = {"key": KOBIS_API_KEY, "targetDt": yesterday}

    response = requests.get(kobis_url, params=kobis_params)
    movies = response.json()["boxOfficeResult"]["dailyBoxOfficeList"]
    
    # URL에서 받은 movie_id와 일치하는 영화 찾기
    target_movie = None
    for movie in movies:
        if movie["rank"] == str(movie_id):  # rank와 movie_id 비교
            target_movie = movie
            break
    
    if not target_movie:
        return Response({"error": "해당 영화를 찾을 수 없습니다."}, status=404)
    
    # 기본 영화 정보 구성
    movie_info = {
        "rank": target_movie["rank"],
        "title": target_movie["movieNm"],
        "openDate": target_movie["openDt"],
        "audiCnt": target_movie["audiCnt"],  # 해당일 관객수
        "audiAcc": target_movie["audiAcc"],  # 누적 관객수
        "salesAcc": target_movie["salesAcc"],  # 누적 매출액
        "salesShare": target_movie["salesShare"],  # 해당일 상영점유율
    }

    # TMDB에서 추가 정보 검색
    search_titles = modify_title(target_movie["movieNm"])
    
    found = False
    for search_title in search_titles:
        if found:
            break

        # TMDB 검색
        tmdb_url = f"{TMDB_BASE_URL}/search/movie"
        params = {
            "api_key": TMDB_API_KEY,
            "query": search_title,
            "language": "ko-KR",
        }

        r = requests.get(tmdb_url, params=params)
        data = r.json()

        if data["results"]:
            result = data["results"][0]
            movie_id = result["id"]

            # 영화 상세 정보 가져오기
            detail_url = f"{TMDB_BASE_URL}/movie/{movie_id}"
            detail_params = {
                "api_key": TMDB_API_KEY,
                "language": "ko-KR",
            }
            detail_response = requests.get(detail_url, params=detail_params)
            detail_data = detail_response.json()

            # 영화 정보 추가
            movie_info.update({
                "poster": f"https://image.tmdb.org/t/p/w500{result['poster_path']}" if result.get('poster_path') else None,
                "overview": result.get("overview", "줄거리 정보가 없습니다."),
                "vote_average": round(result.get("vote_average", 0), 1),
                "genres": [genre["name"] for genre in detail_data.get("genres", [])],
                "runtime": detail_data.get("runtime"),
                "original_title": detail_data.get("original_title"),
                "release_date": detail_data.get("release_date"),
            })

            # 스틸컷 가져오기
            stills_url = f"{TMDB_BASE_URL}/movie/{movie_id}/images"
            stills = requests.get(stills_url, params={"api_key": TMDB_API_KEY})

            if stills.status_code == 200:
                stills_data = stills.json()
                movie_info["stills"] = [
                    f"https://image.tmdb.org/t/p/original{img['file_path']}"
                    for img in stills_data.get("backdrops", [])[:5]  # 최대 5개
                ]

            # 출연진 정보 가져오기
            credits_url = f"{TMDB_BASE_URL}/movie/{movie_id}/credits"
            credits = requests.get(credits_url, params={"api_key": TMDB_API_KEY})

            if credits.status_code == 200:
                credits_data = credits.json()
                movie_info["cast"] = [
                    {
                        "name": cast["name"],
                        "character": cast["character"],
                        "profile_path": f"https://image.tmdb.org/t/p/w185{cast['profile_path']}" if cast.get('profile_path') else None
                    }
                    for cast in credits_data.get("cast", [])[:5]  # 주요 출연진 5명
                ]
            found = True

    # TMDB에서 검색 결과가 없는 경우
    if not found:
        movie_info.update({
            "poster": None,
            "overview": "정보를 찾을 수 없습니다.",
            "vote_average": 0,
            "genres": [],
            "runtime": None,
            "original_title": None,
            "release_date": None,
            "stills": [],
            "cast": [],
        })

    return Response(movie_info)


@api_view(["GET"])
def liked_movies(request):
    """사용자가 좋아요한 영화 목록"""
    if not request.user.is_authenticated:
        return Response({"error": "로그인이 필요합니다."}, status=401)

    movies = Movie.objects.filter(liked_by=request.user).values(
        "tmdb_id", "title", "poster_path", "release_date", "vote_average"
    )

    return Response({"count": len(movies), "movies": movies})


@api_view(["GET"])
def genre_list(request):
    genres = Genre.objects.all().values("id", "name")
    return Response(genres)


@api_view(["POST"])
def toggle_like(request, movie_id):
    if not request.user.is_authenticated:
        return Response({"error": "로그인이 필요합니다."}, status=401)

    movie = get_object_or_404(Movie, tmdb_id=movie_id)

    if request.user in movie.liked_by.all():
        movie.liked_by.remove(request.user)
        message = "좋아요가 취소되었습니다."
    else:
        movie.liked_by.add(request.user)
        message = "좋아요가 추가되었습니다."

    return Response({"message": message})


@api_view(["GET"])
def recommend_movies(request):
    if not request.user.is_authenticated:
        return Response({"error": "로그인이 필요합니다."}, status=401)

    recommendations = []
    seen_movies = set()

    # 1. 선호 장르 기반 추천
    genre_ids = request.user.preferred_genres.values_list("id", flat=True)
    if genre_ids:
        params = {
            "api_key": TMDB_API_KEY,
            "language": "ko-KR",
            "with_genres": ",".join(genre_ids),
            "sort_by": "popularity.desc",
            "vote_average.gte": 7,
        }

        response = requests.get(f"{TMDB_BASE_URL}/discover/movie", params=params)
        genre_based = response.json().get("results", [])[:5]
        recommendations.extend(genre_based)
        seen_movies.update(movie["id"] for movie in genre_based)

    # 2. 선호/좋아요한 영화와 비슷한 영화 추천
    base_movies = list(request.user.preferred_movies.all()) + list(
        request.user.liked_movies.all()
    )

    for movie in base_movies[:5]:
        params = {"api_key": TMDB_API_KEY, "language": "ko-KR"}

        response = requests.get(
            f"{TMDB_BASE_URL}/movie/{movie.tmdb_id}/similar", params=params
        )

        similar_movies = response.json().get("results", [])[:2]
        for movie in similar_movies:
            if movie["id"] not in seen_movies:
                recommendations.append(movie)
                seen_movies.add(movie["id"])

    # 추천 영화 정보 정리
    movie_list = []
    for movie in recommendations[:10]:
        movie_list.append(
            {
                "id": movie["id"],
                "title": movie["title"],
                "overview": movie.get("overview", "줄거리 없음"),
                "poster": (
                    f"https://image.tmdb.org/t/p/w500{movie['poster_path']}"
                    if movie.get("poster_path")
                    else None
                ),
                "vote_average": round(movie.get("vote_average", 0), 1),
            }
        )

    return Response({"count": len(movie_list), "movies": movie_list})


@api_view(["GET"])
def short_movies(request):
    """30분 이하의 영화 목록"""

    short_movies = []
    page = int(request.GET.get("page", 1))

    # 여러 페이지를 검색하여 더 많은 영화 확인
    for current_page in range(page, page + 5):  # 한 번에 3페이지씩 검색
        # TMDB discover API로 영화 검색
        url = f"{TMDB_BASE_URL}/discover/movie"
        params = {
            "api_key": TMDB_API_KEY,
            "language": "ko-KR",
            "sort_by": "release_date.desc",  # 최신순으로 정렬
            "page": current_page,
            "include_adult": False,
            "include_video": True,  # 비디오 콘텐츠 포함
            "vote_count.gte": 5,  # 최소 평점 수 낮춤
        }

        response = requests.get(url, params=params)
        movies_data = response.json().get("results", [])

        # 각 영화의 상세 정보를 확인
        for movie in movies_data:
            detail_url = f"{TMDB_BASE_URL}/movie/{movie['id']}"
            detail_params = {
                "api_key": TMDB_API_KEY,
                "language": "ko-KR",
            }

            detail_response = requests.get(detail_url, params=detail_params)
            if detail_response.status_code == 200:
                movie_detail = detail_response.json()

                # 러닝타임이 30분 이하인 영화만 선택
                runtime = movie_detail.get("runtime", 0)
                if 0 < runtime <= 30:
                    print(
                        f"Found short movie: {movie['title']} ({runtime} minutes)"
                    )  # 디버깅용

                    # 스틸컷 가져오기
                    stills_url = f"{TMDB_BASE_URL}/movie/{movie['id']}/images"
                    stills = requests.get(stills_url, params={"api_key": TMDB_API_KEY})
                    stills_data = stills.json().get("backdrops", [])[:3]

                    movie_info = {
                        "id": movie["id"],
                        "title": movie["title"],
                        "original_title": movie["original_title"],
                        "release_date": movie["release_date"],
                        "runtime": runtime,
                        "overview": movie_detail.get(
                            "overview", "줄거리 정보가 없습니다."
                        ),
                        "vote_average": round(movie_detail.get("vote_average", 0), 1),
                        "poster": (
                            f"https://image.tmdb.org/t/p/w500{movie['poster_path']}"
                            if movie.get("poster_path")
                            else None
                        ),
                        "stills": [
                            f"https://image.tmdb.org/t/p/original{img['file_path']}"
                            for img in stills_data
                        ],
                    }

                    short_movies.append(movie_info)

                    # 10개 찾으면 중단
                    if len(short_movies) >= 10:
                        break

        if len(short_movies) >= 10:
            break

    return Response(
        {"current_page": page, "total_count": len(short_movies), "movies": short_movies}
    )
