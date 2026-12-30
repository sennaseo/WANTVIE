<template>
  <div class="container">
    <MovieViewListWeather />
    <MovieViewListLike />
    <MovieViewListBoxOffice />
    <MovieViewListNew />
    <MovieViewListOthers />
  </div>
</template>

<script setup>
import MovieViewListBoxOffice from './MovieViewListBoxOffice.vue'
import MovieViewListLike from './MovieViewListLike.vue'
import MovieViewListNew from './MovieViewListNew.vue'
import MovieViewListOthers from './MovieViewListOthers.vue'
import MovieViewListWeather from './MovieViewListWeather.vue'
</script>

<style scoped>
.container {
  background: #141414;
  color: white;
}
</style>
