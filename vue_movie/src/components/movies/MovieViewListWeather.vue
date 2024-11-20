<template>
  <div class="container">
    <!-- 메인화면 날씨 플레이리스트 -->
    
    <div class="slider-container">
      <h2>날씨별 영화 플레이리스트</h2>
      <button class="slide-button prev" @click="slideLeft">
        <span class="arrow">❮</span>
      </button>

      <div class="slider-wrapper" ref="sliderWrapper">
        <div class="playlist-slider">
          <div 
            v-for="(weatherType, index) in weatherTypes" 
            :key="index"
            class="weather-card"
            @click="openModal(weatherType)"
          >
            <img 
              v-if="movieStore.weatherMovies[weatherType.key]?.movies[0]"
              :src="movieStore.weatherMovies[weatherType.key].movies[0].poster"
              :alt="weatherType.name"
              class="card-image"
            >
            <div class="card-info">
              <h2>{{ weatherType.name }}</h2>
              <p>{{ movieStore.weatherMovies[weatherType.key]?.message }}</p>
            </div>
          </div>
        </div>
      </div>

      <button class="slide-button next" @click="slideRight">
        <span class="arrow">❯</span>
      </button>
    </div>

    <!-- 원형 슬라이드 모달 -->
    <div v-if="selectedWeather" class="modal" @click.self="closeModal">
      <div class="modal-content">
        <button class="modal-close" @click="closeModal">×</button>
        
        <div class="slider-container">
          <TransitionGroup name="carousel">
            <div
              v-for="(movie, index) in movieStore.weatherMovies[selectedWeather.key]?.movies"
              :key="movie.id"
              :class="['slide', `slide-${index + 1}`]"
            >
              <div class="circular-slide">
                <img :src="movie.poster" :alt="movie.title">
                <div class="wave-overlay"></div>
                <div class="content">
                  <h2 class="title">{{ movie.title }}</h2>
                  <div class="rating">★ {{ movie.rating }}</div>
                  <p class="overview">{{ movie.overview }}</p>
                </div>
              </div>
            </div>
          </TransitionGroup>
        </div>

        <div class="controls">
          <p @click="prevMovieSlide" class="control-btn">⟵</p>
          <button @click="prevMovieSlide" class="control-btn">PREV</button>
          <p class="control-text">Scroll to see more</p>
          <button @click="nextMovieSlide" class="control-btn">NEXT</button>
          <p @click="nextMovieSlide" class="control-btn">⟶</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useMovieStore } from '@/stores/movie'

const router = useRouter()
const movieStore = useMovieStore()
const sliderWrapper = ref(null)
const movieSliderRef = ref(null)
const selectedWeather = ref(null)


const weatherTypes = [
  { key: 'clear', name: '맑음' },
  { key: 'clouds', name: '흐림' },
  { key: 'rain', name: '비' },
  { key: 'snow', name: '눈' },
  { key: 'drizzle', name: '이슬비' },
  { key: 'thunderstorm', name: '천둥번개' }
]

const slideLeft = () => {
  if (sliderWrapper.value) {
    sliderWrapper.value.scrollBy({
      left: -320, // 카드 width + gap
      behavior: 'smooth'
    })
  }
}

const slideRight = () => {
  if (sliderWrapper.value) {
    sliderWrapper.value.scrollBy({
      left: 320, // 카드 width + gap
      behavior: 'smooth'
    })
  }
}

// 현재 선택된 날씨의 영화 목록을 computed로 관리
const currentMovies = computed(() => {
  if (!selectedWeather.value) return []
  return movieStore.weatherMovies[selectedWeather.value.key]?.movies || []
})

// 모달 내 영화 슬라이더 컨트롤
const nextMovieSlide = () => {
  if (selectedWeather.value && currentMovies.value.length > 0) {
    const movies = currentMovies.value
    const first = movies[0]
    currentMovies.value = [...movies.slice(1), first]
  }
}

