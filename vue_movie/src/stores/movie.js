import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import axios from 'axios'
import router from '@/router'

export const useMovieStore = defineStore('movie', () => {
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
  const boxOfficeMovies = ref([])
  const isLoading = ref(false)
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
  // 영화 상세 정보를 위한 새로운 상태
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
  // 영화 상세 정보를 가져오는 새로운 액션
  const fetchMovieDetail = async (movieId) => {
    isLoading.value = true
    error.value = null
    
    try {
      const response = await axios.get(`${API_URL}/api/v1/movies/${movieId}/`)
      movieDetail.value = response.data
    } catch (err) {
      error.value = '영화 상세 정보를 불러오는데 실패했습니다.'
      console.error('Movie Detail Error:', err)
    } finally {
      isLoading.value = false
    }
  }

  // 영화 상세 정보 초기화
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

  return { boxOfficeMovies, 
    isLoading, 
    error, 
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
    API_URL }
  }, {persist: true})
