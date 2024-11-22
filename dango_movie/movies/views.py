from rest_framework.response import Response
from rest_framework import status, generics, filters
from datetime import datetime, timedelta
from .models import Movie, Review, Comment, Genre, Actor, Playlist
from .serializers import ReviewSerializer, ReviewWithCommentsSerializer, CommentSerializer, ReviewSerializer, MovieSerializer, ActorSerializer, MovieSearchSerializer, PlaylistListSerializer, PlaylistDetailSerializer, PlaylistCreateSerializer  

# permission Decorators
from rest_framework.decorators import permission_classes, api_view
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404, get_list_or_404
from django.db.models import Q
import requests 
import random
from django.conf import settings
from dotenv import load_dotenv
from googletrans import Translator
from datetime import datetime

# 환경변수 로드
load_dotenv()

TMDB_API_KEY = settings.TMDB_API_KEY
KOBIS_API_KEY = settings.KOBIS_API_KEY
WEATHER_API_KEY = settings.WEATHER_API_KEY
TMDB_BASE_URL = "https://api.themoviedb.org/3"
KOBIS_BASE_URL = "http://www.kobis.or.kr/kobisopenapi/webservice/rest/boxoffice/searchDailyBoxOfficeList.json"


# #  제목(로마자) 변형
# def modify_title(title):
#     """영화 제목 변형"""
#     # 숫자 변환 (로마자 -> 숫자)
#     title_variations = [title]  # 원본 제목

#     # 로마자 숫자 변환
#     if "Ⅰ" in title:
#         title_variations.append(title.replace("Ⅰ", "1"))
#         title_variations.append(title.replace("Ⅰ", "I"))
#     if "Ⅱ" in title:
#         title_variations.append(title.replace("Ⅱ", "2"))
#         title_variations.append(title.replace("Ⅱ", "II"))
#     if "Ⅲ" in title:
#         title_variations.append(title.replace("Ⅲ", "3"))
#         title_variations.append(title.replace("Ⅲ", "III"))

#     # 콜론 제거 버전 추가
#     if ":" in title:
#         title_variations.append(title.split(":")[0])

#     return title_variations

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
        "Ⅹ": ["10", "X"]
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
        "10": ["Ⅹ", "X"]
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




# 박스오피스
@api_view(["GET"])
def daily_boxoffice(request):
    """일간 박스오피스 영화 목록"""
    try:
        # 1. 박스오피스 플레이리스트 가져오기
        playlist = Playlist.objects.filter(playlist_type='BOXOFFICE').first()
        if not playlist:
            playlist = Playlist.objects.create(
                title='박스오피스',
                playlist_type='BOXOFFICE'
            )
            
        # 2. 박스오피스 데이터 가져오기 (영화진흥위원회)
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")
        kobis_response = requests.get(
            KOBIS_BASE_URL,
            params={
                "key": KOBIS_API_KEY, 
                "targetDt": yesterday
            }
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
                        "language": "ko-KR"
                    }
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
                                "%Y-%m-%d"
                            ).date()
                        }
                    )
                    
                    # 플레이리스트에 영화 추가
                    playlist.movies.add(movie_obj)
                    
                    # 응답용 데이터 추가
                    boxoffice_movies.append({
                        "rank": movie["rank"],
                        "movie_id": movie_obj.movie_id,  # movie_id 추가
                        "title": movie_obj.title,
                        "poster": f"https://image.tmdb.org/t/p/w500{movie_obj.poster_path}" if movie_obj.poster_path else None,
                        "overview": movie_obj.overview,
                        "vote_average": round(movie_obj.vote_average, 1),
                        "release_date": movie_obj.release_date
                    })
            
            # 모든 제목 변형으로 검색해도 찾지 못한 경우
            if not movie_found:
                boxoffice_movies.append({
                    "rank": movie["rank"],
                    "movie_id": None,  # movie_id를 None으로 설정
                    "title": original_title,
                    "poster": None,
                    "overview": "정보를 찾을 수 없습니다.",
                    "vote_average": 0,
                    "release_date": datetime.now().date()
                })
        
        return Response(boxoffice_movies)
            
    except Exception as e:
        return Response({"error": str(e)}, status=500)

