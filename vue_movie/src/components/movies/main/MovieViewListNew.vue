<template>
  <div class="container">
    <div class="slider-container">
      <h2>장르별 개봉 예정 영화</h2>
      
      <div v-if="movieStore.isLoading" class="loading">
        <div class="loading-spinner"></div>
        영화 정보를 불러오는 중...
      </div>
      
      <div v-else-if="movieStore.error" class="error">
        {{ movieStore.error }}
      </div>
      
      <template v-else>
        <button class="slide-button prev" @click="slideLeft">
          <span class="arrow">❮</span>
        </button>

        <div class="slider-wrapper" ref="sliderWrapper">
          <div class="movie-slider">
            <div 
              v-for="(category, index) in categories" 
              :key="index"
              class="movie-card"
            >
              <!-- 좋아요 버튼 추가 -->
              <div class="like-button-container">
                <button 
                  @click.stop="toggleLike(category.playlistId)"
                  class="like-button"
                  :class="{
                    'liked': isPlaylistLiked(category.playlistId),
                    'like-effect': hasLikeEffect(category.playlistId)
                  }"
                  :title="authStore.isAuthenticated ? '' : '로그인이 필요합니다'"
                >
                  <span class="like-icon">♥</span>
                  <span class="like-count">{{ getLikeCount(category.playlistId) }}</span>
                </button>
              </div>

              <div 
                class="image-container"
                @click="openModal(category.key)"
              >
                <img 
                  v-if="getFirstMovie(category.key)?.poster"
                  :src="getFirstMovie(category.key).poster"
                  :alt="getFirstMovie(category.key).title"
                  class="card-image"
                  @error="handleImageError"
                >
                <div v-else class="no-poster">
                  <span>이미지 없음</span>
                </div>
              </div>
              
              <div class="card-info">
                <h2>{{ category.name }}</h2>
                <div v-if="getFirstMovie(category.key)" class="movie-details">
                  <p class="movie-title">{{ getFirstMovie(category.key).title }}</p>
                  <p class="release-date">
                    {{ formatDate(getFirstMovie(category.key).release_date) }}
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <button class="slide-button next" @click="slideRight">
          <span class="arrow">❯</span>
        </button>
      </template>
    </div>
    <MovieViewListNewModal
      v-if="showModal"
      :category="selectedCategory"
      @close="showModal = false"
    />
  </div>
</template>
<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useMovieStore } from '@/stores/movie'
import { useAuthStore } from '@/stores/auth'
import MovieViewListNewModal from './MovieViewListNewModal.vue';

const router = useRouter()
const movieStore = useMovieStore()
const authStore = useAuthStore()
const sliderWrapper = ref(null)
const showModal = ref(false)
const selectedCategory = ref('')

// 좋아요 관련 상태 추가
const playlistLikes = ref(new Map())
const likeEffects = ref(new Map())

const categories = [
{ key: 'comedy', name: '코미디', playlistId: 11 },
  { key: 'romance', name: '로맨스', playlistId: 12 },
  { key: 'action', name: '액션', playlistId: 13 },
  { key: 'documentary', name: '다큐멘터리', playlistId: 14 },
  { key: 'music', name: '음악', playlistId: 15 },
  { key: 'drama', name: '드라마', playlistId: 16 },
  { key: 'thriller', name: '스릴러/공포', playlistId: 17 },
  { key: 'fantasy', name: '판타지/SF', playlistId: 18 },
  { key: 'war', name: '전쟁/역사', playlistId: 19 },
  { key: 'animation', name: '애니메이션', playlistId: 20 }
]

const getFirstMovie = (category) => {
  switch(category) {
    case 'thriller':
      return movieStore.thrillerMovies[0] || null
    case 'fantasy':
      return movieStore.fantasyMovies[0] || null
    case 'war':
      return movieStore.warMovies[0] || null
    case 'animation':
      return movieStore.animationMovies[0] || null
    default:
      return movieStore.genreMovies[category]?.[0] || null
  }
}

