<template>
  <PlaylistSlider
    v-slot="{ list }"
    :title="status.data?.catalog ? '장르별 영화' : '장르별 개봉 예정 영화'"
    :items="items"
    @open="selected = $event"
    @retry="load"
  >
    <span class="movie-title">{{ list.movies[0].title }}</span>
    <span class="release-date">{{ formatDate(list.movies[0].release_date) }}</span>
  </PlaylistSlider>
  <MovieViewListNewModal v-if="selected" :movies="load(selected).movies" @close="selected = null" />
</template>

<script setup>
import { ref } from 'vue'

import { GENRES, useCatalogStore } from '@/stores/catalog'
import { formatDate } from '@/utils'
import MovieViewListNewModal from './MovieViewListNewModal.vue'
import PlaylistSlider from './PlaylistSlider.vue'

const catalog = useCatalogStore()
const load = (key) => catalog.load(GENRES[key][1])

const status = catalog.load('status/')
const items = Object.entries(GENRES).map(([key, [name]]) => ({ key, name, list: load(key) }))
const selected = ref(null)
</script>

<style scoped>
.release-date {
  font-size: 0.85rem;
  opacity: 0.7;
}
</style>