# 유저 추천 영화
@api_view(["GET"])
def recommend_movies(request):
    """사용자 맞춤 영화 추천"""
    # 1. 인증 확인
    if not request.user.is_authenticated:
        return Response({"error": "로그인이 필요합니다."}, status=401)
    
    # 2. 사용자의 추천 플레이리스트 확인/생성
    playlist = Playlist.objects.filter(
        playlist_type='USER_RECOMMEND',
        creator=request.user
    ).first()
    
    if not playlist:
        playlist = Playlist.objects.create(
            title='맞춤 추천 영화',
            playlist_type='USER_RECOMMEND',
            creator=request.user
        )
    
    try:
        # 3. 선호 장르 기반 영화 가져오기
        genre_ids = request.user.preferred_genres.values_list("id", flat=True)
        if genre_ids:
            response = requests.get(
                f"{TMDB_BASE_URL}/discover/movie",
                params={
                    "api_key": TMDB_API_KEY,
                    "language": "ko-KR",
                    "with_genres": ",".join(map(str, genre_ids)),
                    "sort_by": "popularity.desc",
                    "vote_average.gte": 7
                }
            )
            
            if response.status_code == 200:
                # 기존 추천 영화 제거
                playlist.movies.clear()
                
                # 새로운 추천 영화 저장
                for movie_data in response.json().get("results", [])[:10]:
                    movie, _ = Movie.objects.get_or_create(
                        movie_id=movie_data['id'],
                        defaults={
                            'title': movie_data['title'],
                            'overview': movie_data.get('overview', '줄거리 정보가 없습니다.'),
                            'poster_path': movie_data.get('poster_path'),
                            'release_date': datetime.strptime(
                                movie_data.get('release_date', '2024-01-01'), 
                                '%Y-%m-%d'
                            ).date(),
                            'vote_average': movie_data.get('vote_average', 0)
                        }
                    )
                    playlist.movies.add(movie)
        
        # 4. 응답 데이터 구성
        recommended_movies = [{
            'id': movie.movie_id,
            'title': movie.title,
            'overview': movie.overview,
            'poster': f"https://image.tmdb.org/t/p/w500{movie.poster_path}" if movie.poster_path else None,
            'vote_average': round(movie.vote_average, 1)
        } for movie in playlist.movies.all()]

        return Response({
            'count': len(recommended_movies),
            'movies': recommended_movies
        })

    except Exception as e:
        return Response({'error': str(e)}, status=500)

# 단편 영화(점심시간)
@api_view(["GET"])
def short_movies(request):
    """30분 이하의 단편 영화 목록을 제공하는 API"""
    page = int(request.GET.get('page', 1))
    
    # 1. 기존 단편영화 플레이리스트 확인
    playlist = Playlist.objects.filter(
        playlist_type='SHORT',
        title='단편영화 (점심시간)'
    ).first()
    
    # 2. 플레이리스트가 없거나 영화가 없는 경우 TMDB에서 데이터 가져오기
    if not playlist or not playlist.movies.exists():
        # 2-1. 플레이리스트 생성
        playlist = Playlist.objects.create(
            title='단편영화 (점심시간)',
            description='30분 이하로 즐길 수 있는 단편영화 모음',
            playlist_type='SHORT',
            creator=request.user if request.user.is_authenticated else None
        )
        
        # 2-2. TMDB에서 영화 검색
        translator = Translator()
        found_movies = []
        
        response = requests.get(
            f"{TMDB_BASE_URL}/search/movie",
            params={
                "api_key": TMDB_API_KEY,
                "language": "ko-KR",
                "query": "short film",
                "page": page,
                "include_adult": False
            }
        )
        
        for movie_data in response.json().get("results", []):
            # 영화 상세 정보 가져오기
            detail = requests.get(
                f"{TMDB_BASE_URL}/movie/{movie_data['id']}",
                params={
                    "api_key": TMDB_API_KEY,
                    "language": "ko-KR"
                }
            ).json()
            
            runtime = detail.get("runtime", 0)
            if 0 < runtime <= 30:
                # 줄거리 번역
                overview = movie_data.get("overview") or detail.get("overview", "")
                if overview and not any(0xAC00 <= ord(c) <= 0xD7A3 for c in overview):
                    try:
                        overview = translator.translate(overview, dest='ko').text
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
                    playlist_order=len(found_movies)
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
    
    return Response({
        "current_page": page,
        "total_count": movies.count(),
        "movies": [{
            "id": movie.movie_id,
            "title": movie.title,
            "release_date": movie.release_date,
            "runtime": movie.runtime,
            "overview": movie.overview,
            "vote_average": round(movie.vote_average, 1) if movie.vote_average else 0,
            "poster": (
                f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
                if movie.poster_path else None
            )
        } for movie in movies_page]
    })

