<template>
  <main class="movie-detail">
    <div v-if="error" class="loading-state" role="alert">
      <p>{{ error }}</p>
      <button class="review-button" @click="load">다시 시도</button>
    </div>
    <div v-else-if="!movie" class="loading-state">
      <div class="loader"></div>
      <p>영화 정보를 불러오는 중...</p>
    </div>

    <template v-else>
      <div class="hero-section">
        <div
          v-if="movie.stills[0]"
          class="hero-background"
          :style="{ backgroundImage: `url(${movie.stills[0]})` }"
        >
          <div class="overlay"></div>
        </div>

        <div class="hero-content">
          <div class="movie-intro">
            <img v-if="movie.poster" :src="movie.poster" :alt="movie.title" class="movie-poster">
            <div class="movie-info">
              <h1>{{ movie.title }}</h1>
              <div class="movie-meta">
                <span v-if="movie.release_date">{{ formatDate(movie.release_date) }}</span>
                <span v-if="movie.runtime">{{ movie.runtime }}분</span>
                <span class="rating">⭐ {{ movie.vote_average }}</span>
              </div>
              <div class="genre-list">
                <span v-for="genre in movie.genres" :key="genre" class="genre-tag">{{ genre }}</span>
              </div>
              <button
                class="movie-like"
                :class="{ liked: isLiked(movie.id) }"
                :aria-pressed="isLiked(movie.id)"
                :disabled="pendingId === movie.id"
                @click="toggleLike(movie.id)"
              >
                {{ isLiked(movie.id) ? '♥' : '♡' }} 좋아요
              </button>
            </div>
          </div>
        </div>
      </div>

      <div class="content-container">
        <section class="overview-section">
          <h2>줄거리</h2>
          <p>{{ movie.overview || '등록된 줄거리가 없습니다.' }}</p>
        </section>

        <MovieDetailViewAi :key="movie.id" :movie-id="movie.id" />

        <section class="review-section">
          <div class="review-header">
            <h2>리뷰</h2>
            <button v-if="!myReview || isWriting" class="review-button" @click="toggleForm">
              {{ isWriting ? '취소' : '리뷰 작성하기' }}
            </button>
          </div>
          <MovieDetailViewReview
            v-if="isWriting"
            :key="editing?.id"
            :review="editing"
            @done="isWriting = false"
          />

          <div class="reply-section">
            <div v-for="review in reviewStore.reviews" :key="review.id" class="reply-item">
              <RouterLink
                class="reply-avatar"
                :to="{ name: 'ProfileView', params: { id: review.user } }"
                :aria-label="`${review.username} 프로필`"
              >
                {{ review.username[0] }}
              </RouterLink>
              <div class="reply-content">
                <div class="review-header">
                  <div class="review-user-date">
                    <RouterLink
                      class="review-username"
                      :to="{ name: 'ProfileView', params: { id: review.user } }"
                    >
                      {{ review.username }}
                    </RouterLink>
                    <span class="review-date">{{ formatDate(review.created_at) }}</span>
                  </div>
                  <span class="review-rating">⭐ {{ review.rank }}</span>
                </div>
                <p class="review-text">{{ review.content }}</p>
                <div v-if="review.user === account.user?.id" class="reply-actions">
                  <button class="reply-button" @click="edit(review)">수정</button>
                  <button class="reply-button" @click="remove(review.id)">삭제</button>
                </div>
                <MovieDetailViewComment :review="review" />
              </div>
            </div>

            <p v-if="reviewError" class="no-reviews" role="alert">{{ reviewError }}</p>
            <p v-else-if="!reviewStore.reviews.length" class="no-reviews">첫 리뷰를 작성해보세요.</p>
          </div>
        </section>

        <section v-if="movie.cast.length" class="cast-section">
          <h2>출연진</h2>
          <div class="cast-grid">
            <div v-for="actor in movie.cast" :key="actor.name" class="cast-card">
              <img v-if="actor.profile" :src="actor.profile" :alt="actor.name" loading="lazy">
              <div class="cast-info">
                <h3>{{ actor.name }}</h3>
                <p>{{ actor.character }}</p>
              </div>
            </div>
          </div>
        </section>

        <section v-if="movie.stills.length" class="stills-section">
          <h2>스틸컷</h2>
          <div class="stills-grid">
            <img
              v-for="(still, index) in movie.stills"
              :key="still"
              :src="still"
              :alt="`${movie.title} 스틸컷 ${index + 1}`"
              loading="lazy"
            >
          </div>
        </section>
      </div>
    </template>
  </main>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute } from 'vue-router'

