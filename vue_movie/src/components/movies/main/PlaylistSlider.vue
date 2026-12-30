<template>
  <section class="container">
    <div class="slider-container">
      <h2>{{ title }}</h2>
      <button class="slide-button prev" aria-label="이전" @click="slide(-1)">
        <span class="arrow">❮</span>
      </button>

      <div ref="slider" class="slider-wrapper">
        <div class="playlist-slider">
          <div v-for="{ key, name, list } in items" :key="key" class="weather-card">
            <div v-if="list.data" class="like-button-container">
              <button
                class="like-button"
                :class="{ liked: isLiked(list.data.playlist_id) }"
                :aria-pressed="isLiked(list.data.playlist_id)"
                :aria-label="`${name} 플레이리스트 좋아요`"
                :title="account.isLogin ? '좋아요' : '로그인이 필요합니다'"
                @click="toggleLike(list.data.playlist_id)"
              >
                <span class="like-icon">♥</span>
              </button>
            </div>

            <button
              class="card-content"
              :disabled="!list.error && !list.movies.length"
              @click="list.error ? $emit('retry', key) : $emit('open', key)"
            >
              <img v-if="list.movies[0]" :src="list.movies[0].poster" alt="" class="card-image" loading="lazy">
              <span class="card-info">
                <strong>{{ name }}</strong>
                <span v-if="list.error">불러오지 못했습니다. 눌러서 다시 시도</span>
                <span v-else-if="list.isLoading">불러오는 중...</span>
                <span v-else-if="!list.movies.length">예정된 영화가 없습니다</span>
                <slot v-else :list="list" />
              </span>
            </button>
          </div>
        </div>
      </div>

      <button class="slide-button next" aria-label="다음" @click="slide(1)">
        <span class="arrow">❯</span>
      </button>
    </div>
  </section>
</template>

<script setup>
import { useLike } from '@/composables/useLike'
import { useSlider } from '@/composables/useSlider'
import { useAccountStore } from '@/stores/account'

defineProps({
  title: { type: String, required: true },
  // [{ key, name, list }]
  items: { type: Array, required: true },
})
defineEmits(['open', 'retry'])

const account = useAccountStore()
const { slider, slide } = useSlider()
const { isLiked, toggleLike } = useLike('playlists')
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

.slider-wrapper {
  overflow-x: auto;
  scrollbar-width: none;
}

.card-content {
  display: block;
  position: relative;
  width: 100%;
  height: 100%;
  padding: 0;
  border: 0;
  background: #1a1a1a;
  text-align: left;
  cursor: pointer;
}

.card-content:disabled {
  cursor: default;
}

.card-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.card-info strong {
  font-size: 1.5rem;
}

@media (max-width: 768px) {
  .container {
    padding: 20px 0;
  }

  .slider-container {
    padding: 0 16px;
  }

  .slide-button {
    display: none;
  }

  .weather-card {
    flex-basis: 240px;
    height: 330px;
  }
}
</style>
