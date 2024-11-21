from rest_framework.response import Response
from rest_framework import status
from datetime import datetime, timedelta
from .models import Movie, Review, Comment, Genre, Actor
from .serializers import ReviewSerializer, ReviewWithCommentsSerializer, CommentSerializer, ReviewSerializer, MovieSerializer, ActorSerializer

# permission Decorators
from rest_framework.decorators import permission_classes, api_view
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404, get_list_or_404
import requests
import random
from django.conf import settings
from dotenv import load_dotenv
from googletrans import Translator

# 환경변수 로드
load_dotenv()

TMDB_API_KEY = settings.TMDB_API_KEY
KOBIS_API_KEY = settings.KOBIS_API_KEY
WEATHER_API_KEY = settings.WEATHER_API_KEY

TMDB_BASE_URL = "https://api.themoviedb.org/3"
KOBIS_BASE_URL = "http://www.kobis.or.kr/kobisopenapi/webservice/rest/boxoffice/searchDailyBoxOfficeList.json"

#  제목(로마자) 변형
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

# 박스오피스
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
                tmdb_id = result['id']
                
                # Movie 모델에 저장
                movie_obj, created = Movie.objects.get_or_create(
                    movie_id=tmdb_id,
                    defaults={
                        'title': movie["movieNm"],
                        'overview': result.get('overview', ''),
                        'poster_path': result.get('poster_path', ''),
                        'release_date': datetime.strptime(result.get('release_date', '2024-01-01'), '%Y-%m-%d').date(),
                        'vote_average': result.get('vote_average', 0),
                    }
                )

                # 이미 존재하는 영화의 경우 정보 업데이트
                if not created:
                    movie_obj.title = movie["movieNm"]
                    movie_obj.overview = result.get('overview', '')
                    movie_obj.poster_path = result.get('poster_path', '')
                    movie_obj.vote_average = result.get('vote_average', 0)
                    movie_obj.save()
                
                # 장르 정보 업데이트
                if 'genre_ids' in result:
                    genre_objects = []
                    for genre_id in result['genre_ids']:
                        genre, _ = Genre.objects.get_or_create(id=genre_id)
                        genre_objects.append(genre)
                    movie_obj.genres.set(genre_objects)
                
                # 응답 데이터 구성
                movie_info.update({
                    "movie_id": tmdb_id,
                    "poster": f"https://image.tmdb.org/t/p/w500{result['poster_path']}" if result.get('poster_path') else None,
                    "overview": result.get('overview', ''),
                    "vote_average": result.get('vote_average', 0)
                })
                found = True

        # 검색 결과가 없는 경우
        if not found:
            movie_info.update({
                "poster": None,
                "overview": "정보를 찾을 수 없습니다.",
            })

        movie_data.append(movie_info)

    return Response(movie_data)

# 박스오피스 디테일(영화진흥위원회 API사용)
@api_view(["GET"])
def boxoffice_detail(request, movie_id):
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

# 장르 리스트
@api_view(["GET"])
def genre_list(request):
    """TMDB에서 제공하는 전체 장르 목록 가져오기"""
    # TMDB 장르 목록 API 호출
    url = f"{TMDB_BASE_URL}/genre/movie/list"
    response = requests.get(
        url,
        params={
            "api_key": TMDB_API_KEY,
            "language": "ko-KR"  # 한글 장르명
        }
    )
    
    # API 응답 처리
    if response.status_code == 200:
        genres = response.json().get("genres", [])
        return Response(genres)
    
    return Response({"error": "장르 정보를 가져올 수 없습니다."}, status=404)