# 신작 리스트
@api_view(['GET'])
def new_movies(request):
    """최근 한달 전후의 신작 영화 목록을 제공하는 API"""
    
    # 1. 신작 플레이리스트 확인 또는 생성
    playlist = Playlist.objects.filter(
        playlist_type='NEW',
        title='신작 영화'
    ).first()
    
    if not playlist:
        playlist = Playlist.objects.create(
            title='신작 영화',
            description='최근 한달 전후의 신작 영화 목록',
            playlist_type='NEW',
            creator=request.user if request.user.is_authenticated else None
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
                'api_key': TMDB_API_KEY,
                'language': 'ko-KR',
                'region': 'KR',
                'release_date.gte': one_month_ago.strftime("%Y-%m-%d"),
                'release_date.lte': one_month_later.strftime("%Y-%m-%d"),
                'sort_by': 'release_date.desc',
            }
        )
        
        if response.status_code == 200:
            movies_data = response.json().get('results', [])
            
            for idx, movie_data in enumerate(movies_data):
                if movie_data.get('release_date'):
                    # 영화 데이터 저장 또는 업데이트
                    movie, created = Movie.objects.update_or_create(
                        movie_id=movie_data['id'],
                        defaults={
                            'title': movie_data['title'],
                            'overview': movie_data.get('overview', '줄거리 정보가 없습니다.'),
                            'poster_path': movie_data.get('poster_path'),
                            'release_date': datetime.strptime(
                                movie_data['release_date'], 
                                "%Y-%m-%d"
                            ).date(),
                            'vote_average': movie_data.get('vote_average', 0),
                            'playlist_order': idx
                        }
                    )
                    
                    # 플레이리스트에 영화 추가
                    playlist.movies.add(movie)
            
            # 플레이리스트 업데이트 시간 갱신
            playlist.save()

    # 5. 영화 목록 반환
    movies_list = [{
        'id': movie.movie_id,
        'title': movie.title,
        'release_date': movie.release_date,
        'overview': movie.overview,
        'poster': (
            f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
            if movie.poster_path else None
        ),
        'vote_average': round(movie.vote_average, 1) if movie.vote_average else 0,
        'status': '상영중' if one_month_ago.date() <= movie.release_date <= today.date() else '개봉예정'
    } for movie in playlist.movies.all()]

    return Response(movies_list)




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
    """특정 장르의 개봉 예정 영화 목록 조회"""
    
    # 1. 장르 확인
    if genre not in GENRE_IDS:
        return Response({'error': '지원하지 않는 장르입니다.'}, status=400)
    
    # 2. 플레이리스트 확인 또는 생성
    playlist = Playlist.objects.filter(
        playlist_type='NEW_GENRE',
        title=f'장르별 신작: {genre}'
    ).first()
    
    if not playlist:
        playlist = Playlist.objects.create(
            title=f'장르별 신작: {genre}',
            playlist_type='NEW_GENRE',
            creator=request.user if request.user.is_authenticated else None
        )

    # 3. TMDB에서 영화 가져오기
    today = datetime.now()
    
    response = requests.get(
        "https://api.themoviedb.org/3/discover/movie",
        params={
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'region': 'KR',
            'release_date.gte': today.strftime("%Y-%m-%d"),
            'release_date.lte': (today + timedelta(days=90)).strftime("%Y-%m-%d"),
            'sort_by': 'popularity.desc',
            'with_genres': GENRE_IDS[genre]
        }
    )
    
    if response.status_code == 200:
        # 기존 영화 제거
        playlist.movies.clear()
        
        # 새로운 영화 추가
        for idx, movie_data in enumerate(response.json().get('results', [])):
            if movie_data.get('release_date'):
                # create 대신 get_or_create 사용
                movie, _ = Movie.objects.get_or_create(
                    movie_id=movie_data['id'],
                    defaults={
                        'title': movie_data['title'],
                        'overview': movie_data.get('overview', '줄거리 정보가 없습니다.'),
                        'poster_path': movie_data.get('poster_path'),
                        'release_date': datetime.strptime(
                            movie_data['release_date'], 
                            "%Y-%m-%d"
                        ).date(),
                        'vote_average': movie_data.get('vote_average', 0),
                        'playlist_order': idx
                    }
                )
                playlist.movies.add(movie)
    
    # 4. 영화 목록 반환
    movies = [{
        'id': movie.movie_id,
        'title': movie.title,
        'release_date': movie.release_date,
        'overview': movie.overview,
        'poster': (
            f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
            if movie.poster_path else None
        ),
        'vote_average': round(movie.vote_average, 1) if movie.vote_average else 0,
        'status': '개봉 예정'
    } for movie in playlist.movies.all().order_by('playlist_order')]

    return Response(movies)

# 개봉 예정 영화(공포,미스테리,스릴러,범죄)
@api_view(['GET'])
def new_thriller_movies(request):
    """공포/미스테리/스릴러/범죄 장르의 개봉 예정 영화 목록 조회"""
    # 1. 플레이리스트 확인 또는 생성
    playlist = Playlist.objects.filter(
        playlist_type='NEW_THRILLER',
        title='스릴러 신작 영화'
    ).first()
    
    if not playlist:
        playlist = Playlist.objects.create(
            title='스릴러 신작 영화',
            description='공포/미스테리/스릴러/범죄 장르의 개봉 예정작',
            playlist_type='NEW_THRILLER',
            creator=request.user if request.user.is_authenticated else None
        )
    
    # 2. TMDB API 호출 준비
    today = datetime.now().strftime("%Y-%m-%d")
    three_months = (datetime.now() + timedelta(days=90)).strftime("%Y-%m-%d")
    
    genre_ids = {
        '공포': 27,
        '미스테리': 9648,
        '스릴러': 53,
        '범죄': 80
    }
    
    # 3. 영화 데이터 수집 및 저장
    playlist.movies.clear()  # 기존 영화 제거
    
    for genre_name, genre_id in genre_ids.items():
        response = requests.get(
            "https://api.themoviedb.org/3/discover/movie",
            params={
                'api_key': TMDB_API_KEY,
                'language': 'ko-KR',
                'region': 'KR',
                'release_date.gte': today,
                'release_date.lte': three_months,
                'with_genres': genre_id,
                'sort_by': 'popularity.desc',
            }
        )
        
        if response.status_code == 200:
            for movie_data in response.json().get('results', []):
                if not movie_data.get('release_date'):
                    continue
                    
                # 영화 저장 또는 가져오기
                movie, _ = Movie.objects.get_or_create(
                    movie_id=movie_data['id'],
                    defaults={
                        'title': movie_data['title'],
                        'overview': movie_data.get('overview', '줄거리 정보가 없습니다.'),
                        'poster_path': movie_data.get('poster_path'),
                        'release_date': datetime.strptime(
                            movie_data['release_date'], 
                            '%Y-%m-%d'
                        ).date(),
                        'vote_average': movie_data.get('vote_average', 0)
                    }
                )
                
                # 플레이리스트에 추가
                playlist.movies.add(movie)
    
    # 4. 영화 목록 반환
    movies = [{
        'id': movie.movie_id,
        'title': movie.title,
        'release_date': movie.release_date,
        'overview': movie.overview,
        'poster': (
            f"https://image.tmdb.org/t/p/w500{movie.poster_path}"
            if movie.poster_path else None
        ),
        'vote_average': round(movie.vote_average, 1) if movie.vote_average else 0,
        'status': '개봉 예정'
    } for movie in playlist.movies.all().order_by('-release_date')]

    return Response(movies)

