<template>
  <Transition name="modal">
    <div class="modal-overlay" @click.self="$emit('close')">
      <button class="close-button" @click="$emit('close')">×</button>
      
      <div class="modal-strip-container">
        <div 
          v-for="(movie, index) in categoryMovies" 
          :key="index"
          class="modal-strip"
          :class="{ 
            'active': currentIndex === index,
            'prev': index === currentIndex - 1,
            'next': index === currentIndex + 1
          }"
          :style="getStripStyle(index)"
          @click="handleStripClick(index, movie)"
        >
          <div class="strip-inner">
            <img 
              :src="movie.poster" 
              :alt="movie.title"
              loading="lazy"
              @error="handleImageError"
            >
            <div class="movie-info" v-if="currentIndex === index">
              <div class="title-like">
                <h3>{{ movie.title }}</h3>
                <button 
                  @click.stop="handleLikeClick(movie.id)"
                  class="like-button"
                  :class="{ 'liked': isLiked(movie.id) }"
                  :disabled="isLikeLoading"
                >
                  <span v-if="isLiked(movie.id)">♥</span>
                  <span v-else>♡</span>
                </button>
              </div>
              <p class="release-date">{{ formatDate(movie.release_date) }}</p>
              <p class="overview">{{ movie.overview }}</p>
            </div>
          </div>
        </div>
      </div>

      <div class="navigation-buttons">
        <button 
          class="nav-button prev" 
          @click.stop="prevSlide"
          :disabled="currentIndex === 0"
          v-show="currentIndex > 0"
          aria-label="이전 영화"
        >
          ‹
        </button>
        <button 
          class="nav-button next" 
          @click.stop="nextSlide"
          :disabled="currentIndex === categoryMovies.length - 1"
          v-show="currentIndex < categoryMovies.length - 1"
          aria-label="다음 영화"
        >
          ›
        </button>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useMovieStore } from '@/stores/movie'
import { useAccountStore } from '@/stores/account';

const accountStore  = useAccountStore()
const emit = defineEmits(['close'])
const router = useRouter()
const movieStore = useMovieStore()

const props = defineProps({
  category: {
    type: String,
    required: true
  },
  initialIndex: {
    type: Number,
    default: 0
  }
})

const currentIndex = ref(props.initialIndex)
const STRIP_WIDTH = 180
const EXPANDED_WIDTH = 500
const lastClickTime = ref(0)
const DOUBLE_CLICK_THRESHOLD = 300
const isLikeLoading = ref(false)  // 좋아요 로딩 상태 추가

const categoryMovies = computed(() => {
  switch(props.category) {
    case 'thriller':
      return movieStore.thrillerMovies
    case 'fantasy':
      return movieStore.fantasyMovies
    case 'war':
      return movieStore.warMovies
    case 'animation':
      return movieStore.animationMovies
    default:
      return movieStore.genreMovies[props.category] || []
  }
})

watch(() => props.initialIndex, (newIndex) => {
  currentIndex.value = newIndex
})

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

const handleImageError = (event) => {
  event.target.style.display = 'none'
  event.target.parentElement.classList.add('no-poster')
  event.target.parentElement.innerHTML = '<span>이미지 없음</span>'
}

const getStripStyle = (index) => {
  const position = index - currentIndex.value
  let translateX = 0
  let width = STRIP_WIDTH
  let opacity = 0.4
  let scale = 1
  
  if (position === 0) {
    width = EXPANDED_WIDTH
    opacity = 1
    scale = 1
    translateX = 0
  } else if (position < 0) {
    translateX = -EXPANDED_WIDTH/2 - (Math.abs(position) - 1) * (STRIP_WIDTH + 20) - STRIP_WIDTH
    opacity = 0.4 - Math.abs(position) * 0.1
    scale = 0.95
  } else {
    translateX = EXPANDED_WIDTH/2 + (position - 1) * (STRIP_WIDTH + 20) + STRIP_WIDTH
    opacity = 0.4 - Math.abs(position) * 0.1
    scale = 0.95
  }
  
  return {
    transform: `translateX(calc(-50% + ${translateX}px)) scale(${scale})`,
    width: `${width}px`,
    zIndex: 10 - Math.abs(position),
    opacity
  }
}

const handleStripClick = (index, movie) => {
  const currentTime = new Date().getTime()
  const timeDiff = currentTime - lastClickTime.value

  if (Math.abs(index - currentIndex.value) <= 1) {
    if (index === currentIndex.value && timeDiff < DOUBLE_CLICK_THRESHOLD) {
      router.push({
        name: 'MovieDetail',
        params: { id: String(movie.id) }
      })
    } else {
      currentIndex.value = index
    }
  }
  
  lastClickTime.value = currentTime
}

const prevSlide = () => {
  if (currentIndex.value > 0) {
    currentIndex.value--
  }
}

