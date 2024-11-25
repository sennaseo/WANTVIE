<template>
  <div class="container">
    <!-- 기존 로딩 상태 표시 -->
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
          >
            <!-- 좋아요 버튼 -->
            <div class="like-button-container">
              <button 
                @click.stop="toggleLike(weatherType.playlistId)"
                class="like-button"
                :class="{
                  'liked': isPlaylistLiked(weatherType.playlistId),
                  'like-effect': hasLikeEffect(weatherType.playlistId)
                }"
                :title="authStore.isAuthenticated ? '' : '로그인이 필요합니다'"
              >
                <span class="like-icon">♥</span>
                <span class="like-count">{{ getLikeCount(weatherType.playlistId) }}</span>
              </button>
            </div>

            <!-- 카드 컨텐츠 -->
            <div 
              class="card-content"
              @click="openModal(weatherType)"
            >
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
      </div>

      <button class="slide-button next" @click="slideRight">
        <span class="arrow">❯</span>
      </button>
    </div>

    <!-- 기존 모달 컴포넌트 -->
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
import { useAuthStore } from '@/stores/auth';
import { useRouter } from 'vue-router';

const router = useRouter()
const authStore = useAuthStore()
const movieStore = useMovieStore()
const sliderWrapper = ref(null)
const selectedWeather = ref(null)
const selectedIndex = ref(0)
const isModalOpen = ref(false)
const likedPlaylists = ref(new Map()) // 플레이리스트 ID별 좋아요 상태 저장
const likeEffects = ref(new Map()) // 좋아요 효과를 위한 ref 추가

// 좋아요 상태와 카운트를 관리하는 Map
const playlistLikes = ref(new Map())
// API 인스턴스 생성
const api = authStore.createAxiosInstance()

const weatherTypes = [
  { key: 'clear', name: '맑음', playlistId: 1 },
  { key: 'clouds', name: '흐림', playlistId: 2 },
  { key: 'rain', name: '비', playlistId: 3 },
  { key: 'snow', name: '눈', playlistId: 4 },
  { key: 'drizzle', name: '이슬비', playlistId: 5 },
  { key: 'thunderstorm', name: '천둥번개', playlistId: 6 },
  { key: 'mist', name: '안개', playlistId: 7 },
  { key: 'dust', name: '미세먼지', playlistId: 8 }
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

// 플레이 리스트 좋아요
// 좋아요 관련 메서드들
// API 인스턴스 생성
// 좋아요 토글 함수
const toggleLike = async (playlistId) => {
  if (!authStore.isAuthenticated) {
    localStorage.setItem('redirectAfterLogin', router.currentRoute.value.fullPath)
    router.push('/accounts/login')
    return
  }

  try {
    const instance = authStore.createAxiosInstance()
    // 인증 토큰을 헤더에 포함
    const response = await instance.post(`${movieStore.API_URL}/api/v1/playlists/${playlistId}/like/`, {}, {
      headers: {
        'X-CSRFToken': authStore.getCSRFToken(),
        'Authorization': `Token ${authStore.token}`
      }
    })
    
    console.log('Like response:', response.data)
    
    const { is_liked, like_count } = response.data
    
    playlistLikes.value.set(playlistId, {
      isLiked: is_liked,
      count: like_count
    })

    showLikeEffect(playlistId)
  } catch (error) {
    console.error('좋아요 처리 중 오류:', error)
    if (error.response?.status === 401) {
      authStore.clearAuth()
      router.push('/accounts/login')
    }
  }
}

// 좋아요 목록 가져오기
const fetchLikedPlaylists = async () => {
  if (!authStore.isAuthenticated) return
  
  try {
    const instance = authStore.createAxiosInstance()
    // API 엔드포인트 수정
    const response = await instance.get(`${movieStore.API_URL}/api/v1/playlists/liked/`)
    console.log('Liked playlists:', response.data) // 디버깅용
    
    response.data.playlists.forEach(playlist => {
      playlistLikes.value.set(playlist.id, {
        isLiked: true,
        count: playlist.like_count || 0
      })
    })
  } catch (error) {
    console.error('좋아요 목록 로드 오류:', error)
    if (error.response?.status === 401) {
      authStore.clearAuth()
    }
  }
}

// 좋아요 효과 표시 함수
const showLikeEffect = (playlistId) => {
  likeEffects.value.set(playlistId, true)
  setTimeout(() => {
    likeEffects.value.delete(playlistId)
  }, 1000)
}

const isPlaylistLiked = (playlistId) => {
  return playlistLikes.value.get(playlistId)?.isLiked || false
}

const getLikeCount = (playlistId) => {
  return playlistLikes.value.get(playlistId)?.count || 0
}

const hasLikeEffect = (playlistId) => {
  return likeEffects.value.has(playlistId)
}

// 컴포넌트 마운트 시 데이터 로드
onMounted(async () => {
  try {
    // 명시적으로 인증 상태 체크
    const isAuthenticated = await authStore.checkAuth()
    console.log('Authentication status:', isAuthenticated)

    if (isAuthenticated) {
      console.log('User is authenticated:', authStore.user)
    }

    await Promise.all([
      movieStore.fetchWeatherMovies(),
      isAuthenticated ? fetchLikedPlaylists() : Promise.resolve()
    ])
  } catch (err) {
    console.error('Failed to initialize auth:', error)
  }
  authStore.initializeAuth()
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

/* 플레이 리스트 좋아요 관련 */

.like-button-container {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 20;
}

.like-button {
  background: rgba(255, 255, 255, 0.9);
  border: none;
  border-radius: 20px;
  padding: 5px 12px;
  display: flex;
  align-items: center;
  gap: 5px;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
}

.like-button:hover::after {
  content: attr(title);
  position: absolute;
  top: -30px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(0, 0, 0, 0.8);
  color: white;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  white-space: nowrap;
  pointer-events: none;
  opacity: 0;
  transition: opacity 0.2s ease;
}

.like-button:hover::after {
  opacity: 1;
}

.like-button:hover {
  background: rgba(255, 255, 255, 1);
  transform: scale(1.05);
}

.like-button.liked {
  background: rgba(255, 99, 99, 0.9);
  color: white;
}

.like-button.liked:hover {
  background: rgba(255, 99, 99, 1);
}

.like-icon {
  font-size: 16px;
}

.like-count {
  font-size: 14px;
  font-weight: bold;
}
</style>