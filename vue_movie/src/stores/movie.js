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

  // Map 객체를 일반 객체로 변환하는 함수
  const mapToObject = (map) => {
    const obj = {}
    for (const [key, value] of map.entries()) {
      obj[key] = value
    }
    return obj
  }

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
  const likedMovies = ref([])
  // 인증된 요청을 위한 headers 생성 함수
  const getAuthHeaders = () => {
    return {
      headers: {
        Authorization: `Token ${accountStore.token}`
      }
    }
  }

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
    API_URL }
  }, {
    persist: {
      key: 'movie-store',
      storage: localStorage,
      paths: ['playlistLikes']
    }
  })