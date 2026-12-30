<template>
  <div class="playlist-list">
    <RouterLink
      v-for="playlist in playlists"
      :key="playlist.id"
      class="playlist-item"
      :to="{ name: 'PlaylistView', params: { id: playlist.id } }"
    >
      <img v-if="playlist.thumbnail" class="thumbnail" :src="playlist.thumbnail" alt="" loading="lazy">
      <div v-else class="thumbnail"></div>
      <div class="info">
        <h3>{{ playlist.title }}</h3>
        <p>영화 {{ playlist.movie_count }}편 · 좋아요 {{ playlist.like_count }}개</p>
      </div>
      <span class="date">{{ formatDate(playlist.created_at) }}</span>
    </RouterLink>
    <p v-if="!playlists.length" class="empty">{{ empty }}</p>
  </div>
</template>

<script setup>
import { formatDate } from '@/utils'

defineProps({
  playlists: { type: Array, required: true },
  empty: { type: String, required: true },
})
</script>

<style scoped>
.playlist-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-width: 0;
}

.playlist-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  border-radius: 8px;
  background: #1a1a1a;
  transition: background-color 0.3s ease;
}

.playlist-item:hover {
  background: #222;
}

.thumbnail {
  flex: none;
  width: 50px;
  height: 50px;
  border-radius: 4px;
  background: #2a2a2a;
  object-fit: cover;
}

.info {
  flex: 1;
  min-width: 0;
}

.info h3 {
  margin: 0 0 4px;
  overflow: hidden;
  font-size: 15px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.info p,
.date {
  margin: 0;
  color: #888;
  font-size: 13px;
}

.empty {
  padding: 20px;
  color: #888;
  text-align: center;
}

@media (max-width: 480px) {
  .date {
    display: none;
  }
}
</style>
