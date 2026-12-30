<template>
  <div v-if="movies.length" class="movie-grid">
    <RouterLink v-for="movie in movies" :key="movie.id" :to="{ name: 'MovieDetail', params: { id: movie.id } }">
      <img :src="movie.poster" alt="" loading="lazy">
      <h3>{{ movie.title }}</h3>
      <p>{{ movie.release_date.slice(0, 4) }} · ⭐ {{ movie.vote_average }}</p>
    </RouterLink>
  </div>
  <p v-else class="empty">{{ empty }}</p>
</template>

<script setup>
defineProps({
  movies: { type: Array, required: true },
  empty: { type: String, default: '담은 영화가 없습니다.' },
})
</script>

<style scoped>
.movie-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 24px 16px;
}

img {
  display: block;
  width: 100%;
  aspect-ratio: 2 / 3;
  border-radius: 8px;
  background: #2a2a2a;
  object-fit: cover;
  transition: transform 0.3s ease;
}

a:hover img {
  transform: translateY(-5px);
}

h3 {
  margin: 10px 0 4px;
  overflow: hidden;
  font-size: 15px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

p {
  margin: 0;
  color: #888;
  font-size: 13px;
}

.empty {
  padding: 20px;
  text-align: center;
}
</style>
