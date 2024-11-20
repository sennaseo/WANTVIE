from rest_framework.response import Response
from rest_framework import status
from datetime import datetime, timedelta
from .models import Movie, Review, Comment, Genre
from .serializers import ReviewSerializer, ReviewWithCommentsSerializer, CommentSerializer, ReviewSerializer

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

# 박스오피스 디테일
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



# 좋아요 토글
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

# 좋아요 한 영화
@api_view(["GET"])
def liked_movies(request):
    """사용자가 좋아요한 영화 목록"""
    if not request.user.is_authenticated:
        return Response({"error": "로그인이 필요합니다."}, status=401)

    movies = Movie.objects.filter(liked_by=request.user).values(
        "tmdb_id", "title", "poster_path", "release_date", "vote_average"
    )

    return Response({"count": len(movies), "movies": movies})

# 신작 리스트
@api_view(['GET'])
def new_movies(request):
    # 날짜 설정 (한달 전 ~ 한달 후)
    today = datetime.now()
    one_month_ago = (today - timedelta(days=30)).strftime("%Y-%m-%d")
    one_month_later = (today + timedelta(days=30)).strftime("%Y-%m-%d")
    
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
                'title': movie.get('title'),
                'release_date': movie.get('release_date'),
                'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
                'poster': f"https://image.tmdb.org/t/p/w500{movie.get('poster_path')}" if movie.get('poster_path') else None,
                'status': '개봉 예정' if datetime.strptime(movie['release_date'], '%Y-%m-%d') > today else '상영중'
            })
    
    return Response(movies)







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

# 맑음 날씨 영화 추천
@api_view(['GET'])
def clear_weather_movies(request):
    try:
        # 1. 맑은 날씨 설정 (API 호출 없이 고정)
        weather_condition = 'Clear'
        
        # 2. 맑은 날씨에 어울리는 장르 설정
        # 맑음 → 코미디, 모험
        genres = [35, 12]
        
        # 3. TMDB에서 영화 가져오기
        movies_url = f"https://api.themoviedb.org/3/discover/movie"
        params = {
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'with_genres': ','.join(map(str, genres)),
            'sort_by': 'popularity.desc',
            'vote_average.gte': 7.0,  # 평점 7점 이상인 영화만 필터링
        }
        
        movies_response = requests.get(movies_url, params=params).json()
        
        # 상위 8개 영화 중 랜덤으로 4개 선택 (더 많은 옵션에서 선택)
        selected_movies = random.sample(movies_response['results'][:8], min(4, len(movies_response['results'])))
        
        # 4. 결과 데이터 구성
        movies = [{
            'title': movie['title'],
            'poster': f"https://image.tmdb.org/t/p/w500{movie['poster_path']}" if movie['poster_path'] else None,
            'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
            'rating': round(movie['vote_average'], 1),
            'release_date': movie['release_date']
        } for movie in selected_movies]
        
        # 맑은 날씨용 추천 메시지 목록
        clear_weather_messages = [
            "화창한 날씨, 기분 좋은 영화와 함께하세요!",
            "맑은 하늘처럼 상쾌한 영화를 준비했어요",
            "좋은 날씨에 어울리는 신나는 영화 어떠세요?",
            "햇살 가득한 오늘, 기분 좋은 영화와 함께해요"
        ]
        
        return Response({
            'weather': {
                'condition': weather_condition,
            },
            'message': random.choice(clear_weather_messages),
            'movies': movies
        })
        
    except Exception as e:
        return Response({
            'error': '영화 추천을 가져오는 중 문제가 발생했습니다.',
            'detail': str(e)
        }, status=500)

