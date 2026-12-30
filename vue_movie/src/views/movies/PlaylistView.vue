<template>
  <main class="playlist">
    <p v-if="error" class="state" role="alert">{{ error }}</p>
    <p v-else-if="!playlist" class="state">불러오는 중...</p>
    <template v-else>
      <header>
        <div v-if="playlist.thumbnail" class="cover" :style="{ backgroundImage: `url(${playlist.thumbnail})` }"></div>
        <img v-if="playlist.thumbnail" :src="playlist.thumbnail" alt="">
        <div>
          <h1>{{ playlist.title }}</h1>
          <p v-if="playlist.description">{{ playlist.description }}</p>
          <p class="meta">
            <RouterLink v-if="playlist.creator" :to="{ name: 'ProfileView', params: { id: playlist.creator } }">
              {{ playlist.creator_name }}
            </RouterLink>
            <span v-else>WANTVIE</span>
            · 영화 {{ playlist.movies.length }}편 · 좋아요 {{ likeCount(playlist.id, playlist.like_count) }}개
          </p>
          <div class="actions">
            <button class="play" :disabled="!playlist.movies.length" @click="isPlaying = true">▶ 재생</button>
            <button :class="{ liked: isLiked(playlist.id) }" :aria-pressed="isLiked(playlist.id)" @click="toggleLike(playlist.id)">
              {{ isLiked(playlist.id) ? '♥' : '♡' }} 좋아요
            </button>
            <template v-if="playlist.creator && playlist.creator === account.user?.id">
              <button @click="isEditing = true">수정</button>
              <button @click="remove">삭제</button>
            </template>
          </div>
        </div>
      </header>
      <MovieGrid :movies="playlist.movies" />
      <PlaylistForm v-if="isEditing" :playlist="playlist" @close="isEditing = false" @saved="onSaved" />
      <MovieViewListWeatherModal v-if="isPlaying" :movies="playlist.movies" @close="isPlaying = false" />
    </template>
  </main>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { api, errorMessage } from '@/api/client'
import PlaylistForm from '@/components/accounts/PlaylistForm.vue'
import MovieGrid from '@/components/movies/MovieGrid.vue'
import MovieViewListWeatherModal from '@/components/movies/main/MovieViewListWeatherModal.vue'
import { useLike } from '@/composables/useLike'
import { useAccountStore } from '@/stores/account'

const route = useRoute()
const router = useRouter()
const account = useAccountStore()
const { isLiked, likeCount, toggleLike } = useLike('playlists')

const playlist = ref(null)
const error = ref('')
const isEditing = ref(false)
const isPlaying = ref(false)

async function load(id) {
  playlist.value = null
  error.value = ''
  try {
    const { data } = await api.get(`custom_playlists/${id}/`)
    if (id === route.params.id) playlist.value = data
  } catch (failure) {
    if (id === route.params.id) error.value = errorMessage(failure, '플레이 리스트를 불러오지 못했습니다.')
  }
}

function onSaved(saved) {
  playlist.value = saved
  isEditing.value = false
}

async function remove() {
  if (!confirm('플레이 리스트를 삭제할까요?')) return
  try {
    await api.delete(`custom_playlists/${playlist.value.id}/`)
    router.replace({ name: 'ProfileView', params: { id: account.user.id } })
  } catch (failure) {
    error.value = errorMessage(failure)
  }
}

watch(() => route.name === 'PlaylistView' && route.params.id, (id) => id && load(id), { immediate: true })
</script>

<style scoped>
.playlist {
  box-sizing: border-box;
  max-width: 1200px;
  min-height: 92vh;
  margin: 0 auto;
  padding: 0 20px 80px;
}

.state {
  padding: 120px 20px;
  color: #999;
  text-align: center;
}

header {
  position: relative;
  display: flex;
  align-items: flex-end;
  gap: 32px;
  padding: 64px 0 40px;
}

.cover {
  position: absolute;
  inset: 0 calc(50% - 50vw);
  z-index: -1;
  overflow: hidden;
  background-position: center 30%;
  background-size: cover;
  opacity: 0.25;
  mask-image: linear-gradient(black, transparent);
}

header img {
  width: 180px;
  aspect-ratio: 2 / 3;
  border-radius: 10px;
  object-fit: cover;
}

h1 {
  margin: 0 0 12px;
  font-size: clamp(26px, 4vw, 40px);
}

header p {
  margin: 0 0 12px;
  color: #ccc;
}

.meta {
  font-size: 14px;
}

.meta a:hover {
  text-decoration: underline;
}

.actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 20px;
}

button {
  padding: 10px 20px;
  border: 1px solid #666;
  border-radius: 24px;
  background: none;
  color: white;
  font-size: 14px;
  cursor: pointer;
}

button:hover {
  background: rgba(255, 255, 255, 0.1);
}

.play {
  border-color: white;
  background: white;
  color: black;
}

.play:hover {
  background: #ddd;
}

.liked {
  border-color: #ff4081;
  color: #ff4081;
}

@media (max-width: 600px) {
  header {
    flex-direction: column;
    align-items: flex-start;
    padding-top: 32px;
  }
}
</style>
