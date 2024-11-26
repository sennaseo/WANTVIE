<template>
  <div class="modal-wrapper" @click="$emit('close')" v-if="isDataValid">
    <div class="modal-content" @click.stop>
      <!-- Now Playing Section -->
      <div class="modal-card">
        <div class="now-playing-content">
          <button class="close-button" @click="$emit('close')">×</button>
          <img :src="wheelImage" alt="Film wheel" class="film-wheel" />
          <div class="playing-info">
            <div class="header">
              <div class="title-group">
                <h2>Now Playing</h2>
                <h3>{{ currentMovie?.title || 'Loading...' }}</h3>
                <p class="date">{{ currentMovie?.release_date || '' }}</p>
              </div>
            </div>
            
            <div class="progress-bar-container">
              <input 
                type="range" 
                min="0"
                max="100"
                v-model="progress"
                class="progress-bar"
              >
            </div>

            <div class="media-controls">
              <button class="control-btn">⟲</button>
              <button class="control-btn">⋖</button>
              <button class="control-btn play-pause" @click="togglePlay">
                {{ isPlaying ? '⏸︎' : '▶' }}
              </button>
              <button class="control-btn">⋗</button>
              <button class="control-btn">↻</button>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Playlist Section -->
      <div class="modal-card">
        <div class="playlist-content">
          <div class="playlist-header">
            <h2>Play Lists</h2>
            <button class="close-button" @click="$emit('close')">×</button>
          </div>
          
          <div class="playlist-carousel">
            <button 
              class="nav-button prev" 
              @click="prevMovie"
              :disabled="currentIndex === 0"
            >‹</button>
            
            <div class="playlist-viewport">
              <div 
                class="movie-list"
                :style="{ transform: `translateX(${-currentIndex * 200}px)` }"
              >
                <div
                  v-for="(movie, index) in validMovies"
                  :key="movie.id || index"
                  class="movie-card"
                  :class="{ 
                    'active': index === currentIndex,
                    'clickable': true
                  }"
                  @click="handleMovieClick(movie)"
                >
                  <div class="rating" v-if="index === currentIndex">⭐️⭐️⭐️</div>
                  <div class="poster-container">
                    <img 
                      :src="movie.poster || '/placeholder-image.jpg'" 
                      :alt="movie.title || 'Movie poster'"
                      class="playlist-poster"
                      @error="handleImageError"
                    />
                    <img :src="wheelImage" alt="Film wheel" class="wheel-mini" />
                  </div>
                  <div class="movie-info">
                    <p class="title">{{ movie.title || 'Unknown Title' }}</p>
                    <p class="date">{{ movie.release_date || 'Release date not available' }}</p>
                  </div>
                </div>
              </div>
            </div>

            <button 
              class="nav-button next" 
              @click="nextMovie"
              :disabled="currentIndex === validMovies.length - 1"
            >›</button>
          </div>
        </div>
      </div>

      <!-- Overview Section -->
      <div class="modal-card">
        <div class="overview-content">
          <button class="close-button" @click="$emit('close')">×</button>
          <div class="overview-header">
            <button 
              @click.stop="handleLike"
              class="like-button"
              :class="{ 'liked': isMovieLiked }"
            >
              <span v-if="isMovieLiked">♥</span>
              <span v-else>♡</span>
            </button>
            <div class="title-group">
              <h3>{{ currentMovie?.title || 'Loading...' }}</h3>
            </div>
          </div>
          <div class="overview-body" v-if="currentMovie">
            <div class="poster-container">
              <img 
                :src="currentMovie.poster || '/placeholder-image.jpg'" 
                :alt="currentMovie.title || 'Movie poster'"
                class="movie-poster"
                @error="handleImageError"
              />
            </div>
            <div class="overview-title-text">
              <div class="overview-header">
                <h2 class="overview-title">OVERVIEW</h2>
              </div>
              <div class="overview-container">
                <p class="overview-text">
                  {{ currentMovie.overview || 'Overview not available' }}
                </p>
                <button 
                  @click="goToDetail"
                  class="detail-button"
                  v-if="currentMovie.id"
                >
                  <span class="detail-text">상세보기</span>
                  <span class="arrow">→</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useMovieStore } from '@/stores/movie'
import { useAccountStore } from '@/stores/account'
import { useRouter } from 'vue-router'

// Props 정의와 유효성 검사 강화
const props = defineProps({
  movies: {
    type: Array,
    required: true,
    validator: (value) => {
      return Array.isArray(value) && value.length > 0
    }
  },
  initial: {
    type: Number,
    default: 0,
    validator: (value) => {
      return typeof value === 'number' && value >= 0
    }
  }
})

const emit = defineEmits(['close'])

// Composition API hooks
const router = useRouter()
const movieStore = useMovieStore()
const accountStore = useAccountStore()

