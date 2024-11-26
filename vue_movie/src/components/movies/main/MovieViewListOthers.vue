<template>
  <div class="other-playlists-section">
    <h2 class="section-title">다른 플레이 리스트</h2>
    
    <div class="slider-container">
      <button class="slide-button prev" @click="slideLeft">
        <span class="arrow">❮</span>
      </button>

      <div class="slider-wrapper" ref="sliderWrapper">
        <div class="playlists-slider">
          <div class="playlist-card">
            <!-- 메인 이미지 및 제목 -->
            <div class="main-content">
              <div class="thumbnail">
                <img 
                  v-if="movieStore.shortMovies[0]?.poster"
                  :src="movieStore.shortMovies[0].poster"
                  :alt="movieStore.shortMovies[0].title"
                >
              </div>
              <div class="title-flex">
                <div class="title-info">
                <h3>점심시간 플레이 리스트</h3>
                <p class="likes">좋아요 5 개</p>
              </div>
              </div>

            </div>
            <p class="description">짧은 휴식시간에 보기 좋은 30분 이내의 짧은 영화 모음</p>

            <!-- 서브 리스트 -->
            <div class="sub-playlist">
              <div 
                v-for="(movie, index) in movieStore.shortMovies.slice(0, 4)" 
                :key="movie.id"
                class="sub-item"
                @click="goToDetail(movie.id)"
              >
                <div class="sub-thumbnail">
                  <img 
                    :src="movie.poster || '/default-movie.jpg'" 
                    :alt="movie.title"
                  >
                </div>
                <div class="sub-info">
                  <p class="sub-title">{{ movie.title }}</p>
                  <div class="sub-details">
                    <span class="runtime">{{ movie.runtime }}분</span>
                    <span class="rating">★ {{ movie.vote_average }}</span>
                  </div>
                </div>
                <button class="more-btn">⋮</button>
              </div>
              <hr>
            </div>


            <!-- 컨트롤 버튼 -->
            <div class="controls">
              <button class="play-btn">▶</button>
              <button class="like-btn">♡</button>
            </div>
          </div>

          <div class="playlist-card">
            <!-- 메인 이미지 및 제목 -->
            <div class="main-content">
              <div class="thumbnail">
                <img 
                v-if="movieStore.randomActorData?.movies?.[0]?.poster_url"
                  :src="movieStore.randomActorData.movies[0].poster_url"
                  :alt="movieStore.randomActorData?.actor?.name"
                >
              </div>
              <div class="title-flex">
                <div class="title-info">
                  <h3>{{movieStore.randomActorData?.actor?.name}} 플레이 리스트</h3>
                  <p class="likes">좋아요 5 개</p>  
                </div>
              </div>
            </div>
            <p class="description">{{movieStore.randomActorData?.actor?.name}} 배우의 다양한 출연작을 만나보세요</p>

            <!-- 서브 리스트 -->
            <div class="sub-playlist">
              <div 
                v-for="(movie, index) in movieStore.randomActorData.movies.slice(0, 4)" 
                :key="movie.movie_id"
                class="sub-item"
                @click="goToDetail(movie.movie_id)"
              >
                <div class="sub-thumbnail">
                  <img 
                    :src="movie.poster_url || '/default-movie.jpg'" 
                    :alt="movie.title"
                  >
                </div>
                <div class="sub-info">
                  <p class="sub-title">{{ movie.title }}</p>
                  <div class="sub-details">
                    <span class="runtime">{{ movie.runtime }}분</span>
                    <span class="rating">★ {{ movie.vote_average }}</span>
                  </div>
                </div>
                <button class="more-btn">⋮</button>
                <hr>
              </div>
              <hr>
            </div>


            <!-- 컨트롤 버튼 -->
            <div class="controls">
              <button class="play-btn">▶</button>
              <button class="like-btn">♡</button>
            </div>
          </div>

          <div class="playlist-card">
            <!-- 메인 이미지 및 제목 -->
            <div class="main-content">
              <div class="thumbnail">
                <img 
                  v-if="movieStore.newMovies?.[0]?.poster"
                  :src="movieStore.newMovies[0].poster"
                  :alt="movieStore.newMovies[0].title"
                >
              </div>
              <div class="title-flex">
                <div class="title-info">
                  <h3>신작 플레이 리스트</h3>
                  <p class="likes">좋아요 5 개</p>  
                </div>
              </div>
            </div>
            <p class="description">짧은 휴식시간에 보기 좋은 30분 이내의 짧은 영화 모음</p>

            <!-- 서브 리스트 -->
            <div class="sub-playlist">
              <div 
                v-for="(movie, index) in movieStore.newMovies.slice(0, 4)" 
                :key="movie.id"
                class="sub-item"
                @click="goToDetail(movie.id)"
              >
                <div class="sub-thumbnail">
                  <img 
                    :src="movie.poster || '/default-movie.jpg'" 
                    :alt="movie.title"
                  >
                </div>
                <div class="sub-info">
                  <p class="sub-title">{{ movie.title }}</p>
                  <div class="sub-details">
                    <span class="runtime">{{ movie.runtime }}분</span>
                    <span class="rating">★ {{ movie.vote_average }}</span>
                  </div>
                </div>
                <button class="more-btn">⋮</button>
                <hr>
              </div>
              <hr>
            </div>


            <!-- 컨트롤 버튼 -->
            <div class="controls">
              <button class="play-btn">▶</button>
              <button class="like-btn">♡</button>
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
import { useMovieStore } from '@/stores/movie';
import { useRouter } from 'vue-router';
const router = useRouter()
const sliderWrapper = ref(null)
const movieStore = useMovieStore()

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

const goToDetail = (movieId) => {
  router.push(`/movies/${movieId}`)
}

onMounted(()=>{
  movieStore.fetchShortMovies()
})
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
</style>