import { api, errorMessage } from '@/api/client'
import MovieDetailViewAi from '@/components/movies/detail/MovieDetailViewAi.vue'
import MovieDetailViewComment from '@/components/movies/detail/MovieDetailViewComment.vue'
import MovieDetailViewReview from '@/components/movies/detail/MovieDetailViewReview.vue'
import { useLike } from '@/composables/useLike'
import { useLogin } from '@/composables/useLogin'
import { useAccountStore } from '@/stores/account'
import { useReviewStore } from '@/stores/review'
import { formatDate } from '@/utils'

const route = useRoute()
const account = useAccountStore()
const reviewStore = useReviewStore()
const { requireLogin } = useLogin()
const { isLiked, toggleLike, pendingId } = useLike('movies')

const movie = ref(null)
const error = ref('')
const reviewError = ref('')
const isWriting = ref(false)
const editing = ref(null)
const myReview = computed(() => reviewStore.reviews.find((review) => review.user === account.user?.id))

async function load() {
  const { id } = route.params
  movie.value = null
  error.value = reviewError.value = ''
  isWriting.value = false
  reviewStore.load(id).catch((failure) => (reviewError.value = errorMessage(failure, '리뷰를 불러오지 못했습니다.')))
  try {
    const { data } = await api.get(`movies/${id}/`)
    if (id === route.params.id) movie.value = data
  } catch (failure) {
    if (id === route.params.id) error.value = errorMessage(failure, '영화 정보를 불러오지 못했습니다.')
  }
}

function toggleForm() {
  if (!requireLogin()) return
  editing.value = null
  isWriting.value = !isWriting.value
}

function edit(review) {
  editing.value = review
  isWriting.value = true
}

async function remove(id) {
  if (!confirm('리뷰를 삭제할까요?')) return
  try {
    await reviewStore.removeReview(id)
    isWriting.value = false
  } catch (failure) {
    reviewError.value = errorMessage(failure)
  }
}

// 다른 화면으로 나갈 때는 id가 없어지므로 무시한다.
watch(() => route.name === 'MovieDetail' && route.params.id, (id) => id && load(), { immediate: true })
</script>

<style scoped>
.movie-detail {
  background-color: #121212;
  color: white;
  min-height: 100vh;
}

.hero-section {
  position: relative;
  height: 70vh;
  width: 100%;
}

.hero-background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-size: cover;
  background-position: center;
}

.overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.5);
}

.hero-content {
  position: relative;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  height: 100%;
  display: flex;
  align-items: flex-end;
  padding-bottom: 48px;
}

.movie-intro {
  display: flex;
  gap: 32px;
  align-items: flex-end;
}

.movie-poster {
  width: 256px;
  border-radius: 8px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.movie-info {
  margin-bottom: 16px;
}

.movie-info h1 {
  font-size: 2.5rem;
  font-weight: bold;
  margin-bottom: 8px;
}

.movie-meta {
  display: flex;
  gap: 16px;
  color: #aaa;
  margin-bottom: 16px;
}

.genre-list {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.genre-tag {
  background-color: #333;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 0.875rem;
}

.content-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 48px 20px;
}

.overview-section{
  margin: 0 50px 48px 50px;
}

.cast-section,
.stills-section {
  margin-bottom: 48px;
}

h2 {
  font-size: 1.5rem;
  font-weight: bold;
  margin-bottom: 24px;
}

h3{
  margin-bottom: 30px;
}

.overview-section p {
  color: #aaa;
  line-height: 1.6;
}

.cast-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 20px;
}

.cast-card {
  background-color: #1a1a1a;
  border-radius: 8px;
  overflow: hidden;
}

.cast-card img {
  width: 100%;
  height: 250px;
  object-fit: cover;
}

.cast-info {
  padding: 16px;
}

.cast-info h3 {
  font-weight: bold;
  margin-bottom: 4px;
}

.cast-info p {
  color: #aaa;
  font-size: 0.875rem;
}

.stills-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 20px;
}

.stills-grid img {
  width: 100%;
  border-radius: 8px;
}