# 개봉 예정 영화(판타지,SF)
@api_view(['GET'])
def new_fantasy_movies(request):
    """판타지/SF 장르의 개봉 예정 영화 목록 조회"""
    # 1. 플레이리스트 확인 또는 생성
    playlist = Playlist.objects.filter(playlist_type='NEW_FANTASY').first()
    if not playlist:
        playlist = Playlist.objects.create(
            title='판타지/SF 신작 영화',
            playlist_type='NEW_FANTASY'
        )

    # 2. TMDB API로 영화 가져오기
    today = datetime.now()
    response = requests.get(
        "https://api.themoviedb.org/3/discover/movie",
        params={
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'region': 'KR',
            'release_date.gte': today.strftime("%Y-%m-%d"),
            'release_date.lte': (today + timedelta(days=90)).strftime("%Y-%m-%d"),
            'with_genres': '14|878',  # 판타지(14) 또는 SF(878)
            'sort_by': 'popularity.desc',
        }
    )
    
    # 3. 영화 저장 및 플레이리스트 업데이트
    if response.status_code == 200:
        # 기존 영화 제거
        playlist.movies.clear()
        
        # 새 영화 추가
        for movie_data in response.json().get('results', []):
            if movie_data.get('release_date'):
                movie, _ = Movie.objects.get_or_create(
                    movie_id=movie_data['id'],
                    defaults={
                        'title': movie_data['title'],
                        'overview': movie_data.get('overview', '줄거리 정보가 없습니다.'),
                        'poster_path': movie_data.get('poster_path'),
                        'release_date': datetime.strptime(movie_data['release_date'], '%Y-%m-%d').date(),
                        'vote_average': movie_data.get('vote_average', 0)
                    }
                )
                playlist.movies.add(movie)
    
    # 4. 영화 목록 반환
    movies = [{
        'id': movie.movie_id,
        'title': movie.title,
        'release_date': movie.release_date,
        'overview': movie.overview,
        'poster': f"https://image.tmdb.org/t/p/w500{movie.poster_path}" if movie.poster_path else None,
        'vote_average': round(movie.vote_average, 1) if movie.vote_average else 0,
        'status': '개봉 예정'
    } for movie in playlist.movies.all().order_by('-release_date')]

    return Response(movies)

# 개봉 예정 영화(전쟁, 역사)
@api_view(['GET'])
def new_war_movies(request):
    """전쟁/역사 장르의 개봉 예정 영화 목록 조회"""
    # 1. 플레이리스트 확인 또는 생성
    playlist = Playlist.objects.filter(playlist_type='NEW_WAR').first()
    if not playlist:
        playlist = Playlist.objects.create(
            title='전쟁/역사 신작 영화',
            playlist_type='NEW_WAR'
        )

    # 2. TMDB API로 영화 가져오기
    today = datetime.now()
    response = requests.get(
        "https://api.themoviedb.org/3/discover/movie",
        params={
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'region': 'KR',
            'release_date.gte': today.strftime("%Y-%m-%d"),
            'release_date.lte': (today + timedelta(days=90)).strftime("%Y-%m-%d"),
            'with_genres': '10752|36',  # 전쟁(10752) 또는 역사(36)
            'sort_by': 'popularity.desc',
        }
    )
    
    # 3. 영화 저장 및 플레이리스트 업데이트
    if response.status_code == 200:
        # 기존 영화 제거
        playlist.movies.clear()
        
        # 새 영화 추가
        for movie_data in response.json().get('results', []):
            if movie_data.get('release_date'):
                movie, _ = Movie.objects.get_or_create(
                    movie_id=movie_data['id'],
                    defaults={
                        'title': movie_data['title'],
                        'overview': movie_data.get('overview', '줄거리 정보가 없습니다.'),
                        'poster_path': movie_data.get('poster_path'),
                        'release_date': datetime.strptime(movie_data['release_date'], '%Y-%m-%d').date(),
                        'vote_average': movie_data.get('vote_average', 0)
                    }
                )
                playlist.movies.add(movie)
    
    # 4. 영화 목록 반환
    movies = [{
        'id': movie.movie_id,
        'title': movie.title,
        'release_date': movie.release_date,
        'overview': movie.overview,
        'poster': f"https://image.tmdb.org/t/p/w500{movie.poster_path}" if movie.poster_path else None,
        'vote_average': round(movie.vote_average, 1) if movie.vote_average else 0,
        'status': '개봉 예정'
    } for movie in playlist.movies.all().order_by('-release_date')]

    return Response(movies)