const nextSlide = () => {
  if (currentIndex.value < categoryMovies.value.length - 1) {
    currentIndex.value++
  }
}

const handleKeydown = (e) => {
  if (['ArrowLeft', 'ArrowRight', 'Escape'].includes(e.key)) {
    e.preventDefault()
  }
  
  if (e.key === 'ArrowLeft') {
    prevSlide()
  } else if (e.key === 'ArrowRight') {
    nextSlide()
  } else if (e.key === 'Escape') {
    emit('close')
  }
}

// 좋아요 기능 구현
// 좋아요 관련 함수 추가
const handleLikeClick = async (movieId) => {
  try {
    if (!accountStore.isLogin) {
      router.push('/login')
      return
    }
    
    isLikeLoading.value = true
    await movieStore.toggleMovieLike(movieId)
  } catch (error) {
    console.error('좋아요 처리 중 오류:', error)
  } finally {
    isLikeLoading.value = false
  }
}

const isLiked = (movieId) => {
  return movieStore.isMovieLiked(movieId)
}


onMounted(() => {
  document.addEventListener('keydown', handleKeydown)
  if (accountStore.isLogin) {
    movieStore.initializeLikedMovies()
  }
})

onUnmounted(() => {
  document.removeEventListener('keydown', handleKeydown)
})
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgb(18, 18, 18);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-strip-container {
  position: relative;
  height: 80vh;
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.modal-strip {
  position: absolute;
  height: 80vh;
  width: 180px;
  left: 50%;
  transition: all 0.6s cubic-bezier(0.4, 0, 0.2, 1);
  will-change: transform, width, opacity;
  cursor: pointer;
}

.modal-strip.active {
  cursor: pointer;
  height: 80vh;
}

.strip-inner {
  height: 100%;
  width: 100%;
  position: relative;
  overflow: hidden;
  border-radius: 4px;
  transition: all 0.6s cubic-bezier(0.4, 0, 0.2, 1);
}

.strip-inner::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 75%;
  background: linear-gradient(
    to bottom,
    transparent 0%,
    rgba(0, 0, 0, 0.5) 30%,
    rgba(0, 0, 0, 0.85) 60%,
    rgba(0, 0, 0, 0.95) 100%
  );
  opacity: 1;
  transition: opacity 0.6s ease;
  pointer-events: none;
}

.strip-inner img {
  height: 100%;
  width: 100%;
  object-fit: cover;
  filter: grayscale(100%);
  transition: all 0.6s cubic-bezier(0.4, 0, 0.2, 1);
}

.modal-strip.active .strip-inner img {
  filter: grayscale(0%);
  box-shadow: 0 0 30px rgba(0, 0, 0, 0.5);
}

.movie-info {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 30px;
  color: white;
  opacity: 0;
  transform: translateY(20px);
  transition: all 0.4s ease;
  z-index: 2;
}

.modal-strip.active .movie-info {
  opacity: 1;
  transform: translateY(0);
}

.movie-info h3 {
  margin: 0 0 10px 0;
  font-size: 1.5rem;
  font-weight: 600;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

.release-date {
  margin: 0 0 15px 0;
  font-size: 0.9rem;
  opacity: 0.8;
}

.overview {
  margin: 0;
  font-size: 1rem;
  line-height: 1.5;
  opacity: 0.95;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3);
}

.close-button {
  position: fixed;
  top: 20px;
  right: 20px;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  border: none;
  color: white;
  font-size: 24px;
  cursor: pointer;
  z-index: 1001;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background-color 0.3s;
}

.close-button:hover {
  background: rgba(255, 255, 255, 0.2);
}

.navigation-buttons {
  position: fixed;
  bottom: 40px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: 20px;
  z-index: 1001;
}

.nav-button {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  border: none;
  color: white;
  font-size: 24px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background-color 0.3s;
}

.nav-button:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.2);
}

.nav-button:disabled {
  opacity: 0.5;
  cursor: default;
}

.no-poster {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #1a1a1a;
  color: #666;
  font-size: 1.2rem;
}

@media (max-width: 768px) {
  .movie-info {
    padding: 20px;
  }
  
  .movie-info h3 {
    font-size: 1.2rem;
    margin-bottom: 8px;
  }

  .release-date {
    font-size: 0.8rem;
    margin-bottom: 10px;
  }
  
  .overview {
    font-size: 0.9rem;
    -webkit-line-clamp: 2;
  }
  
  .strip-inner::after {
    height: 60%;
  }
}

/* 좋아요 버튼 */
.title-like {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
}

.title-like h3 {
  margin: 0;
  flex: 1;
}

.like-button {
  background: none;
  border: none;
  color: white;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 5px 10px;
  transition: all 0.2s ease;
  margin-left: 15px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
}

.like-button:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.2);
  transform: scale(1.1);
}

.like-button.liked {
  color: #ff4081;
}

.like-button:disabled {
  opacity: 0.5;
  cursor: wait;
}


</style>