// 반응형 상태
const currentIndex = ref(0)
const isPlaying = ref(true)
const progress = ref(30)

// 데이터 유효성 확인을 위한 computed 속성
const isDataValid = computed(() => {
  return props.movies && Array.isArray(props.movies) && props.movies.length > 0
})

// 유효한 영화 목록 필터링
const validMovies = computed(() => {
  if (!isDataValid.value) return []
  return props.movies.map(movie => ({
    id: movie?.id,
    title: movie?.title || 'Unknown Title',
    poster: movie?.poster || '/placeholder-image.jpg',
    release_date: movie?.release_date || 'Release date not available',
    overview: movie?.overview || 'Overview not available'
  }))
})

// 현재 선택된 영화 정보
const currentMovie = computed(() => {
  if (!isDataValid.value || currentIndex.value >= validMovies.value.length) {
    return null
  }
  return validMovies.value[currentIndex.value]
})

// 이미지 URL
const wheelImage = new URL('@/assets/wheel.png', import.meta.url).href

// 좋아요 상태
const isMovieLiked = computed(() => 
  currentMovie.value?.id ? movieStore.isMovieLiked(currentMovie.value.id) : false
)

// 메서드들
const handleImageError = (event) => {
  event.target.src = '/placeholder-image.jpg'
}

const togglePlay = () => {
  isPlaying.value = !isPlaying.value
}

const prevMovie = () => {
  if (currentIndex.value > 0) {
    currentIndex.value--
  }
}

const nextMovie = () => {
  if (currentIndex.value < validMovies.value.length - 1) {
    currentIndex.value++
  }
}

const handleLike = async () => {
  if (!currentMovie.value?.id) return
  
  try {
    if (!accountStore.isLogin) {
      router.push('/login')
      return
    }
    await movieStore.toggleMovieLike(currentMovie.value.id)
  } catch (error) {
    console.error('좋아요 처리 중 오류:', error)
  }
}

const handleMovieClick = (movie) => {
  if (!movie?.id) return
  
  router.push(`/movies/${movie.id}`)
  emit('close')
}

const goToDetail = () => {
  if (!currentMovie.value?.id) return
  
  router.push(`/movies/${currentMovie.value.id}`)
  emit('close')
}

// 컴포넌트 초기화
onMounted(() => {
  // 초기 인덱스 설정 (유효성 검사 포함)
  if (props.initial >= 0 && props.initial < props.movies.length) {
    currentIndex.value = props.initial
  }
})

// props 변경 감지
watch(() => props.initial, (newValue) => {
  if (newValue >= 0 && newValue < props.movies.length) {
    currentIndex.value = newValue
  }
})
</script>

<style scoped>
.modal-wrapper {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgb(18, 18, 18);
  overflow-y: auto;
  z-index: 50;
  backdrop-filter: blur(8px); /* 배경에 블러 효과 추가 */
}

.modal-content {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  max-width: 700px;
  margin: 8rem auto;
  padding: 0 1rem;
}

.modal-card {
  background: #2A2A2A;
  border-radius: 12px;
  position: relative;
  width: 100%;
}

/* Now Playing Section */
.now-playing-content {
  position: relative;
  padding: 1.5rem 1.5rem 1.5rem 11rem;
  min-height: 180px;
  height: 250px;
}

.film-wheel {
  position: absolute;
  left: 1.5rem;
  top: 50%;
  transform: translateY(-50%);
  width: 250px;
  height: 250px;
  object-fit: contain;
}

.playing-info{
  margin-left: 110px;
  margin-bottom: 30px;
  padding-right: 30px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  color: white;
}

.title-group h2 {
  font-size: 0.85rem;
  opacity: 0.8;
  margin-bottom: 0.25rem;
}

.title-group h3 {
  font-size: 1.5rem;
  margin: 0 0 0.25rem;
}

.title-group p {
  font-size: 0.8rem;
  margin: 0 0 0.25rem;
}

.date {
  color: rgba(255, 255, 255, 0.6);
  font-size: 0.9rem;
}

.runtime {
  color: rgba(255, 255, 255, 0.6);
  font-size: 0.85rem;
}

.progress-bar-container {
  margin: 1rem 0;
}

.progress-bar {
  width: 100%;
  height: 3px;
  -webkit-appearance: none;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 2px;
  outline: none;
  overflow: hidden;
}

.progress-bar::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 0;
  height: 0;
}

.media-controls {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 2rem;
}

.control-btn {
  background: none;
  border: none;
  color: white;
  font-size: 1.25rem;
  cursor: pointer;
  opacity: 0.8;
  padding: 0.25rem;
}

.play-pause {
  width: 2.5rem;
  height: 2.5rem;
  border: 2px solid white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
}

