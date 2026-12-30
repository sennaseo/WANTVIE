<template>
  <dialog ref="dialog" class="modal-wrapper" aria-label="플레이리스트 재생" @close="$emit('close')" @click.self="dialog.close()" @keydown="onKeydown">
    <div class="modal-content">
      <div class="modal-card">
        <div class="now-playing-content">
          <button class="close-button" aria-label="닫기" @click="dialog.close()">×</button>
          <img :src="wheelImage" alt="" class="film-wheel" :class="{ spinning: isPlaying }">
          <div class="playing-info">
            <div class="header">
              <div class="title-group">
                <h2>Now Playing</h2>
                <h3>{{ current.title }}</h3>
                <p class="date">{{ current.release_date }}</p>
              </div>
            </div>

            <div class="progress-bar-container">
              <input
                v-model.number="progress"
                type="range"
                min="0"
                max="100"
                class="progress-bar"
                aria-label="재생 위치"
                :style="{ '--progress': `${progress}%` }"
              >
            </div>

            <div class="media-controls">
              <button class="control-btn" aria-label="처음으로" @click="go(0)">⟲</button>
              <button class="control-btn" aria-label="이전 영화" :disabled="index === 0" @click="go(index - 1)">⋖</button>
              <button class="control-btn play-pause" :aria-label="isPlaying ? '일시정지' : '재생'" @click="isPlaying = !isPlaying">
                {{ isPlaying ? '⏸︎' : '▶' }}
              </button>
              <button class="control-btn" aria-label="다음 영화" :disabled="isLast" @click="go(index + 1)">⋗</button>
              <button class="control-btn" :class="{ on: isRepeat }" aria-label="반복 재생" :aria-pressed="isRepeat" @click="isRepeat = !isRepeat">↻</button>
            </div>
          </div>
        </div>
      </div>

      <div class="modal-card">
        <div class="playlist-content">
          <div class="playlist-header">
            <h2>Play Lists</h2>
          </div>

          <div class="playlist-carousel">
            <button class="nav-button prev" aria-label="이전 영화" :disabled="index === 0" @click="go(index - 1)">‹</button>
            <div class="playlist-viewport">
              <div class="movie-list" :style="{ transform: `translateX(${-index * 200}px)` }">
                <button
                  v-for="(movie, i) in movies"
                  :key="movie.id"
                  class="movie-card"
                  :class="{ active: i === index, clickable: i !== index }"
                  @click="go(i)"
                >
                  <span v-if="i === index" class="rating">⭐ {{ movie.vote_average }}</span>
                  <span class="poster-container">
                    <img :src="movie.poster" alt="" class="playlist-poster">
                    <img :src="wheelImage" alt="" class="wheel-mini">
                  </span>
                  <span class="movie-info">
                    <span class="title">{{ movie.title }}</span>
                    <span class="date">{{ movie.release_date }}</span>
                  </span>
                </button>
              </div>
            </div>
            <button class="nav-button next" aria-label="다음 영화" :disabled="isLast" @click="go(index + 1)">›</button>
          </div>
        </div>
      </div>

      <div class="modal-card">
        <div class="overview-content">
          <div class="overview-header">
            <button
              class="like-button"
              :class="{ liked: isLiked(current.id) }"
              :aria-pressed="isLiked(current.id)"
              :aria-label="`${current.title} 좋아요`"
              :disabled="pendingId === current.id"
              @click="toggleLike(current.id)"
            >
              {{ isLiked(current.id) ? '♥' : '♡' }}
            </button>
            <div class="title-group">
              <h3>{{ current.title }}</h3>
            </div>
          </div>
          <div class="overview-body">
            <div class="poster-container">
              <img :src="current.poster" :alt="current.title" class="movie-poster">
            </div>
            <div class="overview-title-text">
              <h2 class="overview-title">OVERVIEW</h2>
              <p class="overview-text">{{ current.overview || '등록된 줄거리가 없습니다.' }}</p>
              <RouterLink class="detail-button" :to="{ name: 'MovieDetail', params: { id: current.id } }">
                상세보기 <span class="arrow">→</span>
              </RouterLink>
            </div>
          </div>
        </div>
      </div>
    </div>
  </dialog>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'

import wheelImage from '@/assets/wheel.png'
import { useLike } from '@/composables/useLike'

const props = defineProps({ movies: { type: Array, required: true } })
defineEmits(['close'])

const SECONDS_PER_MOVIE = 6
const TICK = 100

const { isLiked, toggleLike, pendingId } = useLike('movies')
const dialog = ref(null)
const index = ref(0)
const progress = ref(0)
const isRepeat = ref(false)
// 움직임 줄이기를 켠 사용자에게는 자동으로 넘기지 않는다.
const isPlaying = ref(!matchMedia('(prefers-reduced-motion: reduce)').matches)

const current = computed(() => props.movies[index.value])
const isLast = computed(() => index.value === props.movies.length - 1)

function go(next) {
  index.value = Math.max(0, Math.min(props.movies.length - 1, next))
  progress.value = 0
}

function tick() {
  if (!isPlaying.value) return
  progress.value += TICK / (SECONDS_PER_MOVIE * 10)
  if (progress.value < 100) return
  if (isLast.value && !isRepeat.value) {
    progress.value = 100
    isPlaying.value = false
  } else {
    go(isLast.value ? 0 : index.value + 1)
  }
}

function onKeydown({ key, target }) {
  if (target.type === 'range') return
  if (key === 'ArrowLeft') go(index.value - 1)
  if (key === 'ArrowRight') go(index.value + 1)
}

let timer
onMounted(() => {
  dialog.value.showModal()
  timer = setInterval(tick, TICK)
})
onUnmounted(() => clearInterval(timer))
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
  max-width: 800px;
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
  height: 2px;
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

.modal-wrapper {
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

/* 회전과 위치 이동이 섞이지 않도록 transform 대신 translate를 쓴다. */
.film-wheel {
  transform: none;
  translate: 0 -50%;
}

.film-wheel.spinning {
  animation: spin 8s linear infinite;
}

@keyframes spin {
  to {
    rotate: 360deg;
  }
}

.progress-bar {
  height: 4px;
  background: linear-gradient(to right, #22c55e var(--progress), rgba(255, 255, 255, 0.15) var(--progress));
}

.playlist-viewport {
  padding-bottom: 1.5rem;
}

.control-btn:disabled {
  opacity: 0.3;
  cursor: default;
}

.control-btn.on {
  color: #22c55e;
  opacity: 1;
}

.movie-card {
  padding: 0;
  border: 0;
  background: none;
  color: inherit;
  text-align: center;
}

.movie-card .poster-container,
.movie-info,
.movie-info .title,
.movie-info .date {
  display: block;
}

.overview-title {
  margin-bottom: 12px;
}

.overview-text {
  margin: 0 0 16px;
}

.detail-button {
  align-self: flex-start;
}

.like-button:disabled {
  opacity: 0.5;
}

@media (max-width: 768px) {
  .now-playing-content {
    height: auto;
  }

  .film-wheel {
    translate: -50% 0;
  }

  .playing-info {
    margin: 24px 0 0;
    padding: 0;
  }

  .overview-title-text {
    padding: 0;
  }

  .overview-body {
    padding: 0;
  }
}
</style>