@media (max-width: 768px) {
  .movie-intro {
    flex-direction: column;
    align-items: flex-start;
    gap: 20px;
  }

  .movie-poster {
    width: 200px;
  }

  .movie-info h1 {
    font-size: 2rem;
  }

  .cast-grid {
    grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  }

  .stills-grid {
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  }
}

@media (max-width: 480px) {
  .hero-section {
    height: auto;
    min-height: 100vh;
  }

  .hero-content {
    padding-top: 48px;
  }

  .movie-meta {
    flex-direction: column;
    gap: 8px;
  }
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100vh;
  color: #fff;
}

.loader {
  border: 4px solid #f3f3f3;
  border-top: 4px solid #3498db;
  border-radius: 50%;
  width: 40px;
  height: 40px;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* 모달 스타일 */
.review-section {
  margin: 0 48px;
}
div.review-section{
  margin: 0;
}

.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.review-button {
  padding: 8px 16px;
  background: #333;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.review-button:hover {
  background: #444;
}

.reply-section {
  display: flex;
  flex-direction: column;
  gap: 24px;
  margin: 0 0 0 40px;
}

.reply-item {
  display: flex;
  gap: 12px;
}

.reply-avatar {
  width: 36px;
  height: 36px;
  background: #2a2a2a;
  border-radius: 4px;
  flex-shrink: 0;
}

.reply-content {
  flex: 1;
  font-size: 13px;
}

.reply-content p {
  color: #999;
  margin: 0 0 4px 0;
  line-height: 1.4;
}

.reply-actions {
  display: flex;
  margin-top: 4px;
}

.reply-button {
  background: none;
  border: none;
  color: #666;
  font-size: 12px;
  padding: 0;
  cursor: pointer;
}

/* Remove outline from all buttons */
button {
  outline: none;
}

.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.review-username {
  font-weight: 500;
  color: #aaa;
  font-size: 14px;
}

.review-date {
  color: #666;
  font-size: 12px;
  margin-left: 8px;
}

.review-text {
  margin: 8px 0;
  color: #ccc;
  line-height: 1.5;
}

.review-rating {
  display: flex;
  align-items: center;
  gap: 4px;
  color: #ffd700;
}

.review-rating span:first-child {
  font-size: 18px;
}

.review-button {
  padding: 8px 16px;
  background: #333;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.2s;
}

.review-button:hover {
  background: #444;
}

.reply-actions {
  margin-top: 8px;
  display: flex;
  gap: 8px;
}

.reply-button {
  background: none;
  border: none;
  color: #666;
  font-size: 12px;
  cursor: pointer;
  padding: 4px 8px;
}

.reply-button:hover {
  color: #999;
}

.no-reviews {
  text-align: center;
  padding: 20px;
  color: #666;
  background: #1a1a1a;
  border-radius: 4px;
  margin-top: 16px;
}

.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.review-username {
  font-weight: 500;
  color: #aaa;
  font-size: 14px;
}

.review-date {
  color: #666;
  font-size: 12px;
  margin-left: 8px;
}

.review-text {
  margin: 8px 0;
  color: #ccc;
  line-height: 1.5;
}

.review-rating {
  color: #ffd700;
  display: flex;
  align-items: center;
  gap: 4px;
}

.review-username {
  transition: color 0.2s ease;
}

.review-username:hover {
  color: #fff;
}

.reply-avatar {
  transition: opacity 0.2s ease;
}

.reply-avatar:hover {
  opacity: 0.8;
}

.movie-like {
  margin-top: 16px;
  padding: 8px 18px;
  border: 1px solid #888;
  border-radius: 20px;
  background: rgba(0, 0, 0, 0.3);
  color: white;
  cursor: pointer;
}

.movie-like.liked {
  border-color: #ff4081;
  color: #ff4081;
}

.reply-avatar {
  display: grid;
  place-items: center;
  color: #aaa;
}

.review-text {
  overflow-wrap: anywhere;
}

@media (max-width: 768px) {
  .content-container {
    padding: 32px 20px;
  }

  .overview-section,
  .review-section,
  .reply-section {
    margin-left: 0;
    margin-right: 0;
  }
}

@media (max-width: 480px) {
  .hero-section {
    min-height: 0;
  }

  .movie-meta {
    flex-direction: row;
    flex-wrap: wrap;
  }
}
</style>
