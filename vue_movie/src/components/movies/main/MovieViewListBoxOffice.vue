<template>
  <div class="boxoffice-container">
    
    <!-- 로딩 상태 -->
    <div v-if="movieStore.isLoading" class="loading">
      로딩중...
    </div>
    
    <!-- 에러 상태 -->
    <div v-else-if="movieStore.error" class="error">
      {{ movieStore.error }}
    </div>
    
    <!-- 박스오피스 슬라이더 -->
    <div v-else class="slider-container">
      <h2 class="title">박스오피스 인기 영화</h2>
      <button class="slide-button prev" @click="slideLeft">
        <span class="arrow">❮</span>
      </button>

      <div class="slider-wrapper" ref="sliderWrapper">
        <div class="movie-slider">
          <div 
            v-for="movie in movieStore.boxOfficeMovies"
            :key="movie.id"
            class="movie-card"
            @click="goToDetail(movie.movie_id)"
          >
            <div class="rank-badge">{{ movie.rank }}</div>
            <div class="poster-container">
              <img 
                :src="movie.poster" 
                :alt="movie.title"
                class="movie-poster"
                @click="goToDetail(movie.movie_id)"
              >
              <button 
                @click.stop="handleLikeClick(movie.movie_id)"
                class="like-button"
                :class="{ 'liked': isLiked(movie.movie_id) }"
                :disabled="isLikeLoading"
              >
                <span v-if="isLiked(movie.movie_id)">♥</span>
                <span v-else>♡</span>
              </button>
              <img class="movie-reel" src="@/assets/film.png" alt="">
            </div>
          </div>
        </div>
      </div>

      <button class="slide-button next" @click="slideRight">
        <span class="arrow">❯</span>
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useMovieStore } from '@/stores/movie'
import { useAccountStore } from '@/stores/account';

const router = useRouter()
const movieStore = useMovieStore()
const sliderWrapper = ref(null)
const accountStore  = useAccountStore()
const isLikeLoading = ref(false)  // 좋아요 로딩 상태 추가

// 슬라이드 컨트롤
const slideLeft = () => {
  if (sliderWrapper.value) {
    sliderWrapper.value.scrollBy({
      left: -320,
      behavior: 'smooth'
    })
  }
}

const slideRight = () => {
  if (sliderWrapper.value) {
    sliderWrapper.value.scrollBy({
      left: 320,
      behavior: 'smooth'
    })
  }
}

// 좋아요 기능
const handleLikeClick = async (movieId) => {
  try {
    if (!accountStore.isLogin) {
      router.push('/login')
      return
    }
    
    isLikeLoading.value = true
    await movieStore.toggleMovieLike(movieId)
  } catch (error) {
    console.error('좋아요 처리 중 오류:', error)
  } finally {
    isLikeLoading.value = false
  }
}

const isLiked = (movieId) => {
  try {
    return movieStore.isMovieLiked(movieId)
  } catch (error) {
    console.error('좋아요 상태 확인 중 오류:', error)
    return false
  }
}

// 영화 상세 페이지로 이동
const goToDetail = (movieId) => {
  router.push(`/movies/${movieId}`)
}

onMounted(async () => {
  try {
    if (accountStore.isLogin) {
      await movieStore.initializeLikedMovies()
    } else {
      movieStore.resetLikedMovies()
    }
    await movieStore.fetchBoxOffice()
  } catch (error) {
    console.error('데이터 로드 중 오류:', error)
  }
})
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
</style>