# 흐림 날씨 영화 추천 
@api_view(['GET'])
def clouds_weather_movies(request):
    try:
        # 1. 맑은 날씨 설정 (API 호출 없이 고정)
        weather_condition = 'Clouds'
        
        # 2. 맑은 날씨에 어울리는 장르 설정
        # 흐림 → 미스터리, 범죄
        genres = [9648, 80]
        
        # 3. TMDB에서 영화 가져오기
        movies_url = f"https://api.themoviedb.org/3/discover/movie"
        params = {
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'with_genres': ','.join(map(str, genres)),
            'sort_by': 'popularity.desc',
            'vote_average.gte': 7.0,  # 평점 7점 이상인 영화만 필터링
        }
        
        movies_response = requests.get(movies_url, params=params).json()
        
        # 상위 8개 영화 중 랜덤으로 4개 선택 (더 많은 옵션에서 선택)
        selected_movies = random.sample(movies_response['results'][:8], min(4, len(movies_response['results'])))
        
        # 4. 결과 데이터 구성
        movies = [{
            'title': movie['title'],
            'poster': f"https://image.tmdb.org/t/p/w500{movie['poster_path']}" if movie['poster_path'] else None,
            'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
            'rating': round(movie['vote_average'], 1),
            'release_date': movie['release_date']
        } for movie in selected_movies]
        
        # 흐린 날씨용 추천 메시지 목록
        clouds_weather_messages = [
            "흐린 날씨엔 집에서 영화 한 편 어떠세요?",
            "조용히 영화를 감상하기 좋은 날이에요",
            "흐린 하늘 아래, 특별한 영화와 함께해요",
            "오늘같이 흐린 날에는 이런 영화가 딱이에요"
        ]
        
        return Response({
            'weather': {
                'condition': weather_condition,
            },
            'message': random.choice(clouds_weather_messages),
            'movies': movies
        })
        
    except Exception as e:
        return Response({
            'error': '영화 추천을 가져오는 중 문제가 발생했습니다.',
            'detail': str(e)
        }, status=500)

# 비 날씨 영화 추천
@api_view(['GET'])
def rain_weather_movies(request):
    try:
        # 1. 맑은 날씨 설정 (API 호출 없이 고정)
        weather_condition = 'Clouds'
        
        # 2. 맑은 날씨에 어울리는 장르 설정
        # 비 → 로맨스, 드라마
        genres = [10749, 18]
        
        # 3. TMDB에서 영화 가져오기
        movies_url = f"https://api.themoviedb.org/3/discover/movie"
        params = {
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'with_genres': ','.join(map(str, genres)),
            'sort_by': 'popularity.desc',
            'vote_average.gte': 7.0,  # 평점 7점 이상인 영화만 필터링
        }
        
        movies_response = requests.get(movies_url, params=params).json()
        
        # 상위 8개 영화 중 랜덤으로 4개 선택 (더 많은 옵션에서 선택)
        selected_movies = random.sample(movies_response['results'][:8], min(4, len(movies_response['results'])))
        
        # 4. 결과 데이터 구성
        movies = [{
            'title': movie['title'],
            'poster': f"https://image.tmdb.org/t/p/w500{movie['poster_path']}" if movie['poster_path'] else None,
            'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
            'rating': round(movie['vote_average'], 1),
            'release_date': movie['release_date']
        } for movie in selected_movies]
        
        # 흐린 날씨용 추천 메시지 목록
        rain_weather_messages = [
            "비 오는 날엔 감성적인 영화가 어울려요",
            "빗소리와 함께 영화 한 편 어떠세요?",
            "우산을 접고 편안하게 영화를 감상해보세요",
            "비 오는 날에 딱 맞는 영화를 준비했어요"
        ]
        
        return Response({
            'weather': {
                'condition': weather_condition,
            },
            'message': random.choice(rain_weather_messages),
            'movies': movies
        })
        
    except Exception as e:
        return Response({
            'error': '영화 추천을 가져오는 중 문제가 발생했습니다.',
            'detail': str(e)
        }, status=500)

# 눈 날씨 영화 추천
@api_view(['GET'])
def snow_weather_movies(request):
    try:
        # 1. 맑은 날씨 설정 (API 호출 없이 고정)
        weather_condition = 'Clouds'
        
        # 2. 맑은 날씨에 어울리는 장르 설정
        # 눈 → 판타지, SF
        genres = [14, 878]
        
        # 3. TMDB에서 영화 가져오기
        movies_url = f"https://api.themoviedb.org/3/discover/movie"
        params = {
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'with_genres': ','.join(map(str, genres)),
            'sort_by': 'popularity.desc',
            'vote_average.gte': 7.0,  # 평점 7점 이상인 영화만 필터링
        }
        
        movies_response = requests.get(movies_url, params=params).json()
        
        # 상위 8개 영화 중 랜덤으로 4개 선택 (더 많은 옵션에서 선택)
        selected_movies = random.sample(movies_response['results'][:8], min(4, len(movies_response['results'])))
        
        # 4. 결과 데이터 구성
        movies = [{
            'title': movie['title'],
            'poster': f"https://image.tmdb.org/t/p/w500{movie['poster_path']}" if movie['poster_path'] else None,
            'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
            'rating': round(movie['vote_average'], 1),
            'release_date': movie['release_date']
        } for movie in selected_movies]
        
        # 흐린 날씨용 추천 메시지 목록
        snow_weather_messages = [
            "눈 내리는 날엔 따뜻한 담요와 함께 영화 한 편 어떠세요?",
            "하얀 눈이 내리는 날, 특별한 영화와 함께해요",
            "창 밖은 새하얀 눈세상, 오늘은 영화 감상하기 좋은 날이에요",
            "로맨틱한 눈 오는 날, 당신을 위한 영화를 준비했어요"
        ]
        
        return Response({
            'weather': {
                'condition': weather_condition,
            },
            'message': random.choice(snow_weather_messages),
            'movies': movies
        })
        
    except Exception as e:
        return Response({
            'error': '영화 추천을 가져오는 중 문제가 발생했습니다.',
            'detail': str(e)
        }, status=500)

