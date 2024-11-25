<template>
  <div class="container">
    <!-- 로딩 상태 표시 -->
    <div v-if="movieStore.isLoading" class="loading-state">
      로딩 중...
    </div>

    <!-- 날씨별 영화 플레이리스트 -->
    <div v-else-if="isDataReady" class="slider-container">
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
            <!-- 안전한 데이터 접근을 위한 조건부 렌더링 -->
            <template v-if="isWeatherDataAvailable(weatherType.key)">
              <img 
                :src="getMoviePoster(weatherType.key)"
                :alt="weatherType.name"
                class="card-image"
                @error="handleImageError"
              >
              <div class="card-info">
                <h2>{{ weatherType.name }}</h2>
                <p>{{ getWeatherMessage(weatherType.key) }}</p>
              </div>
            </template>
            <div v-else class="placeholder-content">
              <div class="placeholder-image"></div>
              <div class="card-info">
                <h2>{{ weatherType.name }}</h2>
                <p>영화 정보 준비 중...</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <button class="slide-button next" @click="slideRight">
        <span class="arrow">❯</span>
      </button>
    </div>

    <!-- 에러 상태 표시 -->
    <div v-else-if="movieStore.error" class="error-state">
      {{ movieStore.error }}
      <button @click="retryLoading" class="retry-button">다시 시도</button>
    </div>

    <!-- 모달 컴포넌트 -->
    <Transition name="fade">
      <MovieViewListWeatherModal
        v-if="isModalOpen && isDataReady"
        :movies="currentMovies"
        :initial="selectedIndex"
        @close="closeModal"
      />
    </Transition>
  </div>
</template>

<script setup>
import { onMounted, ref, computed } from 'vue'
import { useMovieStore } from '@/stores/movie'
import MovieViewListWeatherModal from './MovieViewListWeatherModal.vue'

const movieStore = useMovieStore()
const sliderWrapper = ref(null)
const selectedWeather = ref(null)
const selectedIndex = ref(0)
const isModalOpen = ref(false)

const weatherTypes = [
  { key: 'clear', name: '맑음' },
  { key: 'clouds', name: '흐림' },
  { key: 'rain', name: '비' },
  { key: 'snow', name: '눈' },
  { key: 'drizzle', name: '이슬비' },
  { key: 'thunderstorm', name: '천둥번개' },
  { key: 'mist', name: '안개' },
  { key: 'dust', name: '미세먼지' }
]

// 데이터 준비 상태 확인
const isDataReady = computed(() => {
  return Object.values(movieStore.weatherMovies).some(weather => weather !== null)
})

// 특정 날씨의 데이터 사용 가능 여부 확인
const isWeatherDataAvailable = (weatherKey) => {
  return (
    movieStore.weatherMovies[weatherKey] &&
    movieStore.weatherMovies[weatherKey].movies &&
    movieStore.weatherMovies[weatherKey].movies.length > 0
  )
}

// 안전하게 포스터 URL 가져오기
const getMoviePoster = (weatherKey) => {
  if (isWeatherDataAvailable(weatherKey)) {
    return movieStore.weatherMovies[weatherKey].movies[0].poster
  }
  return '/placeholder-image.jpg' // 기본 이미지 경로
}

// 안전하게 날씨 메시지 가져오기
const getWeatherMessage = (weatherKey) => {
  return movieStore.weatherMovies[weatherKey]?.message || '추천 영화를 준비 중입니다'
}

// 현재 선택된 영화 목록 가져오기
const currentMovies = computed(() => {
  if (!selectedWeather.value || !isWeatherDataAvailable(selectedWeather.value.key)) {
    return []
  }
  return movieStore.weatherMovies[selectedWeather.value.key].movies
})

// 슬라이더 제어
const slideLeft = () => {
  if (sliderWrapper.value) {
    sliderWrapper.value.scrollBy({ left: -320, behavior: 'smooth' })
  }
}

const slideRight = () => {
  if (sliderWrapper.value) {
    sliderWrapper.value.scrollBy({ left: 320, behavior: 'smooth' })
  }
}

// 모달 제어
const openModal = (weatherType) => {
  if (isWeatherDataAvailable(weatherType.key)) {
    selectedWeather.value = weatherType
    selectedIndex.value = weatherTypes.findIndex(w => w.key === weatherType.key)
    isModalOpen.value = true
    document.body.style.overflow = 'hidden'
  }
}

const closeModal = () => {
  isModalOpen.value = false
  document.body.style.overflow = 'auto'
}

// 이미지 로드 실패 처리
const handleImageError = (event) => {
  event.target.src = '/placeholder-image.jpg'
}

// 데이터 다시 로드
const retryLoading = async () => {
  await movieStore.fetchWeatherMovies()
}

// 컴포넌트 마운트 시 데이터 로드
onMounted(async () => {
  try {
    await movieStore.fetchWeatherMovies()
  } catch (err) {
    console.error('Failed to load weather movies:', err)
  }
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

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

/* 부채 모달 */
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>