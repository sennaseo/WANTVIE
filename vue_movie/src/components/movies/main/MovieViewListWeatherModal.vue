<template>
  <Transition name="modal">
    <div class="modal-overlay" @click.self="$emit('close')">
      <button class="close-button" @click="$emit('close')">×</button>
      
      <div class="modal-strip-container">
        <div 
          v-for="(movie, index) in movies" 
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
            >
            <div class="movie-info" v-if="currentIndex === index">
              <h3>{{ movie.title }}</h3>
              <p>{{ movie.overview }}</p>
            </div>
          </div>
        </div>
      </div>

      <div class="navigation-buttons">
        <button 
          class="nav-button prev" 
          @click="prevSlide"
          :disabled="currentIndex === 0"
          v-show="currentIndex > 0"
          aria-label="이전 이미지"
        >
          ‹
        </button>
        <button 
          class="nav-button next" 
          @click="nextSlide"
          :disabled="currentIndex === movies.length - 1"
          v-show="currentIndex < movies.length - 1"
          aria-label="다음 이미지"
        >
          ›
        </button>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useMovieStore } from '@/stores/movie'

const router = useRouter()
const movieStore = useMovieStore()
const emit = defineEmits(['close'])

const props = defineProps({
  movies: {
    type: Array,
    required: true
  },
  initial: {
    type: Number,
    default: 0
  }
})

const currentIndex = ref(props.initial)
const STRIP_WIDTH = 180
const EXPANDED_WIDTH = 500 // 펼쳐진 상태의 너비
const lastClickTime = ref(0)
const DOUBLE_CLICK_THRESHOLD = 300

watch(() => props.initial, (newIndex) => {
  currentIndex.value = newIndex
})

const getStripStyle = (index) => {
  const position = index - currentIndex.value
  let translateX = 0
  let width = STRIP_WIDTH
  let opacity = 0.4
  let scale = 1
  
  if (position === 0) {
    // 활성화된 중앙 스트립
    width = EXPANDED_WIDTH
    opacity = 1
    scale = 1
    translateX = 0
  } else if (position < 0) {
    // 왼쪽 스트립들
    translateX = -EXPANDED_WIDTH/2 - (Math.abs(position) - 1) * (STRIP_WIDTH + 20) - STRIP_WIDTH
    opacity = 0.4 - Math.abs(position) * 0.1
    scale = 0.95
  } else {
    // 오른쪽 스트립들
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
      // overflow 스타일 복구 후 라우터 이동
      document.body.style.overflow = 'auto'
      router.push({
        name: 'MovieDetail',
        params: { id: String(movie.id) }
      })
      emit('close') // 모달도 함께 닫아줍니다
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
  if (currentIndex.value < props.movies.length - 1) {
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

onMounted(() => {
  document.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  document.addEventListener('keydown', handleKeydown)
  document.body.style.overflow = 'auto'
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
  cursor: default;
  height: 80vh;
}

.modal-strip.prev,
.modal-strip.next {
  z-index: 9;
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
  height: 75%;  /* 그라데이션 높이 증가 */
  background: linear-gradient(
    to bottom,
    transparent 0%,
    rgba(0, 0, 0, 0.5) 30%,
    rgba(0, 0, 0, 0.85) 60%,
    rgba(0, 0, 0, 0.95) 100%
  );
  opacity: 1; /* opacity를 1로 변경 */
  transition: opacity 0.6s ease;
  pointer-events: none;
}

.modal-strip.active .strip-inner::after {
  opacity: 1;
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
  padding: 30px;  /* 패딩 증가 */
  color: white;
  opacity: 0;
  transform: translateY(20px);
  transition: all 0.4s ease;
  z-index: 2;  /* 그라데이션 위에 표시되도록 */
}

.modal-strip.active .movie-info {
  opacity: 1;
  transform: translateY(0);
}

.movie-info h3 {
  margin: 0 0 15px 0;  /* 마진 증가 */
  font-size: 1.5rem;
  font-weight: 600;  /* 폰트 두께 증가 */
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);  /* 텍스트 그림자 추가 */
}

.movie-info p {
  margin: 0;
  font-size: 1rem;
  line-height: 1.5;  /* 줄 간격 증가 */
  opacity: 0.95;  /* 불투명도 증가 */
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3);  /* 텍스트 그림자 추가 */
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

/* 반응형 스타일 */
@media (max-width: 768px) {
  .movie-info {
    padding: 20px;  /* 모바일에서 패딩 감소 */
  }
  
  .movie-info h3 {
    font-size: 1.2rem;
    margin-bottom: 10px;
  }
  
  .movie-info p {
    font-size: 0.9rem;
    -webkit-line-clamp: 2;
  }
  
  .strip-inner::after {
    height: 60%;  /* 모바일에서 그라데이션 높이 조정 */
  }
}
</style>