# 이슬비 날씨 영화 추천
@api_view(['GET'])
def drizzle_weather_movies(request):
    try:
        # 1. 이슬비 날씨 설정 
        weather_condition = 'Drizzle'
        
        # 2. 이슬비 날씨에 어울리는 장르 설정
        # 이슬비 → 음악
        genres = [10402]
        
        # 3. TMDB에서 영화 가져오기
        movies_url = f"https://api.themoviedb.org/3/discover/movie"
        params = {
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'with_genres': ','.join(map(str, genres)),
            'sort_by': 'popularity.desc',
            'vote_average.gte': 7.0,  # 평점 7점 이상인 영화만 필터링
        }
        
        movies_response = requests.get(movies_url, params=params).json()
        
        # 상위 8개 영화 중 랜덤으로 4개 선택
        selected_movies = random.sample(movies_response['results'][:8], min(4, len(movies_response['results'])))
        
        # 4. 결과 데이터 구성
        movies = [{
            'title': movie['title'],
            'poster': f"https://image.tmdb.org/t/p/w500{movie['poster_path']}" if movie['poster_path'] else None,
            'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
            'rating': round(movie['vote_average'], 1),
            'release_date': movie['release_date']
        } for movie in selected_movies]
        
        # 이슬비 날씨용 추천 메시지 목록
        drizzle_weather_messages = [
            "보슬보슬 이슬비가 내리는 날, 음악 영화 한 편 어떠세요?",
            "부드럽게 내리는 이슬비처럼 음악 영화를 준비했어요",
            "이슬비 내리는 오늘, 특별한 영화와 함께해요",
            "가랑비가 내리는 날엔 이런 영화가 딱이에요"
        ]
        
        return Response({
            'weather': {
                'condition': weather_condition
            },
            'message': random.choice(drizzle_weather_messages),
            'movies': movies
        })
        
    except Exception as e:
        return Response({
            'error': '영화 추천을 가져오는 중 문제가 발생했습니다.',
            'detail': str(e)
        }, status=500)

# 천둥 날씨 영화 추천
@api_view(['GET'])
def thunderstorm_weather_movies(request):
    try:
        # 1. 이슬비 날씨 설정 
        weather_condition = 'Drizzle'
        
        # 2. 이슬비 날씨에 어울리는 장르 설정
        # 천둥 → 공포, 스릴러
        genres = [27, 53]
        
        # 3. TMDB에서 영화 가져오기
        movies_url = f"https://api.themoviedb.org/3/discover/movie"
        params = {
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'with_genres': ','.join(map(str, genres)),
            'sort_by': 'popularity.desc',
            'vote_average.gte': 7.0,  # 평점 7점 이상인 영화만 필터링
        }
        
        movies_response = requests.get(movies_url, params=params).json()
        
        # 상위 8개 영화 중 랜덤으로 4개 선택
        selected_movies = random.sample(movies_response['results'][:8], min(4, len(movies_response['results'])))
        
        # 4. 결과 데이터 구성
        movies = [{
            'title': movie['title'],
            'poster': f"https://image.tmdb.org/t/p/w500{movie['poster_path']}" if movie['poster_path'] else None,
            'overview': movie.get('overview', '줄거리 정보가 없습니다.'),
            'rating': round(movie['vote_average'], 1),
            'release_date': movie['release_date']
        } for movie in selected_movies]
        

        # 천둥번개 날씨용 추천 메시지 목록
        thunderstorm_weather_messages = [
        "천둥번개가 치는 날엔 긴장감 넘치는 영화 한 편 어떠세요?",
        "스릴 넘치는 날씨, 그에 어울리는 영화를 준비했어요",
        "전기가 나가기 전에 빨리 시작해보세요!",
        "흥미진진한 영화로 천둥소리를 잊어보세요"
        ]
        
        return Response({
            'weather': {
                'condition': weather_condition
            },
            'message': random.choice(thunderstorm_weather_messages),
            'movies': movies
        })
        
    except Exception as e:
        return Response({
            'error': '영화 추천을 가져오는 중 문제가 발생했습니다.',
            'detail': str(e)
        }, status=500)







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



