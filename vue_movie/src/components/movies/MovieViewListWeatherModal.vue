<!-- components/MovieViewListWeatherModal.vue -->
<template>
  <div class="modal-content" @click.stop>
    <div class="modal-header">
      <h2>{{ selectedWeather.name }} 날씨에 추천하는 영화</h2>
      <button class="close-button" @click="$emit('close')">&times;</button>
    </div>

    <div class="modal-body">
      <!-- 영화 목록이 없을 때 -->
      <div v-if="!movies.length" class="no-movies">
        <p>현재 추천 영화가 없습니다.</p>
      </div>

      <!-- 영화 목록 그리드 -->
      <div v-else class="movie-grid">
        <div v-for="movie in movies" :key="movie.id" class="movie-card">
          <div class="movie-poster">
            <img :src="movie.poster" :alt="movie.title">
            <div class="movie-overlay">
              <button class="detail-button" @click="showMovieDetail(movie)">
                상세 정보
              </button>
            </div>
          </div>
          <div class="movie-info">
            <h3>{{ movie.title }}</h3>
            <p class="rating">⭐ {{ movie.vote_average.toFixed(1) }}</p>
          </div>
        </div>
      </div>

      <!-- 영화 상세 정보 서브 모달 -->
      <div v-if="selectedMovie" class="movie-detail-modal" @click.stop>
        <div class="detail-content">
          <button class="close-detail" @click="selectedMovie = null">&times;</button>
          <div class="detail-grid">
            <img :src="selectedMovie.poster" :alt="selectedMovie.title" class="detail-poster">
            <div class="detail-info">
              <h3>{{ selectedMovie.title }}</h3>
              <p class="original-title">{{ selectedMovie.original_title }}</p>
              <p class="release-date">개봉일: {{ selectedMovie.release_date }}</p>
              <p class="rating">평점: ⭐ {{ selectedMovie.vote_average.toFixed(1) }}</p>
              <p class="overview">{{ selectedMovie.overview }}</p>
              <div class="genres">
                <span v-for="genre in selectedMovie.genres" :key="genre.id" class="genre-tag">
                  {{ genre.name }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  selectedWeather: {
    type: Object,
    required: true
  },
  movies: {
    type: Array,
    default: () => []
  }
})

defineEmits(['close'])

const selectedMovie = ref(null)

const showMovieDetail = (movie) => {
  selectedMovie.value = movie
}
</script>

<style scoped>
.modal-content {
  background: white;
  border-radius: 15px;
  width: 90%;
  max-width: 1200px;
  max-height: 90vh;
  overflow-y: auto;
  position: relative;
}

.modal-header {
  padding: 20px;
  border-bottom: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: sticky;
  top: 0;
  background: white;
  z-index: 1;
}

.modal-header h2 {
  margin: 0;
  font-size: 1.8rem;
  color: #333;
}

.close-button {
  background: none;
  border: none;
  font-size: 2rem;
  cursor: pointer;
  color: #666;
  transition: color 0.2s;
}

.close-button:hover {
  color: #000;
}

.modal-body {
  padding: 20px;
}

.no-movies {
  text-align: center;
  padding: 40px;
  color: #666;
}

.movie-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 20px;
  padding: 20px;
}

.movie-card {
  border-radius: 10px;
  overflow: hidden;
  background: white;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  transition: transform 0.3s ease;
}

.movie-card:hover {
  transform: translateY(-5px);
}

.movie-poster {
  position: relative;
  padding-top: 150%;
}

.movie-poster img {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.movie-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.7);
  display: flex;
  justify-content: center;
  align-items: center;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.movie-poster:hover .movie-overlay {
  opacity: 1;
}

.detail-button {
  padding: 8px 16px;
  background: white;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  font-weight: bold;
  transition: transform 0.2s;
}

.detail-button:hover {
  transform: scale(1.05);
}

.movie-info {
  padding: 15px;
}

.movie-info h3 {
  margin: 0;
  font-size: 1rem;
  margin-bottom: 5px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.rating {
  margin: 0;
  color: #666;
  font-size: 0.9rem;
}

/* 영화 상세 정보 모달 */
.movie-detail-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.8);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1100;
}

.detail-content {
  background: white;
  width: 90%;
  max-width: 1000px;
  max-height: 90vh;
  border-radius: 15px;
  padding: 30px;
  overflow-y: auto;
  position: relative;
}

.close-detail {
  position: absolute;
  right: 20px;
  top: 20px;
  background: none;
  border: none;
  font-size: 2rem;
  cursor: pointer;
  color: #666;
}

.detail-grid {
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 30px;
}

.detail-poster {
  width: 100%;
  border-radius: 10px;
}

.detail-info h3 {
  margin: 0 0 10px 0;
  font-size: 2rem;
}

.original-title {
  color: #666;
  font-style: italic;
  margin-bottom: 20px;
}

.overview {
  line-height: 1.6;
  margin: 20px 0;
}

.genres {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.genre-tag {
  padding: 5px 10px;
  background: #f0f0f0;
  border-radius: 15px;
  font-size: 0.9rem;
}

@media (max-width: 768px) {
  .detail-grid {
    grid-template-columns: 1fr;
  }

  .detail-poster {
    max-width: 300px;
    margin: 0 auto;
  }

  .movie-grid {
    grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  }
}
</style>