<template>
  <section class="other-playlists-section">
    <h2 class="section-title">다른 플레이 리스트</h2>

    <div class="slider-container">
      <button class="slide-button prev" aria-label="이전" @click="slide(-1)">
        <span class="arrow">❮</span>
      </button>

      <div ref="slider" class="slider-wrapper">
        <div class="playlists-slider">
          <article v-for="card in cards" :id="`section-${card.id}`" :key="card.id" class="playlist-card">
            <div class="main-content">
              <div class="thumbnail">
                <img v-if="card.list.movies[0]" :src="card.list.movies[0].poster" alt="" loading="lazy">
              </div>
              <div class="title-flex">
                <div class="title-info">
                  <h3>{{ card.title }}</h3>
                  <p v-if="card.like" class="likes">
                    좋아요 {{ card.like.likeCount(card.likeId, card.list.data.like_count) }} 개
                  </p>
                </div>
              </div>
            </div>
            <p class="description">{{ card.description }}</p>

            <ListState :list="card.list" @retry="catalog.load(card.url)" />
            <div class="sub-playlist">
              <RouterLink
                v-for="movie in card.list.movies.slice(0, 4)"
                :key="movie.id"
                class="sub-item"
                :to="{ name: 'MovieDetail', params: { id: movie.id } }"
              >
                <div class="sub-thumbnail">
                  <img :src="movie.poster" alt="" loading="lazy">
                </div>
                <div class="sub-info">
                  <p class="sub-title">{{ movie.title }}</p>
                  <div class="sub-details">
                    <span v-if="movie.runtime" class="runtime">{{ movie.runtime }}분</span>
                    <span class="rating">★ {{ movie.vote_average }}</span>
                  </div>
                </div>
              </RouterLink>
            </div>

            <div class="controls">
              <button
                class="play-btn"
                :aria-label="`${card.title} 재생`"
                :disabled="!card.list.movies.length"
                @click="playing = card.list.movies"
              >
                ▶
              </button>
              <button
                v-if="card.like"
                class="like-btn"
                :class="{ liked: card.like.isLiked(card.likeId) }"
                :aria-pressed="card.like.isLiked(card.likeId)"
                :aria-label="`${card.title} 좋아요`"
                @click="card.like.toggleLike(card.likeId)"
              >
                {{ card.like.isLiked(card.likeId) ? '♥' : '♡' }}
              </button>
            </div>
          </article>
        </div>
      </div>

      <button class="slide-button next" aria-label="다음" @click="slide(1)">
        <span class="arrow">❯</span>
      </button>
    </div>
    <MovieViewListWeatherModal v-if="playing" :movies="playing" @close="playing = null" />
  </section>
</template>

<script setup>
import { computed, ref } from 'vue'

import ListState from '@/components/ListState.vue'
import { useLike } from '@/composables/useLike'
import { useSlider } from '@/composables/useSlider'
import { useCatalogStore } from '@/stores/catalog'
import MovieViewListWeatherModal from './MovieViewListWeatherModal.vue'

const catalog = useCatalogStore()
const { slider, slide } = useSlider()
const playlistLike = useLike('playlists')
const playing = ref(null)

const short = catalog.load('short/')
const actor = catalog.load('random_actor_movies/')
const newMovies = catalog.load('new_movies/')
const genre = catalog.load('random_genre_movies/')

const cards = computed(() => [
  {
    id: 'short',
    url: 'short/',
    title: '점심시간 플레이 리스트',
    description: '짧은 휴식시간에 보기 좋은 30분 이내의 짧은 영화 모음',
    list: short,
    like: short.data && playlistLike,
    likeId: short.data?.playlist_id,
  },
  {
    id: 'actor',
    url: 'random_actor_movies/',
    title: `${actor.data?.actor.name ?? '배우'} 플레이 리스트`,
    description: '배우의 다양한 출연작을 만나보세요',
    list: actor,
  },
  {
    id: 'new',
    url: 'new_movies/',
    title: '신작 플레이 리스트',
    description: '최근 개봉한 영화 모음',
    list: newMovies,
    like: newMovies.data && playlistLike,
    likeId: newMovies.data?.playlist_id,
  },
  {
    id: 'genre',
    url: 'random_genre_movies/',
    title: `${genre.data?.genre.name ?? '장르'} 플레이 리스트`,
    description: '선택된 장르의 인기 영화들',
    list: genre,
  },
])
</script>

<style scoped>
.other-playlists-section {
  padding: 20px;
}

.section-title {
  font-size: 20px;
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

.playlists-slider {
  display: flex;
  gap: 20px;
  padding: 20px 0;
}

.playlist-card {
  flex: 0 0 500px; /* 카드 너비 고정 */
  background: #3e3e3e;
  border-radius: 12px;
  padding: 20px;
  color: white;
}

/* 슬라이드 버튼 */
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
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: center;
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

.main-content {
  margin-bottom: 20px;
  display: flex;
}

.thumbnail {
  width: 50%;
  height: 200px;
  border-radius: 8px;
  overflow: hidden;
  background: #2e2e2e;
  margin: 15px;
}

.thumbnail img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.title-flex{
  display: flex;
  justify-content: center;
  align-items: center;
}

.title-info h3 {
  font-size: 18px;
}

.title-des{
  display: flex;
  align-items: center;
  justify-content: center;
}

.likes {
  color: #a0a0a0;
  font-size: 14px;
}

.description {
  color: #d0d0d0;
  font-size: 14px;
  margin: 5px 15px;
}

.sub-playlist {
  margin-bottom: 20px;
}

.sub-item {
  display: flex;
  align-items: center;
  padding: 5px 15px;
}

.sub-thumbnail {
  width: 50px;
  height: 50px;
  border-radius: 4px;
  overflow: hidden;
  background: #2e2e2e;
  margin-right: 12px;
  object-fit: cover;
}

.sub-thumbnail img{
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.sub-info {
  flex: 1;
}

.sub-title {
  font-size: 14px;
  margin-bottom: 2px;
}

.sub-likes {
  font-size: 12px;
  color: #a0a0a0;
}

.more-btn {
  background: none;
  border: none;
  color: white;
  padding: 0 8px;
  cursor: pointer;
}

.controls {
  display: flex;
  gap: 12px;
}

.play-btn,
.like-btn {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.play-btn {
  background: white;
  color: black;
}

.like-btn {
  background: none;
  color: white;
}

.sub-details {
  display: flex;
  gap: 10px;
  font-size: 12px;
  color: #888;
}

.runtime {
  background: rgba(255, 255, 255, 0.1);
  padding: 2px 6px;
  border-radius: 4px;
}

.rating {
  color: gold;
}

hr{
  background: #5c5c5c;
  height: 1px;
  border: 0;
}

.slider-wrapper {
  overflow-x: auto;
  scrollbar-width: none;
}

.sub-item {
  border-top: 1px solid #5c5c5c;
  border-radius: 4px;
}

.sub-item:hover {
  background: rgba(255, 255, 255, 0.06);
}

.sub-title {
  margin-top: 6px;
}

.sub-details {
  padding-bottom: 6px;
  align-items: center;
}

.play-btn:disabled {
  opacity: 0.4;
  cursor: default;
}

.like-btn {
  font-size: 20px;
}

.like-btn.liked {
  color: #ff4081;
}

@media (max-width: 768px) {
  .other-playlists-section {
    padding: 20px 16px;
  }

  .slider-container {
    padding: 0;
  }

  .slide-button {
    display: none;
  }

  .playlist-card {
    flex-basis: min(320px, 82vw);
    padding: 12px;
  }

  .thumbnail {
    height: 140px;
  }
}
</style>
