<template>
  <div class="modal-wrapper">
    <div class="modal-content">
      <!-- Now Playing Section -->
      <div class="modal-card">
        <div class="now-playing-content">
          <button class="close-button" @click="$emit('close')">×</button>
          <img src="@/assets/wheel.png" alt="Film wheel" class="film-wheel" />
          <div class="playing-info">
            <div class="header">
              <div class="title-group">
                <h2>Now Playing</h2>
                <h3>{{ currentMovie.title }}</h3>
                <p class="date">{{ currentMovie.release_date }}</p>
              </div>
              <p class="runtime">runtime: {{ currentMovie.runtime }}</p>
            </div>
            
            <div class="progress-bar-container">
              <input 
                type="range" 
                min="0"
                max="100"
                v-model="progress"
                class="progress-bar"
              >
            </div>

            <div class="media-controls">
              <button class="control-btn">⟲</button>
              <button class="control-btn">⋖</button>
              <button class="control-btn play-pause" @click="togglePlay">
                {{ isPlaying ? '⏸︎' : '▶' }}
              </button>
              <button class="control-btn">⋗</button>
              <button class="control-btn">↻</button>
            </div>
          </div>
        </div>
      </div>

      <!-- Overview Section -->
      <div class="modal-card">
        <div class="overview-content">
          <button class="close-button" @click="$emit('close')">×</button>
          <div class="overview-header">
            <div class="title-group">
              <h3>{{ currentMovie.title }}</h3>
              <p class="date">{{ currentMovie.release_date }}</p>
            </div>
            <h2 class="overview-title">OVERVIEW</h2>
          </div>
          <div class="overview-body">
            <div class="poster-container">
              <img 
                :src="currentMovie.poster" 
                :alt="currentMovie.title"
                class="movie-poster"
              />
              <img src="@/assets/wheel.png" alt="Film wheel" class="wheel-overlay" />
            </div>
            <p class="overview-text">{{ currentMovie.overview }}</p>
          </div>
        </div>
      </div>

      <!-- Playlist Section -->
      <div class="modal-card">
        <div class="playlist-content">
          <div class="playlist-header">
            <h2>Play Lists</h2>
            <button class="close-button" @click="$emit('close')">×</button>
          </div>
          
          <div class="playlist-carousel">
            <button 
              class="nav-button prev" 
              @click="prevMovie"
              :disabled="currentIndex === 0"
            >‹</button>
            
            <div class="playlist-viewport">
              <div 
                class="movie-list"
                :style="{
                  transform: `translateX(${-currentIndex * (200)}px)`
                }"
              >
                <div
                  v-for="(movie, index) in movies"
                  :key="movie.movie_id"
                  class="movie-card"
                  :class="{ 'active': index === currentIndex }"
                >
                  <div class="rating" v-if="index === currentIndex">⭐️⭐️⭐️</div>
                  <div class="poster-container">
                    <img 
                      :src="movie.poster" 
                      :alt="movie.title"
                      class="playlist-poster"
                    />
                    <img src="@/assets/wheel.png" alt="Film wheel" class="wheel-mini" />
                  </div>
                  <div class="movie-info">
                    <p class="title">{{ movie.title }}</p>
                    <p class="date">{{ movie.release_date }}</p>
                  </div>
                </div>
              </div>
            </div>

            <button 
              class="nav-button next" 
              @click="nextMovie"
              :disabled="currentIndex === movies.length - 1"
            >›</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  movies: {
    type: Array,
    required: true
  },
  initial: {
    type: Number,
    default: 0
  }
})

const currentIndex = ref(props.initial)
const isPlaying = ref(true)
const progress = ref(30)

const currentMovie = computed(() => props.movies[currentIndex.value])

const togglePlay = () => {
  isPlaying.value = !isPlaying.value
}

const prevMovie = () => {
  if (currentIndex.value > 0) {
    currentIndex.value--
  }
}

const nextMovie = () => {
  if (currentIndex.value < props.movies.length - 1) {
    currentIndex.value++
  }
}
</script>

<style scoped>
.modal-wrapper {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgb(18, 18, 18);
  overflow-y: auto;
  z-index: 50;
}

.modal-content {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  max-width: 700px;
  margin: 2rem auto;
  padding: 0 1rem;
}

.modal-card {
  background: #2A2A2A;
  border-radius: 12px;
  position: relative;
  width: 100%;
}

/* Now Playing Section */
.now-playing-content {
  position: relative;
  padding: 1.5rem 1.5rem 1.5rem 11rem;
  min-height: 160px;
}

