<template>
  <section class="boxoffice-container">
    <div class="slider-container">
      <h2 class="title">{{ status.data?.boxoffice ? '상영 중 인기 영화' : '박스오피스 인기 영화' }}</h2>
      <ListState :list="list" @retry="catalog.load(URL)" />
      <template v-if="list.movies.length">
        <button class="slide-button prev" aria-label="이전" @click="slide(-1)">
          <span class="arrow">❮</span>
        </button>

        <div ref="slider" class="slider-wrapper">
          <div class="movie-slider">
            <div v-for="movie in list.movies" :key="movie.id" class="movie-card">
              <div class="rank-badge">{{ movie.rank }}</div>
              <div class="poster-container">
                <RouterLink :to="{ name: 'MovieDetail', params: { id: movie.id } }">
                  <img :src="movie.poster" :alt="movie.title" class="movie-poster" loading="lazy">
                </RouterLink>
                <button
                  class="like-button"
                  :class="{ liked: isLiked(movie.id) }"
                  :aria-pressed="isLiked(movie.id)"
                  :aria-label="`${movie.title} 좋아요`"
                  :disabled="pendingId === movie.id"
                  @click="toggleLike(movie.id)"
                >
                  {{ isLiked(movie.id) ? '♥' : '♡' }}
                </button>
                <img class="movie-reel" src="@/assets/film.png" alt="">
              </div>
            </div>
          </div>
        </div>

        <button class="slide-button next" aria-label="다음" @click="slide(1)">
          <span class="arrow">❯</span>
        </button>
      </template>
    </div>
  </section>
</template>

<script setup>
import ListState from '@/components/ListState.vue'
import { useLike } from '@/composables/useLike'
import { useSlider } from '@/composables/useSlider'
import { useCatalogStore } from '@/stores/catalog'

const URL = 'boxoffice/'

const catalog = useCatalogStore()
const list = catalog.load(URL)
const status = catalog.load('status/')
const { slider, slide } = useSlider()
const { isLiked, toggleLike, pendingId } = useLike('movies')
</script>

<style scoped>
/* 기존 스타일 유지 */
.boxoffice-container {
  padding: 20px;
}

.title {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 20px;
}

.slider-container {
  position: relative;
  padding: 0 40px;
}

.slider-wrapper {
  overflow-x: hidden;
  scroll-behavior: smooth;
}

.movie-slider {
  display: flex;
  gap: 40px;  /* 20px에서 40px로 증가 */
  padding: 20px 20px;
}

.movie-card {
  flex: 0 0 300px;
  position: relative;
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  cursor: pointer;
  transition: transform 0.3s ease;
  padding-right: 60px;
  margin: 10px;  /* 새로 추가 */
}

.movie-card:hover {
  transform: translateY(-5px);
}

.rank-badge {
  position: absolute;
  bottom: -15px;
  right: 5px;
  width: auto;
  color: white;
  font-weight: bold;
  font-size: 100px;
  z-index: 2;
}

.poster-container {
  position: relative;
  width: 135%;
  height: auto;
  padding-bottom: 100%;
  overflow: hidden;
}

.movie-poster {
  position: absolute;
  top: 0;
  left: 0;
  width: auto;
  height: 100%;
  object-fit: cover;
  z-index: 1;
  cursor: pointer;
  transition: transform 0.3s ease;
}

.movie-reel {
  position: absolute;
  right: 0px;
  opacity: 0.8;
  width: auto;
  height: 100%;
  z-index: 0;
}

.movie-info {
  padding: 15px;
}

.movie-title {
  font-size: 16px;
  font-weight: bold;
  margin-bottom: 8px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.movie-rating {
  color: #666;
  font-size: 14px;
}

.star {
  color: gold;
  margin-right: 4px;
}

.slide-button {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: white;
  border: none;
  cursor: pointer;
  box-shadow: 0 2px 5px rgba(0,0,0,0.2);
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: center;
}

.slide-button:hover {
  background: #f0f0f0;
}

.slide-button.prev {
  left: 0;
}

.slide-button.next {
  right: 0;
}

.arrow {
  font-size: 20px;
  color: #333;
}
/* 로딩과 에러 상태를 위한 추가 스타일 */
.loading, .error {
  text-align: center;
  padding: 40px;
  font-size: 18px;
  color: #666;
}

.error {
  color: #e74c3c;
}
/* like button */
.like-button {
  position: absolute;
  background: none;
  border: none;
  color: white;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 5px 10px;
  transition: all 0.2s ease;
  margin: 15px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  z-index: 1;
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

.slider-wrapper {
  overflow-x: auto;
  scrollbar-width: none;
}

@media (max-width: 768px) {
  .boxoffice-container {
    padding: 20px 0;
  }

  .slider-container {
    padding: 0 16px;
  }

  .slide-button {
    display: none;
  }

  .movie-slider {
    gap: 12px;
    padding: 20px 0;
  }

  .movie-card {
    flex-basis: 220px;
    padding-right: 44px;
  }
}
</style>
