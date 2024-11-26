<template>
  <div class="reviews-section">
    <div v-if="isLoading" class="loading">
      로딩 중...
    </div>
    <div v-else-if="error" class="error-message">
      {{ error }}
    </div>
    <div v-else-if="userReviews.length === 0" class="empty-message">
      작성한 리뷰가 없습니다.
    </div>
    <div v-else class="reviews-list">
      <div v-for="review in userReviews" 
           :key="review.id" 
           class="review-item"
           @click="goToMovie(review.movie_id)"
      >
        <div class="movie-info">
          <img 
            :src="`https://image.tmdb.org/t/p/w500/${review.movie_poster}`" 
            :alt="review.movie_title"
            class="movie-thumbnail"
            @error="handleImageError"
          >
          <div class="movie-details">
            <h3 class="movie-title">{{ review.movie_title }}</h3>
            <div class="rating">
              ★ {{ review.rank }}
            </div>
          </div>
        </div>
        <div class="review-content">
          <p class="review-text">{{ review.content }}</p>
          <div class="review-footer">
            <span class="review-date">{{ formatDate(review.created_at) }}</span>
            <span class="comments-count">
              댓글 {{ review.comments?.length || 0 }}개
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
// script 부분은 동일하게 유지
import { ref, onMounted } from 'vue';
import { useReviewStore } from '@/stores/review';
import { useRouter } from 'vue-router';

const reviewStore = useReviewStore();
const router = useRouter();
const isLoading = ref(false);
const error = ref(null);

const { userReviews } = reviewStore;

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  });
};

const goToMovie = (movieId) => {
  router.push(`/movies/${movieId}`);
};

const handleImageError = (event) => {
  event.target.src = '/placeholder-movie.jpg';
};

const fetchUserReviews = async () => {
  isLoading.value = true;
  error.value = null;
  
  try {
    await reviewStore.getUserReviews();
  } catch (err) {
    console.error('Failed to fetch user reviews:', err);
    error.value = '리뷰를 불러오는데 실패했습니다.';
  } finally {
    isLoading.value = false;
  }
};

onMounted(() => {
  fetchUserReviews();
});
</script>

<style scoped>
.reviews-section {
  padding: 20px;
  height: calc(100vh - 700px); /* side-nav 높이에서 상단 여백(헤더, 플레이리스트 등) 제외 */
  overflow-y: auto;
  position: relative;
  box-sizing: border-box;
}

.reviews-title {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 20px;
  color: #fff;
  position: sticky;
  top: 0;
  background-color: #0f0f0f; /* 부모 컴포넌트의 배경색과 동일하게 설정 */
  padding: 10px 0;
  z-index: 1;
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

/* 스크롤바 스타일링 */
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

.review-content {
  color: #fff;
}

.review-text {
  line-height: 1.6;
  margin-bottom: 15px;
  word-break: break-all; /* 긴 텍스트 줄바꿈 */
}

.review-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #888;
  font-size: 14px;
}

.comments-count {
  color: #888;
}
</style>