const prevMovieSlide = () => {
  if (selectedWeather.value && currentMovies.value.length > 0) {
    const movies = currentMovies.value
    const last = movies[movies.length - 1]
    currentMovies.value = [last, ...movies.slice(0, -1)]
  }
}

const openModal = (weather) => {
  selectedWeather.value = weather
  document.body.style.overflow = 'hidden'
}

const closeModal = () => {
  selectedWeather.value = null
  document.body.style.overflow = 'auto'
}

onMounted(async () => {
  await movieStore.fetchWeatherMovies()
})
</script>

<style scoped>
.container {
  padding: 20px;
  max-width: 100%;
  margin: 0 auto;
}

.slider-container {
  position: relative;
  padding: 0 40px; /* 버튼 공간 확보 */
}

.slider-wrapper {
  width: 100%;
  overflow-x: hidden;
  padding: 20px 0;
  scroll-behavior: smooth;
}

.playlist-slider {
  display: flex;
  gap: 20px;
  width: fit-content;
}

.weather-card {
  flex: 0 0 300px;
  position: relative;
  border-radius: 10px;
  overflow: hidden;
  cursor: pointer;
  height: 400px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
}

.weather-card:hover {
  transform: translateY(-5px);
}

.card-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.card-info {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 20px;
  background: linear-gradient(transparent, rgba(0,0,0,0.8));
  color: white;
}

.card-info h2 {
  margin: 0 0 10px 0;
  font-size: 1.5rem;
}

.card-info p {
  margin: 0;
  font-size: 1rem;
  opacity: 0.9;
}

/* 슬라이드 버튼 스타일 */
.slide-button {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  width: 40px;
  height: 40px;
  border-radius: 50%;
  border: none;
  background: rgba(255, 255, 255, 0.8);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10;
  transition: all 0.3s ease;
}

.slide-button:hover {
  background: rgba(255, 255, 255, 0.9);
}

.prev {
  left: 0;
}

.next {
  right: 0;
}

.arrow {
  font-size: 20px;
  color: #333;
}

/* 스크롤바 숨기기 */
.slider-wrapper::-webkit-scrollbar {
  display: none;
}

.slider-wrapper {
  -ms-overflow-style: none;  /* IE and Edge */
  scrollbar-width: none;  /* Firefox */
}

/* 모달 관련 스타일 추가 */
.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.9);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  position: relative;
}

.modal-close {
  position: absolute;
  top: 20px;
  right: 20px;
  background: none;
  border: none;
  color: white;
  font-size: 30px;
  cursor: pointer;
  z-index: 1001;
}

/* 원형 슬라이드 스타일 (이전 코드에서 가져온 스타일) */
.movie-slider-container {
  position: relative;
  width: 100%;
  height: 80vh;
  display: flex;
  justify-content: center;
  align-items: center;
}

.movie-slider {
  position: absolute;
  width: min(80vh, 50vw);
  height: min(80vh, 50vw);
  transition: all 1.2s cubic-bezier(0.4, 0, 0.2, 1);
}

.movie-slider::-webkit-scrollbar {
  display: none;
}

.movie-slide {
  flex: 0 0 350px;
  scroll-snap-align: start;
  background: #f5f5f5;
  border-radius: 10px;
  overflow: hidden;
  transition: transform 0.3s ease;
}

.movie-slide:hover {
  transform: scale(1.02);
}

.movie-slide img {
  width: 100%;
  height: 400px;
  object-fit: cover;
}

.movie-info {
  padding: 15px;
}

.movie-info h3 {
  margin: 0 0 10px 0;
  font-size: 18px;
}

.rating {
  color: gold;
  margin-bottom: 5px;
}

.release-date {
  color: #666;
  font-size: 14px;
  margin-bottom: 10px;
}

.overview {
  font-size: 14px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.movie-slide-button {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  background: rgba(0, 0, 0, 0.5);
  color: white;
  border: none;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  z-index: 2;
}

.movie-slide-button.prev {
  left: 0;
}

.movie-slide-button.next {
  right: 0;
}

.weather-message {
  text-align: center;
  color: #666;
  margin: 10px 0 20px;
}
</style>