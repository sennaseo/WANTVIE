<!-- views/WeatherDetail.vue -->
<template>
  <div class="detail-container" v-if="currentWeather">
    <div class="header">
      <h1>{{ currentWeather.name }} 날씨 추천 영화</h1>
      <p class="message">{{ movieStore.weatherMovies[currentWeather.key]?.message }}</p>
    </div>

    <div class="movies-grid">
      <div v-for="movie in movieStore.weatherMovies[currentWeather.key]?.movies" 
           :key="movie.id" 
           class="movie-card">
        <img 
          :src="movie.poster" 
          :alt="movie.title" 
          class="movie-poster"
        >
        <div class="movie-info">
          <h3>{{ movie.title }}</h3>
          <div class="rating">★ {{ movie.rating }}</div>
          <p class="release-date">개봉일: {{ movie.release_date }}</p>
          <p class="overview">{{ movie.overview }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useMovieStore } from '@/stores/movie'

const props = defineProps({
  id: {
    type: String,
    required: true
  }
})

const movieStore = useMovieStore()

const weatherTypes = [
  { key: 'clear', name: '맑음', id: 1 },
  { key: 'clouds', name: '흐림', id: 2 },
  { key: 'rain', name: '비', id: 3 },
  { key: 'snow', name: '눈', id: 4 },
  { key: 'drizzle', name: '이슬비', id: 5 },
  { key: 'thunderstorm', name: '천둥번개', id: 6 }
]

const currentWeather = computed(() => 
  weatherTypes.find(type => type.id.toString() === props.id)
)
</script>