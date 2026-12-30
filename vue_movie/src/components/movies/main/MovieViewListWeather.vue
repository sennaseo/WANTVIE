<template>
  <PlaylistSlider
    v-slot="{ list }"
    id="section-weather"
    title="날씨별 영화 플레이리스트"
    :items="items"
    @open="selected = $event"
    @retry="retry"
  >
    <span>{{ list.data.message }}</span>
  </PlaylistSlider>
  <MovieViewListWeatherModal v-if="selected" :movies="load(selected).movies" @close="selected = null" />
</template>

<script setup>
import { ref } from 'vue'

import { useCatalogStore, WEATHERS } from '@/stores/catalog'
import MovieViewListWeatherModal from './MovieViewListWeatherModal.vue'
import PlaylistSlider from './PlaylistSlider.vue'

const catalog = useCatalogStore()
const load = (key, options) => catalog.load(`movies/weather/${key}/`, options)
const retry = (key) => load(key)

const items = Object.entries(WEATHERS).map(([key, name]) => ({ key, name, list: load(key) }))
const selected = ref(null)
</script>
