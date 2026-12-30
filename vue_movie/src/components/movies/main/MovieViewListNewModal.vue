<template>
  <dialog ref="dialog" class="modal-overlay" aria-label="영화 목록" @close="$emit('close')" @click.self="dialog.close()" @keydown="onKeydown">
    <button class="close-button" aria-label="닫기" @click="dialog.close()">×</button>

    <div class="modal-strip-container" @click.self="dialog.close()">
      <div
        v-for="(movie, index) in movies"
        :key="movie.id"
        class="modal-strip"
        :class="{ active: currentIndex === index }"
        :style="getStripStyle(index)"
        @click="currentIndex = index"
      >
        <div class="strip-inner">
          <img :src="movie.poster" :alt="movie.title">
          <div v-if="currentIndex === index" class="movie-info">
            <div class="title-like">
              <h3>{{ movie.title }}</h3>
              <button
                class="like-button"
                :class="{ liked: isLiked(movie.id) }"
                :aria-pressed="isLiked(movie.id)"
                :aria-label="`${movie.title} 좋아요`"
                :disabled="pendingId === movie.id"
                @click.stop="toggleLike(movie.id)"
              >
                {{ isLiked(movie.id) ? '♥' : '♡' }}
              </button>
            </div>
            <p class="release-date">{{ formatDate(movie.release_date) }}</p>
            <p class="overview">{{ movie.overview }}</p>
            <RouterLink class="detail-link" :to="{ name: 'MovieDetail', params: { id: movie.id } }">
              상세보기 →
            </RouterLink>
          </div>
        </div>
      </div>
    </div>

    <div class="navigation-buttons">
      <button class="nav-button" aria-label="이전 영화" :disabled="currentIndex === 0" @click="move(-1)">‹</button>
      <button class="nav-button" aria-label="다음 영화" :disabled="currentIndex === movies.length - 1" @click="move(1)">›</button>
    </div>
  </dialog>
</template>

<script setup>
import { onMounted, ref } from 'vue'

import { useLike } from '@/composables/useLike'
import { formatDate } from '@/utils'

const props = defineProps({ movies: { type: Array, required: true } })
defineEmits(['close'])

const { isLiked, toggleLike, pendingId } = useLike('movies')
const dialog = ref(null)
const currentIndex = ref(0)

const GAP = 20
const stripWidth = Math.min(180, window.innerWidth * 0.4)
const activeWidth = Math.min(500, window.innerWidth * 0.82)

function getStripStyle(index) {
  const position = index - currentIndex.value
  const distance = Math.abs(position)
  const offset = distance && activeWidth / 2 + stripWidth / 2 + GAP + (distance - 1) * (stripWidth + GAP)
  return {
    transform: `translateX(calc(-50% + ${Math.sign(position) * offset}px)) scale(${distance ? 0.95 : 1})`,
    width: `${distance ? stripWidth : activeWidth}px`,
    zIndex: 10 - distance,
    opacity: distance ? Math.max(0, 0.5 - distance * 0.1) : 1,
  }
}

function move(step) {
  currentIndex.value = Math.max(0, Math.min(props.movies.length - 1, currentIndex.value + step))
}

function onKeydown({ key }) {
  if (key === 'ArrowLeft') move(-1)
  if (key === 'ArrowRight') move(1)
}

onMounted(() => dialog.value.showModal())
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

.modal-overlay {
  box-sizing: border-box;
  width: 100vw;
  height: 100dvh;
  max-width: none;
  max-height: none;
  margin: 0;
  border: 0;
  color: white;
  padding: 0;
}

.detail-link {
  display: inline-block;
  margin-top: 16px;
  padding: 8px 16px;
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 20px;
  font-size: 0.85rem;
}

.detail-link:hover {
  background: rgba(255, 255, 255, 0.1);
}
</style>