/* Overview Section */
.overview-content {
  padding: 1.5rem;
  color: white;
}

.overview-header {
  display: flex;
  align-items: flex-start;
}

.like-button {
  background: none;
  border: none;
  color: white;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 5px 10px;
  transition: all 0.2s ease;
  margin: 0 15px 15px 15px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
}

.like-button.liked {
  color: #ff4081;
  transform: scale(1.1);
}

.overview-body {
  display: flex;
  gap: 2rem;
  align-items: flex-start;
  padding: 0 20px;
}

.poster-container {
  position: relative;
  width: 140px;
  flex-shrink: 0;
}

.overview-body .poster-container {
  width: 180px;
}

.movie-poster {
  width: 100%;
  border-radius: 8px;
}

.wheel-overlay {
  position: absolute;
  right: -1.5rem;
  top: 50%;
  transform: translateY(-50%);
  width: 3rem;
  height: 3rem;
  object-fit: contain;
}

.overview-title-text{
  display: flex;
  flex-direction: column;
  padding: 0 0 0 1rem;
}

.overview-title{
  margin: 0;
}

.overview-text {
  flex: 1;
  line-height: 1.5;
  opacity: 0.8;
  font-size: 0.9rem;
  white-space: pre-line;
  max-height: 9rem; /* 6줄 제한 */
  overflow: hidden;
  position: relative;
}

.overview-text::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2rem;
  background: linear-gradient(transparent, #2A2A2A);
  pointer-events: none;
}

.detail-button {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: none;
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: white;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  cursor: pointer;
  font-size: 0.85rem;
  transition: all 0.2s ease;
}

.detail-button:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.3);
}

.detail-button .arrow {
  transition: transform 0.2s ease;
}

.detail-button:hover .arrow {
  transform: translateX(4px);
}

/* 모바일 대응 */
@media (max-width: 768px) {
  .overview-text {
    max-height: 7.5rem; /* 모바일에서는 5줄로 제한 */
  }
}

/* Playlist Section */
.playlist-content {
  padding: 1.5rem;
  color: white;
}

.playlist-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  z-index: 0;
  margin: 0;
  padding: 0;
}

.playlist-header h2 {
  font-size: 1.25rem;
  margin: 0;
  padding: 0;
}

.playlist-carousel {
  position: relative;
  z-index: 0;
}

.playlist-viewport {
  overflow: hidden;
  margin: 0 2.5rem;
  padding-top: 2.5rem;
}

.movie-list {
  display: flex;
  gap: 60px;
  transition: transform 0.5s cubic-bezier(0.4, 0, 0.2, 1);
  padding: 0 calc(50% - 60px);
}

.movie-card {
  position: relative;
  width: 140px;
  transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
  flex-shrink: 0;
  opacity: 0.6;
  transform: scale(0.9);
  cursor: pointer;
}

.movie-card.clickable:hover {
  opacity: 0.8;
  transform: scale(0.95);
}

.movie-card.active {
  opacity: 1;
  transform: scale(1.1);
  cursor: default;
}

.rating {
  position: absolute;
  top: -1.5rem;
  left: 0;
  right: 0;
  text-align: center;
}

.playlist-poster {
  width: 90%;
  border-radius: 8px;
  z-index: 10;
}

.playlist-carousel{
  z-index: 0;
}

.wheel-mini {
  position: absolute;
  left: 0.5rem;
  top: 50%;
  transform: translateY(-50%);
  height: 100%;
  object-fit: contain;
  z-index: -1;
}

.movie-info {
  text-align: center;
  margin-top: 0.75rem;
}

.movie-info .title {
  font-weight: 500;
  margin-bottom: 0.25rem;
  font-size: 0.9rem;
}

.movie-info .date {
  font-size: 0.8rem;
}

.close-button {
  position: absolute;
  top: 0.75rem;
  right: 0.75rem;
  width: 2rem;
  height: 2rem;
  border-radius: 50%;
  border: none;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  font-size: 1.25rem;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  z-index: 10;
}

.nav-button {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  width: 2rem;
  height: 2rem;
  border-radius: 50%;
  border: none;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  font-size: 1.25rem;
  cursor: pointer;
  z-index: 3;
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-button.prev { left: 0.75rem; }
.nav-button.next { right: 0.75rem; }

.nav-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .modal-content {
    padding: 0 0.75rem;
    margin: 1rem auto;
  }

  .now-playing-content {
    padding: 7rem 1rem 1.5rem;
  }

  .film-wheel {
    left: 50%;
    transform: translate(-50%, 0);
    top: 1.5rem;
    width: 100px;
    height: 100px;
  }

  .overview-body {
    flex-direction: column;
  }

  .poster-container {
    margin: 0 auto;
  }

  .movie-list {
    padding: 0 calc(50% - 50px);
  }
}
</style>