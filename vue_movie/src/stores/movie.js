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
      const [clear, clouds, rain, snow, drizzle, thunderstorm, mist, dust] = await Promise.all([
        axios.get(`${API_URL}/api/v1/movies/weather/clear/`),
        axios.get(`${API_URL}/api/v1/movies/weather/clouds/`),
        axios.get(`${API_URL}/api/v1/movies/weather/rain/`),
        axios.get(`${API_URL}/api/v1/movies/weather/snow/`),
        axios.get(`${API_URL}/api/v1/movies/weather/drizzle/`),
        axios.get(`${API_URL}/api/v1/movies/weather/thunderstorm/`),
        axios.get(`${API_URL}/api/v1/movies/weather/mist/`),
        axios.get(`${API_URL}/api/v1/movies/weather/dust/`),
      ])

      weatherMovies.value = {
        clear: clear.data,
        clouds: clouds.data,
        rain: rain.data,
        snow: snow.data,
        drizzle: drizzle.data,
        thunderstorm: thunderstorm.data,
        mist: mist.data,
        dust: dust.data
      }
    } catch (error) {
      console.error('영화 데이터 로딩 실패:', error)
    }
  }

  // 박스오피스 데이터 가져오기
  const error = ref(null)

  const fetchBoxOffice = async () => {
    isLoading.value = true
    error.value = null
    
    try {
      const response = await axios.get(`${API_URL}/api/v1/boxoffice/`)
      boxOfficeMovies.value = response.data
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

  // axios 인스턴스 생성
  const api = axios.create({
    baseURL: API_URL,
    headers: {
      'Content-Type': 'application/json',
    }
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

  // 게터
  const isAuthenticated = computed(() => {
    return localStorage.getItem('token') !== null
  })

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

  // 인증 실패 처리
  const handleUnauthorized = () => {
    localStorage.removeItem('token')
    router.push({
      path: '/signup',
      query: { redirect: router.currentRoute.value.fullPath }
    })
  }

  // 영화 좋아요
  const likedMovies = ref(new Set())
  // 인증된 요청을 위한 headers 생성 함수
  const getAuthHeaders = () => {
    return {
      headers: {
        Authorization: `Token ${accountStore.token}`
      }
    }
  }

  // 영화 좋아요 토글 함수
  const toggleMovieLike = async (movieId) => {
    try {
      if (!accountStore.isLogin) {  // 로그인 상태 확인
        router.push('/login')
        return false
      }

      const response = await axios.post(
        `${API_URL}/api/v1/movies/${movieId}/like/`,
        {},  // empty body
        getAuthHeaders()
      )
      
      if (response.data.is_liked) {
        likedMovies.value.add(movieId)
      } else {
        likedMovies.value.delete(movieId)
      }
      
      return response.data.is_liked
    } catch (err) {
      console.error('Like toggle error:', err)
      error.value = '좋아요 처리 중 오류가 발생했습니다.'
      if (err.response?.status === 401) {
        accountStore.logOut()  // 토큰이 유효하지 않은 경우 로그아웃
      }
      throw err
    }
  }

  // 좋아요 상태 확인 함수
  const isMovieLiked = (movieId) => {
    return likedMovies.value.has(movieId)
  }


  const initializeLikedMovies = async () => {
    if (!accountStore.isLogin) return  // 로그인 상태가 아니면 초기화하지 않음
  
    try {
      const response = await axios.get(
        `${API_URL}/api/v1/movies/liked/`,
        getAuthHeaders()
      )
      
      // response.data가 { count: number, movies: Array } 구조임
      const { movies } = response.data
      
      // movies 배열에서 영화 ID만 추출하여 Set으로 저장
      likedMovies.value = new Set(movies.map(movie => movie.id))
  
    } catch (err) {
      console.error('Failed to initialize liked movies:', err)
      error.value = '좋아요 목록을 불러오는데 실패했습니다.'
      if (err.response?.status === 401) {
        accountStore.logOut()
      }
    }
  }

  // 사용자 로그인 상태 감시
  watch(() => accountStore.isLogin, (newIsLogin) => {
    if (newIsLogin) {
      // 로그인 시 좋아요 목록 초기화
      initializeLikedMovies()
    } else {
      // 로그아웃 시 좋아요 목록 클리어
      likedMovies.value.clear()
    }
  })
  
  return { 
    isLoading, 
    error, 
    isAuthenticated,
    boxOfficeMovies, 
    fetchBoxOffice, 
    weatherMovies, 
    fetchWeatherMovies, 
    shortMovies,
    fetchShortMovies,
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
    movieDetail,
    fetchMovieDetail,
    resetMovieDetail,
    //좋아요 기능
    toggleMovieLike,
    isMovieLiked,
    initializeLikedMovies,
    API_URL }
  }, {persist: true})
