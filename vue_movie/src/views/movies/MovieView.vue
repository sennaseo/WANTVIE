<template>
  <div class="player-container">
    <MovieViewCircle />
  </div>
  <MovieViewList />
  <footer></footer>
</template>

<script setup>
import MovieViewCircle from '@/components/movies/MovieViewCircle.vue';
import MovieViewList from '@/components/movies/MovieViewList.vue';

</script>

<style scoped>
.player-container {
  position: relative;
  width: 100%;
  height: 92vh;
  background: #111111;
  overflow: hidden;
}
footer{
  width: 100%;
  height: 20vh;
  background-color: #141414;
}
</style>