# 장르 별 영화
@api_view(["GET"])
def movies_by_genre(request, genre_id):
    """특정 장르의 영화 목록 가져오기"""
    url = f"{TMDB_BASE_URL}/discover/movie"
    response = requests.get(
        url,
        params={
            "api_key": TMDB_API_KEY,
            "language": "ko-KR",
            "with_genres": genre_id,  # 장르 ID
            "sort_by": "popularity.desc",  # 인기도순 정렬
            "page": request.GET.get('page', 1)  # 페이지 번호
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        movies = []
        
        for movie in data.get("results", []):
            movies.append({
                "id": movie["id"],
                "title": movie["title"],
                "poster": f"https://image.tmdb.org/t/p/w500{movie['poster_path']}" if movie.get('poster_path') else None,
                "release_date": movie["release_date"],
                "vote_average": round(movie.get("vote_average", 0), 1)
            })
        
        return Response({
            "genre_id": genre_id,
            "page": request.GET.get('page', 1),
            "movies": movies
        })
    
    return Response({"error": "영화 정보를 가져올 수 없습니다."}, status=404)

# 유저 추천 영화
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

# 단편 영화(점심시간)
@api_view(["GET"])
def short_movies(request):
    """30분 이하의 영화 목록"""
    short_movies = []
    page = int(request.GET.get('page', 1))
    translator = Translator()  # 번역기 초기화
    
    keywords = ["short film", "단편영화", "단편", "short"]
    
    for keyword in keywords:
        search_url = f"{TMDB_BASE_URL}/search/movie"
        search_params = {
            "api_key": TMDB_API_KEY,
            "language": "ko-KR",
            "query": keyword,
            "page": page,
            "include_adult": False
        }
        
        response = requests.get(search_url, params=search_params)
        movies_data = response.json().get("results", [])
        
        for movie in movies_data:
            detail_url = f"{TMDB_BASE_URL}/movie/{movie['id']}"
            detail_params = {
                "api_key": TMDB_API_KEY,
                "language": "ko-KR",
            }
            
            detail_response = requests.get(detail_url, params=detail_params)
            if detail_response.status_code == 200:
                movie_detail = detail_response.json()
                runtime = movie_detail.get("runtime", 0)
                
                if 0 < runtime <= 30:
                    # overview 가져오기 (한국어 우선, 없으면 영어)
                    overview = movie.get("overview") or movie_detail.get("overview")
                    
                    # 영어 텍스트인 경우 한국어로 번역
                    if overview and not any(0xAC00 <= ord(c) <= 0xD7A3 for c in overview):
                        try:
                            translated = translator.translate(overview, dest='ko')
                            overview = translated.text
                        except:
                            overview = "줄거리 정보가 없습니다."
                    
                    movie_info = {
                        "id": movie["id"],
                        "title": movie["title"],
                        "original_title": movie["original_title"],
                        "release_date": movie["release_date"],
                        "runtime": runtime,
                        "overview": overview,
                        "vote_average": round(movie.get("vote_average", 0), 1),
                        "poster": (f"https://image.tmdb.org/t/p/w500{movie['poster_path']}" 
                                if movie.get("poster_path") else None),
                    }
                    
                    if movie_info not in short_movies:
                        short_movies.append(movie_info)
        
        if len(short_movies) >= 10:
            break
    
    return Response({
        "current_page": page,
        "total_count": len(short_movies),
        "movies": short_movies
    })





# 신작 리스트
@api_view(['GET'])
def new_movies(request):
    # 날짜 설정 (한달 전 ~ 한달 후)
    today = datetime.now()
    one_month_ago = (today - timedelta(days=30)).strftime("%Y-%m-%d")
    one_month_later = today.strftime("%Y-%m-%d")
    
    # TMDB API 호출
    url = "https://api.themoviedb.org/3/discover/movie"
    params = {
        'api_key': TMDB_API_KEY,
        'language': 'ko-KR',
        'region': 'KR',
        'release_date.gte': one_month_ago,
        'release_date.lte': one_month_later,
        'sort_by': 'release_date.desc',
    }
    
    response = requests.get(url, params=params)
    data = response.json()
    
    movies = []
    for movie in data.get('results', []):
        if movie.get('release_date'):  # 개봉일이 있는 영화만 포함
            movies.append({
                'id': movie.get('id'),
                'title': movie.get('title'),
                'release_date': movie.get('release_date'),
                'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
                'poster': f"https://image.tmdb.org/t/p/w500{movie.get('poster_path')}" if movie.get('poster_path') else None,
                'status': '상영중'
            })
    
    return Response(movies)

GENRE_IDS = {
    'comedy': 35,
    'romance': 10749,
    'action': 28,
    'documentary': 99,
    'music': 10402,
    'drama': 18
}
# 단일 장르 개봉 예정 영화
@api_view(['GET'])
def new_movies_by_genre(request, genre):
    """
    특정 장르의 개봉 예정 영화 목록을 조회하는 API
    
    Args:
        request: HTTP 요청 객체
        genre: 영화 장르 (comedy, romance, action, documentary, music, drama)
    
    Returns:
        Response: 영화 목록 데이터
    """
    if genre not in GENRE_IDS:
        return Response({'error': '지원하지 않는 장르입니다.'}, status=400)
    
    # 날짜 설정 (한달 전 ~ 3달 후)
    today = datetime.now()
    one_month_ago = today.strftime("%Y-%m-%d")
    one_month_later = (today + timedelta(days=90)).strftime("%Y-%m-%d")
    
    # TMDB API 호출
    url = "https://api.themoviedb.org/3/discover/movie"
    params = {
        'api_key': TMDB_API_KEY,
        'language': 'ko-KR',
        'region': 'KR',
        'release_date.gte': one_month_ago,
        'release_date.lte': one_month_later,
        'sort_by': 'release_date.desc',
        'with_genres': GENRE_IDS[genre]
    }
    
    response = requests.get(url, params=params)
    data = response.json()
    
    movies = []
    for movie in data.get('results', []):
        if movie.get('release_date'):  # 개봉일이 있는 영화만 포함
            movies.append({
                'id': movie.get('id'),
                'title': movie.get('title'),
                'release_date': movie.get('release_date'),
                'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
                'poster': f"https://image.tmdb.org/t/p/w500{movie.get('poster_path')}" if movie.get('poster_path') else None,
                'status': '개봉 예정' 
            })
    
    return Response(movies)

# 개봉 예정 영화(공포,미스테리,스릴러,범죄)
@api_view(['GET'])
def new_thriller_movies(request):
    # 날짜 설정 (한달 전 ~ 3개월 후)
    today = datetime.now()
    one_month_ago = today.strftime("%Y-%m-%d")
    one_month_later = (today + timedelta(days=90)).strftime("%Y-%m-%d")
    
    # 장르 ID 매핑
    genre_ids = {
        'horror': 27,      # 공포
        'mystery': 9648,   # 미스테리
        'thriller': 53,    # 스릴러
        'crime': 80        # 범죄
    }
    
    all_movies = []
    
    # 각 장르별로 API 호출
    for genre_name, genre_id in genre_ids.items():
        url = "https://api.themoviedb.org/3/discover/movie"
        params = {
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'region': 'KR',
            'release_date.gte': one_month_ago,
            'release_date.lte': one_month_later,
            'sort_by': 'release_date.desc',
            'with_genres': genre_id,
        }
        
        response = requests.get(url, params=params)
        data = response.json()
        
        for movie in data.get('results', []):
            if movie.get('release_date'):  # 개봉일이 있는 영화만 포함
                # 중복 체크를 위한 영화 ID 확인
                movie_id = movie.get('id')
                
                # 이미 추가된 영화인지 확인
                if not any(existing_movie.get('id') == movie_id for existing_movie in all_movies):
                    movie_info = {
                        'id': movie_id,
                        'title': movie.get('title'),
                        'release_date': movie.get('release_date'),
                        'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
                        'poster': f"https://image.tmdb.org/t/p/w500{movie.get('poster_path')}" if movie.get('poster_path') else None,
                        'status': '개봉 예정',
                        'genres': [genre_name]  # 장르 정보 추가
                    }
                    all_movies.append(movie_info)
                else:
                    # 이미 존재하는 영화의 장르 정보 업데이트
                    for existing_movie in all_movies:
                        if existing_movie.get('id') == movie_id:
                            if genre_name not in existing_movie['genres']:
                                existing_movie['genres'].append(genre_name)
    
    # 개봉일 기준으로 정렬
    all_movies.sort(key=lambda x: x['release_date'], reverse=True)
    
    return Response(all_movies)

# 개봉 예정 영화(판타지,SF)
@api_view(['GET'])
def new_fantasy_movies(request):
    # 날짜 설정 (한달 전 ~ 3개월 후)
    today = datetime.now()
    one_month_ago = today.strftime("%Y-%m-%d")
    one_month_later = (today + timedelta(days=90)).strftime("%Y-%m-%d")
    
    # 장르 ID 매핑
    genre_ids = {
        'fantasy': 14,          # 판타지
        'science_fiction': 878, # SF
    }
    
    all_movies = []
    
    # 각 장르별로 API 호출
    for genre_name, genre_id in genre_ids.items():
        url = "https://api.themoviedb.org/3/discover/movie"
        params = {
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'region': 'KR',
            'release_date.gte': one_month_ago,
            'release_date.lte': one_month_later,
            'sort_by': 'release_date.desc',
            'with_genres': genre_id,
        }
        
        response = requests.get(url, params=params)
        data = response.json()
        
        for movie in data.get('results', []):
            if movie.get('release_date'):  # 개봉일이 있는 영화만 포함
                # 중복 체크를 위한 영화 ID 확인
                movie_id = movie.get('id')
                
                # 이미 추가된 영화인지 확인
                if not any(existing_movie.get('id') == movie_id for existing_movie in all_movies):
                    movie_info = {
                        'id': movie_id,
                        'title': movie.get('title'),
                        'release_date': movie.get('release_date'),
                        'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
                        'poster': f"https://image.tmdb.org/t/p/w500{movie.get('poster_path')}" if movie.get('poster_path') else None,
                        'status': '개봉 예정',
                        'genres': [genre_name]  # 장르 정보 추가
                    }
                    all_movies.append(movie_info)
                else:
                    # 이미 존재하는 영화의 장르 정보 업데이트
                    for existing_movie in all_movies:
                        if existing_movie.get('id') == movie_id:
                            if genre_name not in existing_movie['genres']:
                                existing_movie['genres'].append(genre_name)
    
    # 개봉일 기준으로 정렬
    all_movies.sort(key=lambda x: x['release_date'], reverse=True)
    
    return Response(all_movies)

# 개봉 예정 영화(전쟁, 역사)
@api_view(['GET'])
def new_war_movies(request):
    # 날짜 설정 (한달 전 ~ 3개월 후)
    today = datetime.now()
    one_month_ago = today.strftime("%Y-%m-%d")
    one_month_later = (today + timedelta(days=90)).strftime("%Y-%m-%d")
    
    # 장르 ID 매핑
    genre_ids = {
        'war': 10752,   # 전쟁
        'history': 36,  # 역사
    }
    
    all_movies = []
    
    # 각 장르별로 API 호출
    for genre_name, genre_id in genre_ids.items():
        url = "https://api.themoviedb.org/3/discover/movie"
        params = {
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'region': 'KR',
            'release_date.gte': one_month_ago,
            'release_date.lte': one_month_later,
            'sort_by': 'release_date.desc',
            'with_genres': genre_id,
        }
        
        response = requests.get(url, params=params)
        data = response.json()
        
        for movie in data.get('results', []):
            if movie.get('release_date'):  # 개봉일이 있는 영화만 포함
                # 중복 체크를 위한 영화 ID 확인
                movie_id = movie.get('id')
                
                # 이미 추가된 영화인지 확인
                if not any(existing_movie.get('id') == movie_id for existing_movie in all_movies):
                    movie_info = {
                        'id': movie_id,
                        'title': movie.get('title'),
                        'release_date': movie.get('release_date'),
                        'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
                        'poster': f"https://image.tmdb.org/t/p/w500{movie.get('poster_path')}" if movie.get('poster_path') else None,
                        'status': '개봉 예정',
                        'genres': [genre_name]  # 장르 정보 추가
                    }
                    all_movies.append(movie_info)
                else:
                    # 이미 존재하는 영화의 장르 정보 업데이트
                    for existing_movie in all_movies:
                        if existing_movie.get('id') == movie_id:
                            if genre_name not in existing_movie['genres']:
                                existing_movie['genres'].append(genre_name)
    
    # 개봉일 기준으로 정렬
    all_movies.sort(key=lambda x: x['release_date'], reverse=True)
    
    return Response(all_movies)

# 개봉 예정 영화(애니메이션, 모험)
@api_view(['GET'])
def new_animation_movies(request):
    # 날짜 설정 (한달 전 ~ 3개월 후)
    today = datetime.now()
    one_month_ago = today.strftime("%Y-%m-%d")
    one_month_later = (today + timedelta(days=90)).strftime("%Y-%m-%d")
    
    # 장르 ID 매핑
    genre_ids = {
        'animation': 16,    # 애니메이션
        'adventure': 12,    # 모험
    }
    
    all_movies = []
    
    # 각 장르별로 API 호출
    for genre_name, genre_id in genre_ids.items():
        url = "https://api.themoviedb.org/3/discover/movie"
        params = {
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'region': 'KR',
            'release_date.gte': one_month_ago,
            'release_date.lte': one_month_later,
            'sort_by': 'release_date.desc',
            'with_genres': genre_id,
        }
        
        response = requests.get(url, params=params)
        data = response.json()
        
        for movie in data.get('results', []):
            if movie.get('release_date'):  # 개봉일이 있는 영화만 포함
                # 중복 체크를 위한 영화 ID 확인
                movie_id = movie.get('id')
                
                # 이미 추가된 영화인지 확인
                if not any(existing_movie.get('id') == movie_id for existing_movie in all_movies):
                    movie_info = {
                        'id': movie_id,
                        'title': movie.get('title'),
                        'release_date': movie.get('release_date'),
                        'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
                        'poster': f"https://image.tmdb.org/t/p/w500{movie.get('poster_path')}" if movie.get('poster_path') else None,
                        'status': '개봉 예정',
                        'genres': [genre_name]  # 장르 정보 추가
                    }
                    all_movies.append(movie_info)
                else:
                    # 이미 존재하는 영화의 장르 정보 업데이트
                    for existing_movie in all_movies:
                        if existing_movie.get('id') == movie_id:
                            if genre_name not in existing_movie['genres']:
                                existing_movie['genres'].append(genre_name)
    
    # 개봉일 기준으로 정렬
    all_movies.sort(key=lambda x: x['release_date'], reverse=True)
    
    return Response(all_movies)




# 날씨별 장르 매핑 (TMDB 장르 ID 사용)
WEATHER_GENRES = {
    'Clear': [35, 12],     # 맑음 → 코미디, 모험
    'Clouds': [9648, 80],  # 흐림 → 미스터리, 범죄
    'Rain': [10749, 18],   # 비 → 로맨스, 드라마
    'Snow': [14, 878],     # 눈 → 판타지, SF
    'default': [28, 35]    # 기본 → 액션, 코미디
}
# Thunderstorm: [27, 53] 천둥 → 공포, 스릴러
# Drizzle: [10402, 10770] 이슬비 → 음악, TV영화

# 오늘 날씨 영화 추천
@api_view(['GET'])
def daily_weather_movies(request):
    try:
        # 1. 서울 날씨 가져오기
        weather_url = f"http://api.openweathermap.org/data/2.5/weather?q=Seoul&appid={WEATHER_API_KEY}&units=metric"
        weather = requests.get(weather_url).json()
        
        # 현재 날씨 상태
        weather_condition = weather['weather'][0]['main']
        temp = weather['main']['temp']
        
        # 2. 날씨에 맞는 장르 선택
        genres = WEATHER_GENRES.get(weather_condition, WEATHER_GENRES['default'])
        
        # 3. TMDB에서 영화 가져오기
        movies_url = f"https://api.themoviedb.org/3/discover/movie"
        params = {
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'with_genres': ','.join(map(str, genres)),
            'sort_by': 'popularity.desc',
        }
        
        movies_response = requests.get(movies_url, params=params).json()
        
        # 상위 6개 영화 중 랜덤으로 4개 선택
        selected_movies = random.sample(movies_response['results'][:6], min(4, len(movies_response['results'])))
        
        # 4. 결과 데이터 구성
        movies = [{
            'id':movie.get('id'),
            'title': movie['title'],
            'poster': f"https://image.tmdb.org/t/p/w500{movie['poster_path']}" if movie['poster_path'] else None,
            'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
            'rating': round(movie['vote_average'], 1),
            'release_date': movie['release_date']
        } for movie in selected_movies]
        
        # 날씨별 메시지
        weather_messages = {
            'Clear': '맑은 날엔 신나는 영화 어떠세요?',
            'Clouds': '흐린 날엔 미스터리 영화가 딱이에요!',
            'Rain': '비 오는 날엔 로맨틱한 영화 추천드려요~',
            'Snow': '눈 오는 날엔 판타지 영화가 어울려요!',
            'default': '오늘은 이런 영화 어떠세요?'
        }
        
        return Response({
            'weather': {
                'condition': weather_condition,
                'temperature': f'{temp}°C'
            },
            'message': weather_messages.get(weather_condition, weather_messages['default']),
            'movies': movies
        })
        
    except Exception as e:
        return Response({
            'error': '영화 추천을 가져오는 중 문제가 발생했습니다.',
            'detail': str(e)
        }, status=500)

# 날씨별 영화(장르)추천
@api_view(['GET'])
def weather_movies(request, weather):
    try:
        # 날씨별 장르와 메시지 설정
        weather_settings = {
            'clear': {
                'condition': 'Clear',
                'genres': [35, 12],  # 코미디, 모험
                'messages': [
                    "화창한 날씨, 기분 좋은 영화와 함께하세요!",
                    "맑은 하늘처럼 상쾌한 영화를 준비했어요",
                    "좋은 날씨에 어울리는 신나는 영화 어떠세요?",
                    "햇살 가득한 오늘, 기분 좋은 영화와 함께해요"
                ]
            },
            'clouds': {
                'condition': 'Clouds',
                'genres': [9648, 80],  # 미스터리, 범죄
                'messages': [
                    "흐린 날씨엔 집에서 영화 한 편 어떠세요?",
                    "조용히 영화를 감상하기 좋은 날이에요",
                    "흐린 하늘 아래, 특별한 영화와 함께해요",
                    "오늘같이 흐린 날에는 이런 영화가 딱이에요"
                ]
            },
            'rain': {
                'condition': 'Rain',
                'genres': [10749, 18],  # 로맨스, 드라마
                'messages': [
                    "비 오는 날엔 감성적인 영화가 어울려요",
                    "빗소리와 함께 영화 한 편 어떠세요?",
                    "우산을 접고 편안하게 영화를 감상해보세요",
                    "비 오는 날에 딱 맞는 영화를 준비했어요"
                ]
            },
            'snow': {
                'condition': 'Snow',
                'genres': [14, 878],  # 판타지, SF
                'messages': [
                    "눈 내리는 날엔 따뜻한 담요와 함께 영화 한 편 어떠세요?",
                    "하얀 눈이 내리는 날, 특별한 영화와 함께해요",
                    "창 밖은 새하얀 눈세상, 오늘은 영화 감상하기 좋은 날이에요",
                    "로맨틱한 눈 오는 날, 당신을 위한 영화를 준비했어요"
                ]
            },
            'drizzle': {
                'condition': 'Drizzle',
                'genres': [10402],  # 음악
                'messages': [
                    "보슬보슬 이슬비가 내리는 날, 음악 영화 한 편 어떠세요?",
                    "부드럽게 내리는 이슬비처럼 음악 영화를 준비했어요",
                    "이슬비 내리는 오늘, 특별한 영화와 함께해요",
                    "가랑비가 내리는 날엔 이런 영화가 딱이에요"
                ]
            },
            'thunderstorm': {
                'condition': 'Thunderstorm',
                'genres': [27, 53],  # 공포, 스릴러
                'messages': [
                    "천둥번개가 치는 날엔 긴장감 넘치는 영화 한 편 어떠세요?",
                    "스릴 넘치는 날씨, 그에 어울리는 영화를 준비했어요",
                    "전기가 나가기 전에 빨리 시작해보세요!",
                    "흥미진진한 영화로 천둥소리를 잊어보세요"
                ]
            },
            'mist': {
                'condition': 'Mist',
                'genres': [36, 99],  # 역사, 다큐멘터리
                'messages': [
                    "안개 낀 날엔 차분히 역사 다큐멘터리 한 편 어떠세요?",
                    "안개처럼 몽환적인 분위기, 깊이 있는 영화와 함께해요",
                    "흐릿한 시야처럼 과거로의 여행을 떠나보세요",
                    "안개 자욱한 날, 새로운 시각을 열어줄 영화를 준비했어요"
                ]
            },
            'dust': {
                'condition': 'Dust',
                'genres': [37, 28],  # 서부, 액션
                'messages': [
                    "미세먼지 많은 날, 실내에서 역동적인 영화 한 편 어떠세요?",
                    "답답한 하늘, 시원한 액션 영화로 스트레스를 날려보세요",
                    "황사 가득한 날엔 서부 영화와 함께 모험을 떠나보세요",
                    "실내에서 즐기는 박진감 넘치는 영화로 기분 전환해요"
                ]
            }
        }

        # 날씨 설정 가져오기
        weather_setting = weather_settings.get(weather.lower())
        if not weather_setting:
            return Response({'error': '지원하지 않는 날씨입니다.'}, status=400)

        # TMDB API 호출
        movies_url = "https://api.themoviedb.org/3/discover/movie"
        params = {
            'api_key': settings.TMDB_API_KEY,
            'language': 'ko-KR',
            'with_genres': ','.join(map(str, weather_setting['genres'])),
            'sort_by': 'popularity.desc',
            'vote_average.gte': 7.0
        }

        movies_response = requests.get(movies_url, params=params).json()
        
        # 영화 선택 및 데이터 구성
        selected_movies = random.sample(movies_response['results'][:8], min(4, len(movies_response['results'])))
        movies = [{
            'id': movie.get('id'),
            'title': movie['title'],
            'poster': f"https://image.tmdb.org/t/p/w500{movie['poster_path']}" if movie['poster_path'] else None,
            'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
            'rating': round(movie['vote_average'], 1),
            'release_date': movie['release_date']
        } for movie in selected_movies]

        return Response({
            'weather': {
                'condition': weather_setting['condition']
            },
            'message': random.choice(weather_setting['messages']),
            'movies': movies
        })

    except Exception as e:
        return Response({
            'error': '영화 추천을 가져오는 중 문제가 발생했습니다.',
            'detail': str(e)
        }, status=500)
    




# 배우 전체 리스트
@api_view(['GET'])
def actors(request):
    """인기 배우 목록 조회"""
    api_key = TMDB_API_KEY
    page = request.GET.get('page', 1)
    
    url = f'https://api.themoviedb.org/3/person/popular?api_key={api_key}&language=ko-KR&page={page}'
    
    try:
        response = requests.get(url)
        data = response.json()
        
        actors = []
        for actor_data in data['results']:
            actor, created = Actor.objects.get_or_create(
                actor_id=actor_data['id'],
                defaults={
                    'name': actor_data['name'],
                    'profile_path': actor_data.get('profile_path'),
                }
            )
            
            serializer = ActorSerializer(actor, context={'request': request})
            actors.append(serializer.data)
            
        return Response({
            'actors': actors,
            'page': data['page'],
            'total_pages': data['total_pages']
        })
    except:
        return Response({'error': '배우 목록을 불러오는데 실패했습니다.'}, status=400)

#  배우 출연작
@api_view(['GET'])
def actor_movies(request, actor_id):
    api_key = TMDB_API_KEY
    
    try:
        # 배우 기본 정보
        actor = get_object_or_404(Actor, actor_id=actor_id)
        serializer = ActorSerializer(actor, context={'request': request})
        
        # 출연작 정보 가져오기
        movies_url = f'https://api.themoviedb.org/3/person/{actor_id}/movie_credits?api_key={api_key}&language=ko-KR'
        response = requests.get(movies_url)
        data = response.json()
        
        # 출연작 정보 처리
        movies = []
        for movie in data.get('cast', []):
            if movie.get('release_date'):  # 개봉일이 있는 영화만
                movies.append({
                    'movie_id': movie['id'],
                    'title': movie['title'],
                    'poster_path': movie.get('poster_path'),
                    'release_date': movie.get('release_date'),
                    'character': movie.get('character', ''),
                    'vote_average': movie.get('vote_average', 0)
                })
        
        # 개봉일 기준 정렬
        movies.sort(key=lambda x: x['release_date'], reverse=True)
        
        return Response({
            'actor': serializer.data,
            'movies': movies
        })
    except:
        return Response({'error': '출연작 정보를 불러오는데 실패했습니다.'}, status=400)

# 배우 좋아요 기능
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_like_actor(request, actor_id):
    actor = get_object_or_404(Actor, actor_id=actor_id)

    if request.user in actor.like_users.all():
        actor.like_users.remove(request.user)
        is_liked = False
    else:
        actor.like_users.add(request.user)
        is_liked = True

    return Response({
        "is_liked": is_liked,
    })

# 유저가 좋아요한 배우 리스트
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def liked_actors(request):
    actors = Actor.objects.filter(likes=request.user)
    serializer = ActorSerializer(actors, many=True)
    
    return Response({
        "count": len(actors),
        "actors": serializer.data
    })





# 영화 디테일
@api_view(["GET"])
def movie_detail(request, movie_id):
    """
    TMDB ID를 사용해서 영화의 상세 정보를 가져오는 함수
    - movie_id: TMDB에서 사용하는 영화의 고유 ID
    """
    # TMDB에서 영화 상세 정보 가져오기
    movie_url = f"{TMDB_BASE_URL}/movie/{movie_id}"
    movie_response = requests.get(movie_url, params={
        "api_key": TMDB_API_KEY,
        "language": "ko-KR",
    })
    
    # 영화를 찾을 수 없는 경우
    if movie_response.status_code != 200:
        return Response({"error": "영화를 찾을 수 없습니다."}, status=404)
    
    # API 응답을 JSON으로 변환
    movie = movie_response.json()
    
    # 기본 영화 정보 구성
    movie_info = {
        "id": movie["id"],
        "title": movie["title"],
        "original_title": movie["original_title"],
        "release_date": movie["release_date"],
        "overview": movie.get("overview", "줄거리 정보가 없습니다."),
        "runtime": movie.get("runtime"),
        "vote_average": round(movie.get("vote_average", 0), 1),
        "genres": [genre["name"] for genre in movie.get("genres", [])],
        
        # 포스터와 배경 이미지 URL 생성
        "poster": f"https://image.tmdb.org/t/p/w500{movie['poster_path']}" if movie.get('poster_path') else None,
    }
    
    # 스틸컷 이미지 가져오기
    images_response = requests.get(
        f"{TMDB_BASE_URL}/movie/{movie_id}/images", 
        params={"api_key": TMDB_API_KEY}
    )
    
    if images_response.status_code == 200:
        images = images_response.json()
        movie_info["stills"] = [
            f"https://image.tmdb.org/t/p/original{img['file_path']}"
            for img in images.get("backdrops", [])[:5]  # 최대 5개
        ]
    
    # 출연진 정보 가져오기
    credits_response = requests.get(
        f"{TMDB_BASE_URL}/movie/{movie_id}/credits",
        params={"api_key": TMDB_API_KEY}
    )
    
    if credits_response.status_code == 200:
        credits = credits_response.json()
        movie_info["cast"] = []
        
        # 주요 출연진 5명만 추가
        for actor in credits.get("cast", [])[:5]:
            actor_info = {
                "name": actor["name"],
                "character": actor["character"],
            }
            # 배우 프로필 이미지가 있는 경우에만 추가
            if actor.get('profile_path'):
                actor_info["profile_path"] = f"https://image.tmdb.org/t/p/w185{actor['profile_path']}"
            
            movie_info["cast"].append(actor_info)
    
    return Response(movie_info)

# 영화 좋아요 기능
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_like_movie(request, movie_id):
    movie = get_object_or_404(Movie, movie_id=movie_id)

    if request.user in movie.like_users.all():
        movie.like_users.remove(request.user)
        is_liked = False
    else:
        movie.like_users.add(request.user)
        is_liked = True

    return Response({
        "is_liked": is_liked,
    })

# 유저가 좋아요한 영화 리스트
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def liked_movies(request):
    movies = Movie.objects.filter(like_users=request.user)
    serializer = MovieSerializer(movies, many=True)
    
    return Response({
        "count": len(movies),
        "movies": serializer.data
    })





# 리뷰 작성
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_review(request, movie_id):
    """영화 리뷰 작성"""
    movie = get_object_or_404(Movie, movie_id=movie_id)
    
    # 이미 리뷰를 작성했는지 확인(리뷰는 한사람당 하나만 작성가능)
    if Review.objects.filter(movie=movie, user=request.user).exists():
        return Response({'error': '이미 리뷰를 작성하셨습니다.'}, status=status.HTTP_400_BAD_REQUEST)
    
    serializer = ReviewSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(movie=movie, user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# 리뷰 수정, 삭제
@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def review_update_delete(request, review_id):
    """리뷰 수정 및 삭제"""
    review = get_object_or_404(Review, id=review_id)
    
    # 리뷰 작성자 확인
    if review.user != request.user:
        return Response({'error': '권한이 없습니다.'}, status=status.HTTP_403_FORBIDDEN)
    
    if request.method == 'PUT':
        serializer = ReviewSerializer(review, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        review.delete()
        return Response({'message': '리뷰가 삭제되었습니다.'}, status=status.HTTP_204_NO_CONTENT)

# 댓글 작성
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_comment(request, review_id):
    review = get_object_or_404(Review, id=review_id)
    
    serializer = CommentSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(review=review, user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# 댓글 수정 및 삭제
@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def comment_update_delete(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    # 댓글 작성자 확인
    if comment.user != request.user:
        return Response({'error': '권한이 없습니다.'}, status=status.HTTP_403_FORBIDDEN)
    
    if request.method == 'PUT':
        serializer = CommentSerializer(comment, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        comment.delete()
        return Response({'message': '댓글이 삭제되었습니다.'}, status=status.HTTP_204_NO_CONTENT)

# 영화 리뷰 전체 조회
@api_view(['GET'])
def movie_reviews_with_comments(request, movie_id):
    """영화의 전체 리뷰와 댓글 조회"""
    try:
        # 영화 검색
        movie = Movie.objects.filter(movie_id=movie_id).first()
        
        # 영화가 없는 경우 TMDB API 호출
        if not movie:
            # TMDB API 호출
            tmdb_url = f"{TMDB_BASE_URL}/movie/{movie_id}"
            params = {
                "api_key": TMDB_API_KEY,
                "language": "ko-KR",
            }
            
            response = requests.get(tmdb_url, params=params)
            
            # API 응답이 성공이면 영화 저장
            if response.status_code == 200:
                data = response.json()
                
                # 영화 저장
                movie = Movie.objects.create(
                    movie_id=movie_id,
                    title=data.get('title', ''),
                    overview=data.get('overview', ''),
                    poster_path=data.get('poster_path', ''),
                    release_date=datetime.strptime(data.get('release_date', '2024-01-01'), '%Y-%m-%d').date(),
                    vote_average=data.get('vote_average', 0)
                )
            else:
                return Response({'error': '해당 영화를 찾을 수 없습니다.'}, status=status.HTTP_404_NOT_FOUND)
        
        # 리뷰와 댓글 조회
        reviews = Review.objects.filter(movie=movie).prefetch_related('comments').order_by('-created_at')
        serializer = ReviewSerializer(reviews, many=True)
        
        response_data = {
            'movie': {
                'title': movie.title,
                'poster_path': movie.poster_path,
                'vote_average': movie.vote_average
            },
            'reviews': serializer.data
        }
        
        return Response(response_data)
        
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

# 유저가 작성한 리뷰, 댓글 조회
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_reviews_with_comments(request):
    reviews = Review.objects.filter(user=request.user).prefetch_related('comments').order_by('-created_at')
    comments = Comment.objects.filter(user=request.user).order_by('-created_at')
    
    review_serializer = ReviewWithCommentsSerializer(reviews, many=True)
    comments_serializer = CommentSerializer(comments, many=True)

    return Response({
        'reviews': review_serializer.data,
        'comments': comments_serializer.data
        })



