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
    thunderstorm: null
  })

  // 날씨별 영화 데이터 가져오기
  const fetchWeatherMovies = async () => {
    try {
      const [clear, clouds, rain, snow, drizzle, thunderstorm] = await Promise.all([
        axios.get(`${API_URL}/api/v1/clear_weather_movies/`),
        axios.get(`${API_URL}/api/v1/clouds_weather_movies/`),
        axios.get(`${API_URL}/api/v1/rain_weather_movies/`),
        axios.get(`${API_URL}/api/v1/snow_weather_movies/`),
        axios.get(`${API_URL}/api/v1/drizzle_weather_movies/`),
        axios.get(`${API_URL}/api/v1/thunderstorm_weather_movies/`)
      ])

      weatherMovies.value = {
        clear: clear.data,
        clouds: clouds.data,
        rain: rain.data,
        snow: snow.data,
        drizzle: drizzle.data,
        thunderstorm: thunderstorm.data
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

  return { boxOfficeMovies, 
    isLoading, 
    error, 
    fetchBoxOffice, 
    weatherMovies, 
    fetchWeatherMovies, 
    shortMovies,
    fetchShortMovies,
    API_URL }
  }, {persist: true})
