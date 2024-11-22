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

    <!-- 모달 컴포넌트 -->
    <Transition name="fade">
      <MovieViewListWeatherModal
        v-if="isModalOpen"
        :movies="currentMovies"
        :initial="selectedIndex"
        @close="closeModal"
      />
    </Transition>
  </div>
</template>

<script setup>
import { onMounted, ref, computed, onUnmounted } from 'vue'
import { useMovieStore } from '@/stores/movie'
import MovieViewListWeatherModal from './MovieViewListWeatherModal.vue';
import { useRouter } from 'vue-router';

const router = useRouter()
const movieStore = useMovieStore()
const sliderWrapper = ref(null)
const selectedWeather = ref(null)
const selectedIndex = ref(0)
const selectedCard = ref(null)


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

const slideLeft = () => {
  if (sliderWrapper.value) {
    sliderWrapper.value.scrollBy({
      left: -320,
      behavior: 'smooth'
    })
  }
}

const slideRight = () => {
  if (sliderWrapper.value) {
    sliderWrapper.value.scrollBy({
      left: 320,
      behavior: 'smooth'
    })
  }
}

const currentMovies = computed(() => {
  if (!selectedWeather.value || !movieStore.weatherMovies[selectedWeather.value.key]) return []
  return movieStore.weatherMovies[selectedWeather.value.key].movies || []
})
const isModalOpen = ref(false)

const openModal = (weatherType) => {
  selectedWeather.value = weatherType
  selectedIndex.value = weatherTypes.findIndex(w => w.key === weatherType.key)
  isModalOpen.value = true
  document.body.style.overflow = 'hidden'
}

const closeModal = () => {
  isModalOpen.value = false
  document.body.style.overflow = 'auto'
}

// 컴포넌트가 언마운트될 때도 처리
onUnmounted(() => {
  document.body.style.overflow = 'auto'
})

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