# 개봉 예정 영화(애니메이션, 모험)
@api_view(['GET'])
def new_animation_movies(request):
    """애니메이션/모험 장르의 개봉 예정 영화 목록 조회"""
    # 1. 플레이리스트 확인 또는 생성
    playlist = Playlist.objects.filter(playlist_type='NEW_ANIMATION').first()
    if not playlist:
        playlist = Playlist.objects.create(
            title='애니메이션/모험 신작 영화',
            playlist_type='NEW_ANIMATION'
        )

    # 2. TMDB API로 영화 가져오기
    today = datetime.now()
    response = requests.get(
        "https://api.themoviedb.org/3/discover/movie",
        params={
            'api_key': TMDB_API_KEY,
            'language': 'ko-KR',
            'region': 'KR',
            'release_date.gte': today.strftime("%Y-%m-%d"),
            'release_date.lte': (today + timedelta(days=90)).strftime("%Y-%m-%d"),
            'with_genres': '16|12',  # 애니메이션(16) 또는 모험(12)
            'sort_by': 'popularity.desc',
        }
    )
    
    # 3. 영화 저장 및 플레이리스트 업데이트
    if response.status_code == 200:
        # 기존 영화 제거
        playlist.movies.clear()
        
        # 새 영화 추가
        for movie_data in response.json().get('results', []):
            if movie_data.get('release_date'):
                movie, _ = Movie.objects.get_or_create(
                    movie_id=movie_data['id'],
                    defaults={
                        'title': movie_data['title'],
                        'overview': movie_data.get('overview', '줄거리 정보가 없습니다.'),
                        'poster_path': movie_data.get('poster_path'),
                        'release_date': datetime.strptime(movie_data['release_date'], '%Y-%m-%d').date(),
                        'vote_average': movie_data.get('vote_average', 0)
                    }
                )
                playlist.movies.add(movie)
    
    # 4. 영화 목록 반환
    movies = [{
        'id': movie.movie_id,
        'title': movie.title,
        'release_date': movie.release_date,
        'overview': movie.overview,
        'poster': f"https://image.tmdb.org/t/p/w500{movie.poster_path}" if movie.poster_path else None,
        'vote_average': round(movie.vote_average, 1) if movie.vote_average else 0,
        'status': '개봉 예정'
    } for movie in playlist.movies.all().order_by('-release_date')]

    return Response(movies)





# 오늘 날씨 영화 추천
@api_view(['GET'])
def daily_weather_movies(request):
    """현재 날씨에 맞는 두 장르의 영화 추천"""
    try:
        # 1. 날씨 확인
        weather = requests.get(
            "http://api.openweathermap.org/data/2.5/weather",
            params={
                'q': 'Seoul',
                'appid': WEATHER_API_KEY,
                'units': 'metric'
            }
        ).json()
        
        weather_type = weather['weather'][0]['main']
        temperature = weather['main']['temp']

        # 2. 날씨별 장르 선택 (각 날씨마다 2개 장르의 영화 2개씩)
        genre_pairs = {
            'Clear': ([35], [12]),      # 맑음: (코미디), (모험)
            'Clouds': ([9648], [80]),   # 흐림: (미스터리), (범죄)
            'Rain': ([10749], [18]),    # 비: (로맨스), (드라마)
            'Snow': ([14], [878]),      # 눈: (판타지), (SF)
        }.get(weather_type, ([28], [35]))  # 기본: (액션), (코미디)

        # 3. 플레이리스트 가져오기
        playlist = Playlist.objects.filter(
            playlist_type='WEATHER',
            weather_type=weather_type
        ).first()
        
        if not playlist:
            playlist = Playlist.objects.create(
                title=f'날씨별 추천: {weather_type}',
                playlist_type='WEATHER',
                weather_type=weather_type
            )

        # 4. 두 장르별로 영화 가져오기
        playlist.movies.clear()
        selected_movies = []

        for genre_id in genre_pairs:  # 각 장르별로 반복
            response = requests.get(
                "https://api.themoviedb.org/3/discover/movie",
                params={
                    'api_key': TMDB_API_KEY,
                    'language': 'ko-KR',
                    'with_genres': ','.join(map(str, genre_id)),
                    'sort_by': 'popularity.desc'
                }
            )
            
            if response.status_code == 200:
                # 각 장르당 2개씩 랜덤 선택
                movies = response.json()['results'][:6]
                if movies:
                    selected = random.sample(movies, min(2, len(movies)))
                    selected_movies.extend(selected)

        # 5. 선택된 영화 저장
        for movie_data in selected_movies:
            movie, _ = Movie.objects.get_or_create(
                movie_id=movie_data['id'],
                defaults={
                    'title': movie_data['title'],
                    'overview': movie_data.get('overview', '줄거리 정보가 없습니다.'),
                    'poster_path': movie_data.get('poster_path'),
                    'release_date': datetime.strptime(
                        movie_data['release_date'], 
                        '%Y-%m-%d'
                    ).date(),
                    'vote_average': movie_data.get('vote_average', 0)
                }
            )
            playlist.movies.add(movie)

        # 6. 응답 데이터
        weather_messages = {
            'Clear': '맑은 날엔 코미디와 모험 영화!',
            'Clouds': '흐린 날엔 미스터리와 범죄 영화!',
            'Rain': '비 오는 날엔 로맨스와 드라마!',
            'Snow': '눈 오는 날엔 판타지와 SF 영화!'
        }

        return Response({
            'weather': {
                'condition': weather_type,
                'temperature': f'{temperature}°C'
            },
            'message': weather_messages.get(weather_type, '오늘은 이런 영화 어때요?'),
            'movies': [{
                'id': movie.movie_id,
                'title': movie.title,
                'poster': f"https://image.tmdb.org/t/p/w500{movie.poster_path}" if movie.poster_path else None,
                'overview': movie.overview,
                'rating': round(movie.vote_average, 1),
                'release_date': movie.release_date
            } for movie in playlist.movies.all()]
        })

    except Exception as e:
        return Response({'error': str(e)}, status=500)

