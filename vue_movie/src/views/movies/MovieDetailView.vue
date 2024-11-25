<template>
  <div class="movie-detail">
    <!-- Loading State -->
    <div v-if="store.isLoading" class="loading-state">
      <div class="loader"></div>
      <p>영화 정보를 불러오는 중...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="store.error" class="error-state">
      <p>{{ store.error }}</p>
      <button @click="retryLoading">다시 시도</button>
    </div>

    <!-- Content -->
    <template v-else>
      <!-- Hero Section -->
      <div class="hero-section">
        <div 
          v-if="movie.stills && movie.stills[0]" 
          class="hero-background"
          :style="`background-image: url(${movie.stills[0]})`"
        >
          <div class="overlay"></div>
        </div>
        
        <div class="hero-content">
          <div class="movie-intro">
            <img 
              v-if="movie.poster" 
              :src="movie.poster" 
              :alt="movie.title"
              class="movie-poster"
            >
            <div class="movie-info">
              <h1>{{ movie.title }}</h1>
              <div class="movie-meta">
                <span>{{ formatDate(movie.release_date) }}</span>
                <span>{{ movie.runtime }}분</span>
                <span class="rating">⭐ {{ movie.vote_average }}</span>
              </div>
              <div class="genre-list">
                <span 
                  v-for="genre in movie.genres" 
                  :key="genre"
                  class="genre-tag"
                >
                  {{ genre }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Content Section -->
      <div class="content-container">
        <!-- Overview -->
        <section class="overview-section">
          <h2>줄거리</h2>
          <p>{{ movie.overview }}</p>
        </section>
        <section class="review-section">
        <div class="review-header">
          <h2>리뷰</h2>
          <button @click="toggleReviewModal" class="review-button">
            {{ showReviewModal ? '취소' : '리뷰 작성하기' }}
          </button>
        </div>

        <!-- 리뷰 작성/수정 컴포넌트 -->
        <MovieDetailViewReview
          v-if="showReviewModal"
          v-model="showReviewModal"
          :movie-id="route.params.id"
          :edit-review="editingReview"
          @submit="handleReviewSubmit"
        />
        <div>
          <h3>리뷰 및 댓글</h3>
        </div>
        <!-- 리뷰 목록 -->
        <div class="reply-section">
          <div v-for="review in reviewStore.reviews" :key="review.id" class="reply-item">
            <div class="reply-avatar"></div>
            <div class="reply-content">
              <p>{{ review.content }}</p>
              <div class="reply-actions">
                <button @click="editReview(review)" class="reply-button">
                  수정
                </button>
                <button @click="deleteReview(review.id, route.params.id)" class="reply-button">
                  삭제
                </button>
              </div>
            </div>
            <button class="like-button">
              <span>♡</span>
              <span>{{ review.rating }}</span>
            </button>
          </div>
        </div>
      </section>

        <!-- Cast -->
        <section v-if="movie.cast && movie.cast.length" class="cast-section">
          <h2>출연진</h2>
          <div class="cast-grid">
            <div 
              v-for="actor in movie.cast" 
              :key="actor.name"
              class="cast-card"
            >
              <img 
                v-if="actor.profile_path" 
                :src="actor.profile_path" 
                :alt="actor.name"
              >
              <div class="cast-info">
                <h3>{{ actor.name }}</h3>
                <p>{{ actor.character }}</p>
              </div>
            </div>
          </div>
        </section>

        <!-- Stills -->
        <section v-if="movie.stills && movie.stills.length" class="stills-section">
          <h2>스틸컷</h2>
          <div class="stills-grid">
            <img 
              v-for="(still, index) in movie.stills" 
              :key="index"
              :src="still"
              :alt="`${movie.title} 스틸컷 ${index + 1}`"
            >
          </div>
        </section>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useMovieStore } from '@/stores/movie'
import MovieDetailViewReview from '@/components/movies/detail/MovieDetailViewReview.vue';
import { useReviewStore } from '@/stores/review';

const route = useRoute()
const store = useMovieStore()
const reviewStore = useReviewStore()
const movie = computed(() => store.movieDetail)
const showReviewModal = ref(false)
const editingReview = ref(null)

// 리뷰 모달 토글
const toggleReviewModal = () => {
  showReviewModal.value = !showReviewModal.value
  if (!showReviewModal.value) {
    editingReview.value = null
  }
}

// 리뷰 수정 시작
const editReview = (review) => {
  editingReview.value = review
  showReviewModal.value = true
}

const deleteReview = (reviewId, movieId) => {
  if (confirm('정말 삭제하시겠습니까?')) {
    reviewStore.deleteReview(reviewId, movieId)
  }
}

// 리뷰 제출 완료 처리
const handleReviewSubmit = () => {
  showReviewModal.value = false
  editingReview.value = null
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

const retryLoading = () => {
  store.fetchMovieDetail(route.params.id)
}

onMounted(async () => {
  // 영화 상세 정보 가져오기
  store.fetchMovieDetail(route.params.id)
  // 리뷰 목록 가져오기
  reviewStore.getReviews(route.params.id)
})
onBeforeUnmount(() => {
  store.resetMovieDetail()
})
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

.review-preview {
  display: flex;
  align-items: center;
  gap: 24px;
}

.review-stats {
  display: flex;
  align-items: center;
  gap: 16px;
}

.average-rating {
  font-size: 1.5rem;
  font-weight: bold;
}

.review-count {
  color: #aaa;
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

.like-button {
  display: flex;
  align-items: center;
  gap: 4px;
  background: none;
  border: none;
  color: #666;
  font-size: 12px;
  cursor: pointer;
  padding: 0;
  margin-left: auto;
}

.like-button span:first-child {
  font-size: 14px;
}

/* Remove outline from all buttons */
button {
  outline: none;
}

</style>