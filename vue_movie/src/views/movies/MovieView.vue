<template>
  <div class="player-container">
    <MovieViewCircle />
  </div>
  <MovieViewList />
  <footer>
    <p v-if="status.data?.demo">일부 정보는 예시 데이터입니다.</p>
    <p>
      This product uses the TMDB API but is not endorsed or certified by
      <a href="https://www.themoviedb.org" target="_blank" rel="noopener">TMDB</a>.
    </p>
  </footer>
</template>

<script setup>
import MovieViewCircle from '@/components/movies/main/MovieViewCircle.vue'
import MovieViewList from '@/components/movies/main/MovieViewList.vue'
import { useCatalogStore } from '@/stores/catalog'

const status = useCatalogStore().load('status/')
</script>

<style scoped>
.player-container {
  position: relative;
  width: 100%;
  height: 92vh;
  background: #111111;
  overflow: hidden;
}

footer {
  padding: 48px 20px;
  background-color: #141414;
  color: #8a8a8a;
  font-size: 12px;
  text-align: center;
}

footer a {
  text-decoration: underline;
}
</style>
