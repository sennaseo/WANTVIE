<template>
  <div class="reviews-section">
    <p v-if="error" class="error-message" role="alert">{{ error }}</p>
    <p v-else-if="!reviews" class="loading">불러오는 중...</p>
    <p v-else-if="!reviews.length" class="empty-message">작성한 리뷰가 없습니다.</p>
    <div v-else class="reviews-list">
      <RouterLink
        v-for="review in reviews"
        :key="review.id"
        class="review-item"
        :to="{ name: 'MovieDetail', params: { id: review.movie.id } }"
      >
        <div class="movie-info">
          <img :src="review.movie.poster" alt="" class="movie-thumbnail" loading="lazy">
          <div class="movie-details">
            <h3 class="movie-title">{{ review.movie.title }}</h3>
            <div class="rating">★ {{ review.rank }}</div>
          </div>
        </div>
        <p class="review-text">{{ review.content }}</p>
        <div class="review-footer">
          <span>{{ formatDate(review.created_at) }}</span>
          <span>댓글 {{ review.comments.length }}개</span>
        </div>
      </RouterLink>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

import { api, errorMessage } from '@/api/client'
import { formatDate } from '@/utils'

const reviews = ref(null)
const error = ref('')

api
  .get('user/reviews_comments/')
  .then(({ data }) => (reviews.value = data.reviews))
  .catch((failure) => (error.value = errorMessage(failure, '리뷰를 불러오지 못했습니다.')))
</script>

<style scoped>
.reviews-section {
  padding: 20px;
  height: calc(100vh - 650px);
  overflow-y: auto;
  position: relative;
  box-sizing: border-box;
}

.loading,
.error-message,
.empty-message {
  text-align: center;
  padding: 20px;
  color: #888;
}

.error-message {
  color: #ff4444;
}

.reviews-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
  padding-bottom: 20px;
}

.reviews-section::-webkit-scrollbar {
  width: 8px;
}

.reviews-section::-webkit-scrollbar-track {
  background: #1a1a1a;
  border-radius: 4px;
}

.reviews-section::-webkit-scrollbar-thumb {
  background: #888;
  border-radius: 4px;
}

.reviews-section::-webkit-scrollbar-thumb:hover {
  background: #555;
}

.review-item {
  background: #1a1a1a;
  border-radius: 8px;
  padding: 20px;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.review-item:hover {
  background: #222;
}

.movie-info {
  display: flex;
  gap: 15px;
  margin-bottom: 15px;
}

.movie-thumbnail {
  width: 60px;
  height: 90px;
  object-fit: cover;
  background: #333;
  border-radius: 4px;
}

.movie-details {
  display: flex;
  flex-direction: column;
  justify-content: center;
  flex: 1;
}

.movie-title {
  font-size: 18px;
  color: #fff;
  margin-bottom: 8px;
}

.rating {
  color: #ffd700;
  font-size: 16px;
}

.review-text {
  line-height: 1.6;
  margin-bottom: 15px;
  word-break: break-all;
}

.review-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #888;
  font-size: 14px;
}

.reviews-section {
  height: auto;
  max-height: 600px;
  padding: 0;
}
</style>
