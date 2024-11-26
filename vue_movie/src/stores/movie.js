import { ref, computed,watch } from 'vue'
import { defineStore } from 'pinia'
import axios from 'axios'
import router from '@/router'
import { useAccountStore } from './account'

export const useMovieStore = defineStore('movie', () => {
  const accountStore = useAccountStore()
  const boxOfficeMovies = ref([])
  const isLoading = ref(false)
  const API_URL = 'http://127.0.0.1:8000'
  const DEFAULT_POSTER_URL = '/api/placeholder/500/750'

  // Computed
  const isAuthenticated = computed(() => {
    return !!localStorage.getItem('token')
  })

  // 첫 번째 영화 포스터를 위한 computed
  const firstMoviePoster = computed(() => {
    const movies = randomPlaylistData.value?.movies || []
    return movies[0]?.poster || DEFAULT_POSTER_URL
  })

  const safeMoviesList = computed(() => {
    return Array.isArray(randomPlaylistData.value?.movies) 
      ? randomPlaylistData.value.movies 
      : []
  })

  // axios 인스턴스 생성
  const api = axios.create({
    baseURL: API_URL,
    headers: {
      'Content-Type': 'application/json',
    }
  })

  // Helper Functions
  // 인증된 요청을 위한 headers 생성 함수
  const getAuthHeaders = () => {
    const token = localStorage.getItem('token')
    return token ? {
      headers: {
        // dj-rest-auth는 Token 인증 방식 사용
        'Authorization': `Token ${token}`
      }
    } : {}
  }

  // 요청 인터셉터
  api.interceptors.request.use(
    (config) => {
      const token = localStorage.getItem('token')
      if (token) {
        config.headers.Authorization = `Token ${token}`
      }
      return config
    },
    (error) => {
      return Promise.reject(error)
    }
  )

  // 랜덤 영화 추천
  // 상태 정의 부분에 추가
  const randomPlaylistData = ref({
    playlist_title: '',
    playlist_creator: '',
    count: 0,
    movies: []
  })

  // computed 속성
  const formattedRecommendedMovies = computed(() => {
    return randomPlaylistData.value.movies.map(movie => ({
      ...movie,
      // 줄거리 요약 (100자 제한)
      shortOverview: movie.overview
        ? movie.overview.length > 100 
          ? `${movie.overview.slice(0, 100)}...` 
          : movie.overview
        : '줄거리 없음',
    }))
  })

  // 평점별 영화 그룹화
  const moviesByRating = computed(() => {
    const groups = {
      outstanding: [], // 8.5 이상
      good: [],       // 7.0-8.4
      average: [],    // 7.0 미만
    }
    
    formattedRecommendedMovies.value.forEach(movie => {
      if (movie.vote_average >= 8.5) {
        groups.outstanding.push(movie)
      } else if (movie.vote_average >= 7) {
        groups.good.push(movie)
      } else {
        groups.average.push(movie)
      }
    })
    
    return groups
  })

  // 플레이리스트 정보 포맷팅
  const playlistInfo = computed(() => {
    const { playlist_title, playlist_creator, count } = randomPlaylistData.value
    return {
      title: playlist_title,
      creator: playlist_creator,
      totalMovies: count,
      hasMovies: count > 0,
      ratingDistribution: {
        outstanding: moviesByRating.value.outstanding.length,
        good: moviesByRating.value.good.length,
        average: moviesByRating.value.average.length
      }
    }
  })

  // 랜덤 추천 플레이리스트 가져오기
  const fetchRandomRecommendations = async () => {
    if (!isAuthenticated.value) {
      resetRandomRecommendations()
      return
    }

    isLoading.value = true
    error.value = null

    try {
      const response = await axios.get(
        `${API_URL}/api/v1/recommend/`,
        getAuthHeaders()
      )
      
      // 응답 데이터 검증 및 변환
      const responseData = response.data
      
      // movies가 배열인지 확인하고 처리
      const movies = Array.isArray(responseData.movies) ? responseData.movies : []

      randomPlaylistData.value = {
        playlist_title: responseData.playlist_title || '추천 플레이리스트',
        playlist_creator: responseData.playlist_creator || '시스템',
        count: movies.length,
        movies: movies.map(movie => ({
          ...movie,
          poster_url: movie.poster || DEFAULT_POSTER_URL
        }))
      }

    } catch (err) {
      console.error('Random Recommendations Error:', err)
      resetRandomRecommendations()
      if (err.response?.status === 401) {
        handleUnauthorized()
      }
    } finally {
      isLoading.value = false
    }
  }

    // 인증 에러 처리 함수
  const handleUnauthorized = () => {
    localStorage.removeItem('token')
    accountStore.setUser(null)
    router.push({
      name: 'login',
      query: { redirect: router.currentRoute.value.fullPath }
    })
    error.value = '로그인이 필요한 서비스입니다.'
  }
  // 기본값 초기화 함수
  const resetRandomRecommendations = () => {
    randomPlaylistData.value = {
      playlist_title: isAuthenticated.value ? '추천 준비 중' : '로그인 필요',
      playlist_creator: '시스템',
      count: 0,
      movies: []
    }
  }

  // 랜덤 장르 영화 추천
  // 상태 정의 부분에 추가
  const randomGenreData = ref({
    genre: {
      id: null,
      name: ''
    },
    total_movies: 0,
    movies: []
  })

  // 장르 영화 computed 속성
  const formattedGenreMovies = computed(() => {
    if (!randomGenreData.value.movies) return []
    
    return randomGenreData.value.movies.map(movie => ({
      ...movie,
      formattedDate: movie.release_date ? new Date(movie.release_date).toLocaleDateString('ko-KR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      }) : '개봉일 미정',
      // 줄거리 길이 제한
      shortOverview: movie.overview
        ? movie.overview.length > 100 
          ? `${movie.overview.slice(0, 100)}...` 
          : movie.overview
        : '줄거리 없음'
    }))
  })

  // 연도별 그룹화
  const moviesByYear = computed(() => {
    const grouped = {}
    formattedGenreMovies.value.forEach(movie => {
      if (movie.release_date) {
        const year = new Date(movie.release_date).getFullYear()
        if (!grouped[year]) {
          grouped[year] = []
        }
        grouped[year].push(movie)
      }
    })
    return grouped
  })

  // 평점순 정렬
  const sortedByRating = computed(() => {
    return [...formattedGenreMovies.value]
      .sort((a, b) => b.vote_average - a.vote_average)
  })

  // 랜덤 장르 영화 가져오기
  const fetchRandomGenreMovies = async () => {
    isLoading.value = true
    error.value = null

    try {
      const response = await axios.get(`${API_URL}/api/v1/random_genre_movies/`)
      randomGenreData.value = response.data
      
    } catch (err) {
      console.error('Random Genre Movies Error:', err)
      error.value = '장르 영화 목록을 불러오는데 실패했습니다.'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  // 현재 장르 데이터 초기화
  const resetRandomGenre = () => {
    randomGenreData.value = {
      genre: {
        id: null,
        name: ''
      },
      total_movies: 0,
      movies: []
    }
  }


  // 오늘의 날씨 영화
  // State
  const weatherData = ref({
    condition: '',
    temperature: '',
    message: '',
    movies: []
  })
    // 날씨 아이콘 매핑
  const weatherIcons = {
    clear: '☀️',
    clouds: '☁️',
    rain: '🌧️',
    snow: '❄️',
    thunderstorm: '⛈️',
    drizzle: '🌦️',
    mist: '🌫️',
    dust: '💨'
  }

  // 날씨별 메시지 포맷팅
  const weatherMessage = computed(() => {
    if (!weatherMovies.value || Object.keys(weatherMovies.value).length === 0) {
      return '날씨 정보를 불러오는 중...'
    }
    const messages = {
      clear: '맑은 날엔 코미디와 모험 영화!',
      clouds: '흐린 날엔 미스터리와 범죄 영화!',
      rain: '비 오는 날엔 로맨스와 드라마!',
      snow: '눈 오는 날엔 판타지와 SF 영화!',
      thunderstorm: '천둥번개 치는 날엔 스릴러와 액션 영화!',
      drizzle: '이슬비 내리는 날엔 잔잔한 드라마!',
      mist: '안개 낀 날엔 미스터리와 스릴러 영화!',
      dust: '먼지 많은 날엔 실내에서 영화 정주행!'
    }

    const currentWeather = Object.keys(weatherMovies.value)[0]
    const icon = weatherIcons[currentWeather] || '🎬'
    return `${icon} ${messages[currentWeather] || '오늘은 이런 영화 어때요?'}`
  })

  const formattedWeatherMessage = computed(() => {
    const { condition, temperature } = weatherData.value
    const icon = weatherIcons[condition] || '🎬'
    return `${icon} ${temperature} - ${weatherMessage.value}`
  })

  // 현재 날씨의 영화 목록
  const currentWeatherMovies = computed(() => {
    return Array.isArray(weatherData.value.movies) ? weatherData.value.movies : []
  })

  // 장르별로 그룹화된 영화 목록
  const groupedWeatherMovies = computed(() => {
    const movies = currentWeatherMovies.value
    
    if (movies.length === 0) {
      return {
        firstGenre: [],
        secondGenre: []
      }
    }

    const midPoint = Math.ceil(movies.length / 2)
    
    return {
      firstGenre: movies.slice(0, midPoint),
      secondGenre: movies.slice(midPoint)
    }
  })

// API 함수
const fetchTodayWeatherMovies = async () => {
  isLoading.value = true
  error.value = null

  try {
    const response = await axios.get(`${API_URL}/api/v1/daily_weather_movies/`)
    
    weatherData.value = {
      condition: response.data.weather.condition,
      temperature: response.data.weather.temperature,
      message: response.data.message,
      movies: response.data.movies.map(movie => ({
        ...movie,
        poster_url: movie.poster || DEFAULT_POSTER_URL
      }))
    }
  } catch (err) {
    console.error('Weather movies fetch error:', err)
    error.value = '날씨별 영화 추천을 불러오는데 실패했습니다.'
    // 에러 시 기본값 설정
    weatherData.value = {
      condition: '',
      temperature: '',
      message: '',
      movies: []
    }
  } finally {
    isLoading.value = false
  }
}

// 날씨 데이터 초기화
const resetWeatherData = () => {
  weatherData.value = {
    condition: '',
    temperature: '',
    message: '',
    movies: []
  }
}

  // 각 날씨별 데이터 가져오기
  // 날씨별 데이터 저장
  const weatherMovies = ref({
    clear: null,
    clouds: null,
    rain: null,
    snow: null,
    drizzle: null,
    thunderstorm: null,
    mist: null,
    dust: null,
  })

  // 날씨별 영화 데이터 가져오기
  const fetchWeatherMovies = async () => {
    try {
      const weatherTypes = ['clear', 'clouds', 'rain', 'snow', 'drizzle', 'thunderstorm', 'mist', 'dust']
      const responses = await Promise.all(
        weatherTypes.map(type => 
          axios.get(`${API_URL}/api/v1/movies/weather/${type}/`)
            .catch(() => ({ data: [] })) // 실패시 빈 배열 반환
        )
      )
  
      weatherMovies.value = Object.fromEntries(
        weatherTypes.map((type, index) => [type, responses[index].data])
      )
    } catch (error) {
      console.error('날씨별 영화 데이터 로딩 실패:', error)
      // 에러 시 기본값 설정
      weatherMovies.value = weatherTypes.reduce((acc, type) => {
        acc[type] = []
        return acc
      }, {})
    }
  }
  // 신작 영화 리스트
  const newMovies = ref([])

  // methods 부분에 추가할 함수들
  const fetchNewMovies = async () => {
    isLoading.value = true
    error.value = null
  
    try {
      const response = await axios.get(`${API_URL}/api/v1/new_movies/`)
      newMovies.value = response.data
    } catch (err) {
      console.error('New Movies Error:', err)
      error.value = '신작 영화 목록을 불러오는데 실패했습니다.'
      throw err
    } finally {
      isLoading.value = false
    }
  }
  
  // 영화 상태별로 필터링하는 computed 속성들
  const nowPlayingMovies = computed(() => {
    return newMovies.value.filter(movie => movie.status === '상영중')
  })
  
  const upcomingMovies = computed(() => {
    return newMovies.value.filter(movie => movie.status === '개봉예정')
  })

  // 랜덤 배우 출연작 추천
  // 상태 정의 부분에 추가
  const randomActorData = ref({
    actor: {
      id: null,
      name: '',
      profile_path: '',
      profile_url: ''
    },
    total_movies: 0,
    movies: []
  })

  // 영화 필터링을 위한 computed 속성
  const sortedActorMovies = computed(() => {
    return randomActorData.value.movies.map(movie => ({
      ...movie,
      formattedDate: new Date(movie.release_date).toLocaleDateString('ko-KR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      }),
      formattedRating: movie.vote_average.toFixed(1)
    }))
  })

  // 최근 5년 이내 출연작
  const recentMovies = computed(() => {
    const fiveYearsAgo = new Date()
    fiveYearsAgo.setFullYear(fiveYearsAgo.getFullYear() - 5)
    
    return sortedActorMovies.value.filter(movie => 
      new Date(movie.release_date) >= fiveYearsAgo
    )
  })

  // 평점 7점 이상 출연작
  const topRatedMovies = computed(() => {
    return sortedActorMovies.value.filter(movie => 
      movie.vote_average >= 7
    )
  })

  // 랜덤 배우의 출연작 가져오기
  const fetchRandomActorMovies = async () => {
    isLoading.value = true
    error.value = null

    try {
      const response = await axios.get(`${API_URL}/api/v1/random_actor_movies/`)
      randomActorData.value = response.data

    } catch (err) {
      console.error('Random Actor Movies Error:', err)
      error.value = '배우 정보를 불러오는데 실패했습니다.'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  // 현재 배우 초기화
  const resetRandomActor = () => {
    randomActorData.value = {
      actor: {
        id: null,
        name: '',
        profile_path: '',
        profile_url: ''
      },
      total_movies: 0,
      movies: []
    }
  }

  // 박스오피스 순위
  // 박스오피스 데이터 가져오기
  const error = ref(null)

  const fetchBoxOffice = async () => {
    isLoading.value = true
    error.value = null
    
    try {
      const response = await axios.get(`${API_URL}/api/v1/boxoffice/`)
      boxOfficeMovies.value = response.data
      
      // 로그인 상태면 좋아요 정보도 가져오기
      if (accountStore.isLogin) {
        await initializeLikedMovies()
      }
    } catch (err) {
      error.value = '박스오피스 데이터를 불러오는데 실패했습니다.'
      console.error('BoxOffice Error:', err)
    } finally {
      isLoading.value = false
    }
  }

  const shortMovies = ref([])

  const fetchShortMovies = async (page = 1) => {
    isLoading.value = true
    try {
      const response = await axios.get(`${API_URL}/api/v1/short/`)
      shortMovies.value = response.data.movies
    } catch (err) {
      error.value = '단편 영화 데이터를 불러오는데 실패했습니다.'
      console.error('Short Movies Error:', err)
    } finally {
      isLoading.value = false
    }
  }

  // 개봉 예정 영화
  // 개봉 예정 영화 장르별로 가져오기
  const genreMovies = ref({
    comedy: [],
    romance: [],
    action: [],
    documentary: [],
    music: [],
    drama: []
  })
  
  const thrillerMovies = ref([])
  const fantasyMovies = ref([])
  const warMovies = ref([])
  const animationMovies = ref([])

  // 장르별 영화 가져오기
  const fetchGenreMovies = (genre) => {
    isLoading.value = true
    return axios.get(`${API_URL}/api/v1/new_movies/${genre}/`)
    .then((response) => {
      if (genreMovies.value && genre in genreMovies.value) {
        genreMovies.value[genre] = response.data
      }
    })
    .catch((err) => {
      console.error(`${genre} Genre Movies Error:`, err)
      error.value = `${genre} 장르 영화를 불러오는데 실패했습니다.`
    })
    .finally(() => {
      isLoading.value = false
    })
}
  // 스릴러 계열 영화 가져오기
  const fetchThrillerMovies = () => {
    return axios.get(`${API_URL}/api/v1/new_thriller_movies/`)
      .then((response) => {
        thrillerMovies.value= response.data
      })
      .catch((err) => {
        console.error('Thriller Movies Error:', err)
        error.value = '스릴러 영화 목록을 불러오는데 실패했습니다.'
      })
  }
  // 판타지/SF 영화 가져오기
  const fetchFantasyMovies = () => {
    return axios.get(`${API_URL}/api/v1/new_fantasy_movies/`)
      .then((response) => {
        fantasyMovies.value = response.data
      })
      .catch((err) => {
        console.error('Fantasy Movies Error:', err)
        error.value = '판타지/SF 영화 목록을 불러오는데 실패했습니다.'
      })
  }
  // 전쟁/역사 영화 가져오기
  const fetchWarMovies = () => {
      return axios.get(`${API_URL}/api/v1/new_war_movies/`)
      .then((response) => {
        warMovies.value = response.data
      })
      .catch((err) => {
        console.error('War Movies Error:', err)
        error.value = '전쟁/역사 영화 목록을 불러오는데 실패했습니다.'
      })
  }
  // 애니메이션/모험 영화 가져오기
  const fetchAnimationMovies = () => {
      return axios.get(`${API_URL}/api/v1/new_animation_movies/`)
      .then((response) => {
        animationMovies.value = response.data
      })
      .catch((err) => {
        console.error('Animation Movies Error:', err)
        error.value = '애니메이션/모험 영화 목록을 불러오는데 실패했습니다.'
      })
  }
  // 모든 카테고리 영화 가져오기
  const fetchAllMovies = () => {
    isLoading.value = true
    error.value = null

    const genres = ['comedy', 'romance', 'action', 'documentary', 'music', 'drama']
    
    const promises = [
      ...genres.map(genre => fetchGenreMovies(genre)),
      fetchThrillerMovies(),
      fetchFantasyMovies(),
      fetchWarMovies(),
      fetchAnimationMovies()
    ]

    return Promise.all(promises)
      .finally(() => {
        isLoading.value = false
      })
  }

  // 영화 상세 정보
  // 상태 정의
  const movieDetail = ref({
    title: '',
    original_title: '',
    overview: '',
    release_date: '',
    runtime: 0,
    vote_average: 0,
    genres: [],
    poster: null,
    stills: [],
    cast: []
  })



  // 요청 인터셉터
  api.interceptors.request.use(
    (config) => {
      const token = localStorage.getItem('token')
      if (token) {
        config.headers.Authorization = `Token ${token}`
      }
      return config
    },
    (error) => {
      return Promise.reject(error)
    }
  )

  // 응답 인터셉터
  api.interceptors.response.use(
    (response) => response,
    (error) => {
      if (error.response?.status === 401) {
        handleUnauthorized()
      }
      return Promise.reject(error)
    }
  )


  // 액션
  const fetchMovieDetail = async (movieId) => {
    // 인증 체크
    if (!isAuthenticated.value) {
      handleUnauthorized()
      return
    }

    isLoading.value = true
    error.value = null

    try {
      const response = await api.get(`/api/v1/movies/${movieId}/`)
      movieDetail.value = response.data
    } catch (err) {
      error.value = '영화 상세 정보를 불러오는데 실패했습니다.'
      console.error('Movie Detail Error:', err)
    } finally {
      isLoading.value = false
    }
  }

  const resetMovieDetail = () => {
    movieDetail.value = {
      title: '',
      original_title: '',
      overview: '',
      release_date: '',
      runtime: 0,
      vote_average: 0,
      genres: [],
      poster: null,
      stills: [],
      cast: []
    }
  }

  // 영화 좋아요
  const likedMovies = ref([])


   // 영화 좋아요 상태 초기화 함수
   const resetLikedMovies = () => {
    likedMovies.value = []
  }

  // 영화 좋아요 토글 함수
  const toggleMovieLike = async (movieId) => {
    try {
      if (!accountStore.isLogin) {
        router.push('/login')
        return false
      }

      const response = await axios.post(
        `${API_URL}/api/v1/movies/${movieId}/like/`,
        {},
        getAuthHeaders()
      )

      const { is_liked } = response.data
      
      // 배열이 아닌 경우를 대비해 초기화
      if (!Array.isArray(likedMovies.value)) {
        likedMovies.value = []
      }
      
      if (is_liked) {
        if (!likedMovies.value.includes(movieId)) {
          likedMovies.value = [...likedMovies.value, movieId]
        }
      } else {
        likedMovies.value = likedMovies.value.filter(id => id !== movieId)
      }
      
      return is_liked
    } catch (err) {
      console.error('Movie like toggle error:', err)
      if (err.response?.status === 401) {
        accountStore.logOut()
      }
      throw err
    }
  }

  // 좋아요 상태 확인 함수
  const isMovieLiked = (movieId) => {
    // 배열이 아닌 경우를 대비한 안전한 체크
    if (!Array.isArray(likedMovies.value)) {
      likedMovies.value = []
      return false
    }
    return likedMovies.value.includes(Number(movieId))
  }


  // 좋아요한 영화 목록 가져오기
  const initializeLikedMovies = async () => {
    if (!accountStore.isLogin) {
      resetLikedMovies()
      return
    }

    try {
      const response = await axios.get(
        `${API_URL}/api/v1/movies/liked/`,
        getAuthHeaders()
      )

      // 명시적으로 새 배열 할당
      likedMovies.value = response.data.movies.map(movie => movie.id)
    } catch (err) {
      console.error('Failed to initialize liked movies:', err)
      if (err.response?.status === 401) {
        accountStore.logOut()
      }
      resetLikedMovies()
    }
  }
  
  // 로그인 상태 변경 감지
  watch(() => accountStore.isLogin, (newIsLogin) => {
    if (newIsLogin) {
      initializeLikedMovies()
    } else {
      resetLikedMovies()
    }
  })

  

  // 플레이리스트 좋아요
  // 플레이리스트 좋아요 상태를 저장할 ref 추가
  const playlistLikes = ref(new Map())

  // 플레이리스트 좋아요 토글 함수
  const togglePlaylistLike = async (playlistId) => {
    try {
      if (!accountStore.isLogin) {
        router.push('/login')
        return false
      }

      const response = await axios.post(
        `${API_URL}/api/v1/playlists/${playlistId}/like/`,
        {},
        getAuthHeaders()
      )
      
      const { is_liked, like_count } = response.data
      
      // 상태 업데이트
      playlistLikes.value = {
        ...playlistLikes.value,
        [playlistId]: {
          isLiked: is_liked,
          count: like_count
        }
      }
      
      // localStorage에도 저장
      localStorage.setItem('playlistLikes', JSON.stringify(playlistLikes.value))
      
      return is_liked
    } catch (err) {
      console.error('Playlist like toggle error:', err)
      if (err.response?.status === 401) {
        accountStore.logOut()
      }
      throw err
    }
  }


  // 플레이리스트 좋아요 상태 초기화
  const resetPlaylistLikes = () => {
    playlistLikes.value = {}
  }

  // 플레이리스트 좋아요 상태 초기화
  const fetchLikedPlaylists = async () => {
    if (!accountStore.isLogin) {
      playlistLikes.value = {}
      localStorage.removeItem('playlistLikes')
      return
    }

    try {
      const response = await axios.get(
        `${API_URL}/api/v1/playlists/liked/`,
        getAuthHeaders()
      )
      
      const newLikes = {}
      response.data.playlists.forEach(playlist => {
        newLikes[playlist.id] = {
          isLiked: true,
          count: playlist.like_count || 0
        }
      })
      
      playlistLikes.value = newLikes
      localStorage.setItem('playlistLikes', JSON.stringify(newLikes))
    } catch (err) {
      console.error('Failed to fetch liked playlists:', err)
      if (err.response?.status === 401) {
        accountStore.logOut()
      }
    }
  }

  // localStorage에서 좋아요 상태 불러오기
  const loadLikedPlaylistsFromStorage = () => {
    const stored = localStorage.getItem('playlistLikes')
    if (stored) {
      try {
        playlistLikes.value = JSON.parse(stored)
      } catch (e) {
        console.error('Failed to parse stored likes:', e)
        playlistLikes.value = {}
      }
    }
  }

  // 플레이리스트 좋아요 상태 확인
  const isPlaylistLiked = (playlistId) => {
    return !!playlistLikes.value[playlistId]?.isLiked
  }

  // 플레이리스트 좋아요 수 가져오기
  const getPlaylistLikeCount = (playlistId) => {
    return playlistLikes.value[playlistId]?.count || 0
  }

  // 로그인 상태 변경 감지
  watch(() => accountStore.isLogin, (newIsLogin) => {
    if (newIsLogin) {
      fetchLikedPlaylists()
    } else {
      playlistLikes.value = {}
      localStorage.removeItem('playlistLikes')
    }
  })


  // 초기화 함수
  const initializeStore = async () => {
    // localStorage에서 먼저 불러오기
    loadLikedPlaylistsFromStorage()
    
    // 로그인 상태면 서버에서도 가져오기
    if (accountStore.isLogin) {
      await fetchLikedPlaylists()
    }
  }

  return { 
    isLoading, 
    error, 
    isAuthenticated,
    firstMoviePoster,
    safeMoviesList,
    // 랜덤 영화 추천
    randomPlaylistData,
    formattedRecommendedMovies,
    moviesByRating,
    playlistInfo,
    fetchRandomRecommendations,
    resetRandomRecommendations,
    // 랜덤 장르 영화 추천
    randomGenreData,
    formattedGenreMovies,
    moviesByYear,
    sortedByRating,
    fetchRandomGenreMovies,
    resetRandomGenre,
    // 박스오피스 순위
    boxOfficeMovies, 
    fetchBoxOffice,
    // 날씨별 추천 영화화 
    weatherMovies, 
    fetchWeatherMovies, 
    // 단편영화
    shortMovies,
    fetchShortMovies,
    // 개봉 예정 영화 장르별
    genreMovies,
    thrillerMovies,
    fantasyMovies,
    warMovies,
    animationMovies,
    fetchGenreMovies,
    fetchThrillerMovies,
    fetchFantasyMovies,
    fetchWarMovies,
    fetchAnimationMovies,
    fetchAllMovies,
    // 영화 상세
    movieDetail,
    fetchMovieDetail,
    resetMovieDetail,
    // 신작 영화 리스트
    newMovies,
    nowPlayingMovies,
    upcomingMovies,
    fetchNewMovies,
    // 오늘의 날씨 추천 영화
    weatherData,
    resetWeatherData,
    fetchTodayWeatherMovies,
    formattedWeatherMessage,
    weatherMessage,
    currentWeatherMovies,
    groupedWeatherMovies,
    // 랜덤 배우 출연작 추천
    randomActorData,
    sortedActorMovies,
    recentMovies,
    topRatedMovies,
    fetchRandomActorMovies,
    resetRandomActor,

    //좋아요 기능
    resetLikedMovies,
    toggleMovieLike,
    isMovieLiked,
    initializeLikedMovies,
    likedMovies,
    // 플리 좋아요 기능
    playlistLikes,
    togglePlaylistLike,
    isPlaylistLiked,
    getPlaylistLikeCount,
    fetchLikedPlaylists,
    initializeStore,
    resetPlaylistLikes,
    DEFAULT_POSTER_URL,
    API_URL }
  }, {
    persist: {
      key: 'movie-store',
      storage: localStorage,
      paths: ['playlistLikes']
    }
  })