# 날씨별 영화(장르)추천
@api_view(['GET'])
def weather_movies(request, weather):
    """특정 날씨에 맞는 영화 추천"""
    try:
        # 1. 날씨별 장르 매핑
        weather_data = {
            'clear': {'genres': [35, 12], 'message': "맑은 날엔 코미디와 모험 영화!"}, # 코미디, 모험
            'clouds': {'genres': [9648, 80], 'message': "흐린 날엔 미스터리와 범죄 영화!"}, # 미스터리, 범죄
            'rain': {'genres': [10749, 18], 'message': "비 오는 날엔 로맨스와 드라마!"}, # 로맨스, 드라마
            'snow': {'genres': [14, 878], 'message': "눈 오는 날엔 판타지와 SF 영화!"}, # 판타지, SF
            'drizzle': {'genres': [10402, 10749], 'message': "이슬비에는 음악과 로맨스 영화!"}, # 음악, 로맨스
            'thunderstorm': {'genres': [27, 53], 'message': "천둥번개가 칠 땐 공포와 스릴러 영화!"}, # 공포, 스릴러
            'mist': {'genres': [9648, 27], 'message': "안개 낀 날엔 미스터리와 공포 영화!"}, # 미스터리, 공포
            'dust': {'genres': [28, 37], 'message': "흙먼지 날리는 날엔 액션과 서부 영화!"} # 액션, 서부
        }

        if weather.lower() not in weather_data:
            return Response({'error': '지원하지 않는 날씨입니다.'}, status=400)

        # 2. 플레이리스트 가져오기 또는 생성
        playlist = Playlist.objects.filter(
            playlist_type='WEATHER_DETAIL',
            weather_type=weather.upper()
        ).first()

        if not playlist:
            playlist = Playlist.objects.create(
                title=f'날씨별 추천: {weather}',
                playlist_type='WEATHER_DETAIL',
                weather_type=weather.upper()
            )

        # 3. TMDB에서 영화 가져오기
        response = requests.get(
            "https://api.themoviedb.org/3/discover/movie",
            params={
                'api_key': settings.TMDB_API_KEY,
                'language': 'ko-KR',
                'with_genres': ','.join(map(str, weather_data[weather.lower()]['genres'])),
                'sort_by': 'popularity.desc',
                'vote_average.gte': 7.0
            }
        )

        if response.status_code == 200:
            # 기존 영화 제거하고 새로운 영화 추가
            playlist.movies.clear()
            
            # 상위 8개 중 4개 랜덤 선택
            movies = random.sample(response.json()['results'][:8], 4)
            
            for movie_data in movies:
                movie, _ = Movie.objects.get_or_create(
                    movie_id=movie_data['id'],
                    defaults={
                        'title': movie_data['title'],
                        'overview': movie_data.get('overview', '줄거리 정보가 없습니다.'),
                        'poster_path': movie_data.get('poster_path'),
                        'release_date': datetime.strptime(
                            movie_data['release_date'], 
                            '%Y-%m-%d'
                        ).date(),
                        'vote_average': movie_data.get('vote_average', 0)
                    }
                )
                playlist.movies.add(movie)

        # 4. 응답 데이터
        return Response({
            'message': weather_data[weather.lower()]['message'],
            'movies': [{
                'id': movie.movie_id,
                'title': movie.title,
                'poster': f"https://image.tmdb.org/t/p/w500{movie.poster_path}" if movie.poster_path else None,
                'overview': movie.overview,
                'rating': round(movie.vote_average, 1),
                'release_date': movie.release_date
            } for movie in playlist.movies.all()]
        })

    except Exception as e:
        return Response({'error': str(e)}, status=500)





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




# 플레이 리스트 좋아요 기능
@api_view(['POST'])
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

    return Response({
        "is_liked": is_liked,
        "like_count": playlist.like_users.count()
    })

# 유저가 좋아요한 플레이 리스트
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def liked_playlists(request):
    """유저가 좋아요한 플레이리스트 목록"""
    playlists = Playlist.objects.filter(like_users=request.user)
    
    return Response({
        "count": len(playlists),
        "playlists": [{
            "id": playlist.id,
            "title": playlist.title,
            "playlist_type": playlist.playlist_type,
            "weather_type": playlist.weather_type,
            "movie_count": playlist.movies.count(),
            "created_at": playlist.created_at,
            "movies": [{
                "id": movie.movie_id,
                "title": movie.title,
                "poster": f"https://image.tmdb.org/t/p/w500{movie.poster_path}" if movie.poster_path else None,
                "vote_average": round(movie.vote_average, 1)
            } for movie in playlist.movies.all()[:4]]  # 미리보기용 4개만
        } for playlist in playlists]
    })