.film-wheel {
  position: absolute;
  left: 1.5rem;
  top: 50%;
  transform: translateY(-50%);
  width: 140px;
  height: 140px;
  object-fit: contain;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  color: white;
  margin-bottom: 1.5rem;
}

.title-group h2 {
  font-size: 0.85rem;
  opacity: 0.8;
  margin-bottom: 0.25rem;
}

.title-group h3 {
  font-size: 1.25rem;
  margin-bottom: 0.25rem;
}

.date {
  color: rgba(255, 255, 255, 0.6);
  font-size: 0.9rem;
}

.runtime {
  color: rgba(255, 255, 255, 0.6);
  font-size: 0.85rem;
}

.progress-bar-container {
  margin: 1.5rem 0;
}

.progress-bar {
  width: 100%;
  height: 3px;
  -webkit-appearance: none;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 2px;
  outline: none;
  overflow: hidden;
}

.progress-bar::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 0;
  height: 0;
}

.media-controls {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 2rem;
}

.control-btn {
  background: none;
  border: none;
  color: white;
  font-size: 1.25rem;
  cursor: pointer;
  opacity: 0.8;
  padding: 0.25rem;
}

.play-pause {
  width: 2.5rem;
  height: 2.5rem;
  border: 2px solid white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
}

/* Overview Section */
.overview-content {
  padding: 1.5rem;
  color: white;
}

.overview-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1.5rem;
}

.overview-body {
  display: flex;
  gap: 2rem;
}

.poster-container {
  position: relative;
  width: 140px;
  flex-shrink: 0;
}

.movie-poster {
  width: 100%;
  border-radius: 8px;
}

.wheel-overlay {
  position: absolute;
  right: -1.5rem;
  top: 50%;
  transform: translateY(-50%);
  width: 3rem;
  height: 3rem;
  object-fit: contain;
}

.overview-text {
  flex: 1;
  line-height: 1.5;
  opacity: 0.8;
  font-size: 0.9rem;
  white-space: pre-line;
}

/* Playlist Section */
.playlist-content {
  padding: 1.5rem;
  color: white;
}

.playlist-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.playlist-header h2 {
  font-size: 1.25rem;
}

.playlist-carousel {
  position: relative;
  padding: 1.5rem 0;
}

.playlist-viewport {
  overflow: hidden;
  margin: 0 2.5rem;
}

.movie-list {
  display: flex;
  gap: 60px;
  transition: transform 0.5s cubic-bezier(0.4, 0, 0.2, 1);
  padding: 0 calc(50% - 60px);
}

.movie-card {
  position: relative;
  width: 140px;
  transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
  flex-shrink: 0;
  opacity: 0.6;
  transform: scale(0.9);
}

.movie-card.active {
  opacity: 1;
  transform: scale(1.1);
}

.rating {
  position: absolute;
  top: -1.5rem;
  left: 0;
  right: 0;
  text-align: center;
}

.playlist-poster {
  width: 100%;
  border-radius: 8px;
}

.wheel-mini {
  position: absolute;
  right: -1rem;
  top: 50%;
  transform: translateY(-50%);
  width: 2rem;
  height: 2rem;
  object-fit: contain;
}

.movie-info {
  text-align: center;
  margin-top: 0.75rem;
}

.movie-info .title {
  font-weight: 500;
  margin-bottom: 0.25rem;
  font-size: 0.9rem;
}

.movie-info .date {
  font-size: 0.8rem;
}

.close-button {
  position: absolute;
  top: 0.75rem;
  right: 0.75rem;
  width: 2rem;
  height: 2rem;
  border-radius: 50%;
  border: none;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  font-size: 1.25rem;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  z-index: 10;
}

.nav-button {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  width: 2rem;
  height: 2rem;
  border-radius: 50%;
  border: none;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  font-size: 1.25rem;
  cursor: pointer;
  z-index: 3;
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-button.prev { left: 0.75rem; }
.nav-button.next { right: 0.75rem; }

.nav-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .modal-content {
    padding: 0 0.75rem;
    margin: 1rem auto;
  }

  .now-playing-content {
    padding: 7rem 1rem 1.5rem;
  }

  .film-wheel {
    left: 50%;
    transform: translate(-50%, 0);
    top: 1.5rem;
    width: 100px;
    height: 100px;
  }

  .overview-body {
    flex-direction: column;
  }

  .poster-container {
    margin: 0 auto;
  }

  .movie-list {
    padding: 0 calc(50% - 50px);
  }
}
</style>