<template>
  <div class="player-container">
    <MovieViewCircle />
  </div>
  <MovieViewList />
</template>

<script setup>
import MovieViewCircle from '@/components/movies/main/MovieViewCircle.vue'
import MovieViewList from '@/components/movies/main/MovieViewList.vue'
</script>

<style scoped>
.player-container {
  position: relative;
  width: 100%;
  height: 92vh;
  background: #111111;
  overflow: hidden;
}
</style>