const handleImageError = (event) => {
  event.target.style.display = 'none'
  event.target.parentElement.classList.add('no-poster')
  event.target.parentElement.innerHTML = '<span>이미지 없음</span>'
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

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

// 플레이 리스트 좋아요
// 좋아요 토글 함수
const toggleLike = async (playlistId) => {
  if (!authStore.isAuthenticated) {
    localStorage.setItem('redirectAfterLogin', router.currentRoute.value.fullPath)
    router.push('/accounts/login')
    return
  }

  try {
    const instance = authStore.createAxiosInstance()
    const response = await instance.post(`${movieStore.API_URL}/api/v1/playlists/${playlistId}/like/`, {}, {
      headers: {
        'X-CSRFToken': authStore.getCSRFToken(),
        'Authorization': `Token ${authStore.token}`
      }
    })
    
    const { is_liked, like_count } = response.data
    
    playlistLikes.value.set(playlistId, {
      isLiked: is_liked,
      count: like_count
    })

    showLikeEffect(playlistId)
  } catch (error) {
    console.error('좋아요 처리 중 오류:', error)
    if (error.response?.status === 401) {
      authStore.clearAuth()
      router.push('/accounts/login')
    }
  }
}

// 좋아요 효과 표시 함수
const showLikeEffect = (playlistId) => {
  likeEffects.value.set(playlistId, true)
  setTimeout(() => {
    likeEffects.value.delete(playlistId)
  }, 1000)
}

// 좋아요 상태 확인 함수들
const isPlaylistLiked = (playlistId) => {
  return playlistLikes.value.get(playlistId)?.isLiked || false
}

const getLikeCount = (playlistId) => {
  return playlistLikes.value.get(playlistId)?.count || 0
}

const hasLikeEffect = (playlistId) => {
  return likeEffects.value.has(playlistId)
}

// 좋아요 목록 가져오기
const fetchLikedPlaylists = async () => {
  if (!authStore.isAuthenticated) return
  
  try {
    const instance = authStore.createAxiosInstance()
    const response = await instance.get(`${movieStore.API_URL}/api/v1/playlists/liked/`)
    
    response.data.playlists.forEach(playlist => {
      playlistLikes.value.set(playlist.id, {
        isLiked: true,
        count: playlist.like_count || 0
      })
    })
  } catch (error) {
    console.error('좋아요 목록 로드 오류:', error)
    if (error.response?.status === 401) {
      authStore.clearAuth()
    }
  }
}

const openModal = (category) => {
  selectedCategory.value = category
  showModal.value = true
}

onMounted(async () => {
  try {
    const isAuthenticated = await authStore.checkAuth()
    
    await Promise.all([
      movieStore.fetchAllMovies(),
      isAuthenticated ? fetchLikedPlaylists() : Promise.resolve()
    ])
  } catch (error) {
    console.error('Failed to initialize:', error)
  }
})
</script>


<style scoped>
.loading {
  text-align: center;
  padding: 2rem;
  color: #666;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  margin: 0 auto 1rem;
  border: 3px solid #f3f3f3;
  border-top: 3px solid #3498db;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.error {
  text-align: center;
  padding: 2rem;
  color: #dc2626;
}

.container {
  padding: 20px;
  max-width: 100%;
  margin: 0 auto;
}

.slider-container {
  position: relative;
  padding: 0 40px;
}

.slider-wrapper {
  width: 100%;
  overflow-x: hidden;
  padding: 20px 0;
  scroll-behavior: smooth;
}

.movie-slider {
  display: flex;
  gap: 20px;
  width: fit-content;
}

.movie-card {
  flex: 0 0 300px;
  position: relative;
  border-radius: 10px;
  overflow: hidden;
  cursor: pointer;
  height: 400px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
  background-color: #1a1a1a;
}

.movie-card:hover {
  transform: translateY(-5px);
}

.image-container {
  width: 100%;
  height: 100%;
  background-color: #1a1a1a;
}

.card-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-poster {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #666;
  font-size: 1.2rem;
}

.card-info {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 20px;
  background: linear-gradient(transparent, rgba(0,0,0,0.9));
  color: white;
}

.movie-title {
  font-size: 1rem;
  margin: 0 0 4px 0;
  opacity: 0.9;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.release-date {
  font-size: 0.85rem;
  margin: 0;
  opacity: 0.7;
}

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
}

.prev {
  left: 0;
}

.next {
  right: 0;
}

.arrow {
  font-size: 1.5rem;
  color: #333;
}

/* 좋아요 버튼 스타일 추가 */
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
</style>