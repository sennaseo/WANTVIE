<template>
  <h2>좋아요 한 플레이 리스트</h2>
  <p v-if="error" role="alert">{{ error }}</p>
  <PlaylistRows v-else-if="playlists" :playlists="playlists" empty="좋아요한 플레이 리스트가 없습니다." />

  <h2>좋아요 한 영화</h2>
  <MovieGrid v-if="movies" :movies="movies" empty="좋아요한 영화가 없습니다." />
</template>

<script setup>
import { ref } from 'vue'

import { api, errorMessage } from '@/api/client'
import MovieGrid from '@/components/movies/MovieGrid.vue'
import PlaylistRows from './PlaylistRows.vue'

const playlists = ref(null)
const movies = ref(null)
const error = ref('')

Promise.all([api.get('playlists/liked/'), api.get('movies/liked/')])
  .then(([liked, likedMovies]) => {
    playlists.value = liked.data.playlists
    movies.value = likedMovies.data.movies
  })
  .catch((failure) => (error.value = errorMessage(failure, '좋아요 목록을 불러오지 못했습니다.')))
</script>

<style scoped>
h2 {
  margin: 0 0 20px;
  font-size: 24px;
}

h2:not(:first-child) {
  margin-top: 40px;
}
</style>