# 영화 디테일
@api_view(["GET"])
def movie_detail(request, movie_id):
    """영화 상세 정보 조회"""
    try:
        # 1. TMDB 영화 정보 가져오기
        response = requests.get(
            f"{TMDB_BASE_URL}/movie/{movie_id}",
            params={
                "api_key": TMDB_API_KEY,
                "language": "ko-KR"
            }
        )
        
        if response.status_code != 200:
            return Response({"error": "영화를 찾을 수 없습니다."}, status=404)
        
        movie_data = response.json()
        
        # 2. Movie 모델에 저장
        movie, _ = Movie.objects.get_or_create(
            movie_id=movie_id,
            defaults={
                'title': movie_data['title'],
                'overview': movie_data.get('overview', '줄거리 정보가 없습니다.'),
                'poster_path': movie_data.get('poster_path'),
                'release_date': datetime.strptime(movie_data.get('release_date', '2024-01-01'), '%Y-%m-%d').date(),
                'vote_average': movie_data.get('vote_average', 0)
            }
        )
        
        # 3. 응답 데이터 구성
        movie_info = {
            'id': movie.movie_id,
            'title': movie.title,
            'original_title': movie_data['original_title'],
            'overview': movie.overview,
            'release_date': movie.release_date,
            'runtime': movie_data.get('runtime'),
            'vote_average': round(movie.vote_average, 1),
            'genres': [genre['name'] for genre in movie_data.get('genres', [])],
            'poster': f"https://image.tmdb.org/t/p/w500{movie.poster_path}" if movie.poster_path else None
        }
        
        # 4. 선택적으로 추가 정보 가져오기
        # 스틸컷
        images_response = requests.get(
            f"{TMDB_BASE_URL}/movie/{movie_id}/images",
            params={"api_key": TMDB_API_KEY}
        )
        if images_response.status_code == 200:
            movie_info['stills'] = [
                f"https://image.tmdb.org/t/p/original{img['file_path']}"
                for img in images_response.json().get('backdrops', [])[:5]
            ]
        
        # 출연진
        credits_response = requests.get(
            f"{TMDB_BASE_URL}/movie/{movie_id}/credits",
            params={"api_key": TMDB_API_KEY}
        )
        if credits_response.status_code == 200:
            movie_info['cast'] = [
                {
                    'name': actor['name'],
                    'character': actor['character'],
                    'profile_path': f"https://image.tmdb.org/t/p/w185{actor['profile_path']}" if actor.get('profile_path') else None
                }
                for actor in credits_response.json().get('cast', [])[:5]
            ]

        return Response(movie_info)

    except Exception as e:
        return Response({'error': str(e)}, status=500)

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
       'api_key': TMDB_API_KEY,
       'query': title,
       'language': 'ko-KR',
       'page': 1
   }
   
   try:
       print(f"TMDB 검색 시작: {title}")
       search_response = requests.get(search_url, params=search_params)
       search_response.raise_for_status()
       movies_data = search_response.json().get('results', [])
       
       if not movies_data:
           return []
       
       print(f"검색된 영화 수: {len(movies_data)}")
       saved_movies = []
       
       # 상위 5개만 처리
       for movie_data in movies_data[:5]:
           movie_id = movie_data['id']
           
           # 이미 DB에 있는지 확인
           existing_movie = Movie.objects.filter(movie_id=movie_id).first()
           if existing_movie:
               saved_movies.append(existing_movie)
               continue
           
           # 영화 상세 정보 가져오기
           detail_url = f"{TMDB_BASE_URL}/movie/{movie_id}"
           detail_params = {
               'api_key': TMDB_API_KEY,
               'language': 'ko-KR'
           }
           
           detail_response = requests.get(detail_url, params=detail_params)
           detail_response.raise_for_status()
           movie_details = detail_response.json()
           
           print(f"영화 상세 정보 가져옴: {movie_details.get('title')}")
           
           # 장르 처리 - bulk create/update 사용
           genre_objs = []
           for genre_data in movie_details.get('genres', []):
               genre_objs.append(Genre(
                   id=genre_data['id'],
                   name=genre_data['name']
               ))
           Genre.objects.bulk_create(genre_objs, ignore_conflicts=True)
           
           # 영화 저장
           movie = Movie.objects.create(
               movie_id=movie_details['id'],
               title=movie_details['title'],
               overview=movie_details.get('overview', ''),
               poster_path=movie_details.get('poster_path', ''),
               release_date=movie_details.get('release_date'),
               vote_average=movie_details.get('vote_average', 0.0),
               runtime=movie_details.get('runtime', 0)
           )
           
           # 장르 연결
           genre_ids = [genre['id'] for genre in movie_details.get('genres', [])]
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
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def movie_search(request):
   """영화 검색 및 필터링"""
   search_query = request.GET.get('query', '')
   
   print(f"검색 요청 - 검색어: {search_query}")
   
   # 검색어가 없으면 바로 최신 영화 반환
   if not search_query:
       movies = Movie.objects.all().order_by('-release_date')[:10]
       serializer = MovieSearchSerializer(movies, many=True)
       return Response(serializer.data)
   
   # 1. DB에서 먼저 검색 (원본 검색어로만)
   movies = Movie.objects.filter(
       Q(title__icontains=search_query) | 
       Q(overview__icontains=search_query)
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
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def playlist_list_or_create(request):
    """
    GET: 사용자의 커스텀 플레이리스트 목록 조회
    POST: 새로운 커스텀 플레이리스트 생성
    """
    if request.method == 'GET':
        # 검색, 정렬 파라미터 처리
        search_query = request.GET.get('search', '')
        ordering = request.GET.get('ordering', '-created_at')
        
        playlists = Playlist.objects.filter(
            creator=request.user,
            playlist_type='CUSTOM',
            is_active=True
        )
        
        if search_query:
            playlists = playlists.filter(
                Q(title__icontains=search_query) |
                Q(description__icontains=search_query)
            )
        
        playlists = playlists.order_by(ordering)
        serializer = PlaylistListSerializer(playlists, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = PlaylistCreateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(
                creator=request.user,
                playlist_type='CUSTOM'
            )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# 플레이 리스트 상세정보 조회, 수정, 삭제
@api_view(['GET', 'PUT', 'DELETE'])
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
        playlist_type='CUSTOM',
        is_active=True
    )
    
    if request.method == 'GET':
        serializer = PlaylistDetailSerializer(playlist)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = PlaylistCreateSerializer(playlist, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        playlist.is_active = False
        playlist.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


# # 박스오피스 디테일(영화진흥위원회 API사용)
# @api_view(["GET"])
# def boxoffice_detail(request, movie_id):
#     # 어제 날짜 구하기 (YYYYMMDD 형식)
#     yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")

#     # 영화진흥위원회 API 파라미터
#     kobis_url = KOBIS_BASE_URL
#     kobis_params = {"key": KOBIS_API_KEY, "targetDt": yesterday}

#     response = requests.get(kobis_url, params=kobis_params)
#     movies = response.json()["boxOfficeResult"]["dailyBoxOfficeList"]
    
#     # URL에서 받은 movie_id와 일치하는 영화 찾기
#     target_movie = None
#     for movie in movies:
#         if movie["rank"] == str(movie_id):  # rank와 movie_id 비교
#             target_movie = movie
#             break
    
#     if not target_movie:
#         return Response({"error": "해당 영화를 찾을 수 없습니다."}, status=404)
    
#     # 기본 영화 정보 구성
#     movie_info = {
#         "rank": target_movie["rank"],
#         "title": target_movie["movieNm"],
#         "openDate": target_movie["openDt"],
#         "audiCnt": target_movie["audiCnt"],  # 해당일 관객수
#         "audiAcc": target_movie["audiAcc"],  # 누적 관객수
#         "salesAcc": target_movie["salesAcc"],  # 누적 매출액
#         "salesShare": target_movie["salesShare"],  # 해당일 상영점유율
#     }

#     # TMDB에서 추가 정보 검색
#     search_titles = modify_title(target_movie["movieNm"])
    
#     found = False
#     for search_title in search_titles:
#         if found:
#             break

#         # TMDB 검색
#         tmdb_url = f"{TMDB_BASE_URL}/search/movie"
#         params = {
#             "api_key": TMDB_API_KEY,
#             "query": search_title,
#             "language": "ko-KR",
#         }

#         r = requests.get(tmdb_url, params=params)
#         data = r.json()

#         if data["results"]:
#             result = data["results"][0]
#             movie_id = result["id"]

#             # 영화 상세 정보 가져오기
#             detail_url = f"{TMDB_BASE_URL}/movie/{movie_id}"
#             detail_params = {
#                 "api_key": TMDB_API_KEY,
#                 "language": "ko-KR",
#             }
#             detail_response = requests.get(detail_url, params=detail_params)
#             detail_data = detail_response.json()

#             # 영화 정보 추가
#             movie_info.update({
#                 "poster": f"https://image.tmdb.org/t/p/w500{result['poster_path']}" if result.get('poster_path') else None,
#                 "overview": result.get("overview", "줄거리 정보가 없습니다."),
#                 "vote_average": round(result.get("vote_average", 0), 1),
#                 "genres": [genre["name"] for genre in detail_data.get("genres", [])],
#                 "runtime": detail_data.get("runtime"),
#                 "original_title": detail_data.get("original_title"),
#                 "release_date": detail_data.get("release_date"),
#             })

#             # 스틸컷 가져오기
#             stills_url = f"{TMDB_BASE_URL}/movie/{movie_id}/images"
#             stills = requests.get(stills_url, params={"api_key": TMDB_API_KEY})

#             if stills.status_code == 200:
#                 stills_data = stills.json()
#                 movie_info["stills"] = [
#                     f"https://image.tmdb.org/t/p/original{img['file_path']}"
#                     for img in stills_data.get("backdrops", [])[:5]  # 최대 5개
#                 ]

#             # 출연진 정보 가져오기
#             credits_url = f"{TMDB_BASE_URL}/movie/{movie_id}/credits"
#             credits = requests.get(credits_url, params={"api_key": TMDB_API_KEY})

#             if credits.status_code == 200:
#                 credits_data = credits.json()
#                 movie_info["cast"] = [
#                     {
#                         "name": cast["name"],
#                         "character": cast["character"],
#                         "profile_path": f"https://image.tmdb.org/t/p/w185{cast['profile_path']}" if cast.get('profile_path') else None
#                     }
#                     for cast in credits_data.get("cast", [])[:5]  # 주요 출연진 5명
#                 ]
#             found = True

#     # TMDB에서 검색 결과가 없는 경우
#     if not found:
#         movie_info.update({
#             "poster": None,
#             "overview": "정보를 찾을 수 없습니다.",
#             "vote_average": 0,
#             "genres": [],
#             "runtime": None,
#             "original_title": None,
#             "release_date": None,
#             "stills": [],
#             "cast": [],
#         })

#     return Response(movie_info)

