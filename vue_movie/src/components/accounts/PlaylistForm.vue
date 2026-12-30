<template>
  <dialog ref="dialog" aria-labelledby="playlist-form-title" @close="$emit('close')">
    <form @submit.prevent="save">
      <h2 id="playlist-form-title">플레이 리스트 {{ playlist ? '수정' : '만들기' }}</h2>
      <label>
        제목
        <input v-model.trim="form.title" required maxlength="200">
      </label>
      <label>
        설명
        <input v-model.trim="form.description" maxlength="500">
      </label>
      <label>
        영화 검색
        <input v-model.trim="query" type="search" placeholder="영화 제목" @keydown.enter.prevent>
      </label>

      <ul class="results">
        <li v-for="movie in results" :key="movie.id">
          <button type="button" :disabled="isPicked(movie)" @click="picked.push(movie)">
            <img :src="movie.poster" alt="">
            <span>{{ movie.title }}</span>
            <span class="mark">{{ isPicked(movie) ? '담음' : '+ 담기' }}</span>
          </button>
        </li>
        <li v-if="!results.length" class="empty">검색 결과가 없습니다.</li>
      </ul>

      <p class="count">담은 영화 {{ picked.length }}편</p>
      <ul v-if="picked.length" class="picked">
        <li v-for="(movie, index) in picked" :key="movie.id">
          <img :src="movie.poster" :alt="movie.title">
          <button type="button" :aria-label="`${movie.title} 빼기`" @click="picked.splice(index, 1)">×</button>
        </li>
      </ul>

      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <div class="actions">
        <button type="button" @click="dialog.close()">취소</button>
        <button class="primary" :disabled="!form.title || !picked.length || isSaving">저장</button>
      </div>
    </form>
  </dialog>
</template>

<script setup>
import { onMounted, onUnmounted, reactive, ref, watch } from 'vue'

import { api, errorMessage } from '@/api/client'

const props = defineProps({ playlist: { type: Object, default: null } })
const emit = defineEmits(['close', 'saved'])

const dialog = ref(null)
const form = reactive({ title: props.playlist?.title ?? '', description: props.playlist?.description ?? '' })
const picked = ref([...(props.playlist?.movies ?? [])])
const query = ref('')
const results = ref([])
const isSaving = ref(false)
const error = ref('')
const isPicked = (movie) => picked.value.some(({ id }) => id === movie.id)

let timer
watch(
  query,
  (text) => {
    clearTimeout(timer)
    timer = setTimeout(async () => {
      try {
        const { data } = await api.get('movies/search/', { params: { query: text } })
        if (text === query.value) results.value = data
      } catch (failure) {
        error.value = errorMessage(failure, '영화를 검색하지 못했습니다.')
      }
    }, text ? 300 : 0)
  },
  { immediate: true },
)

async function save() {
  isSaving.value = true
  error.value = ''
  const payload = { ...form, movie_ids: picked.value.map(({ id }) => id) }
  try {
    const { data } = props.playlist
      ? await api.patch(`custom_playlists/${props.playlist.id}/`, payload)
      : await api.post('custom_playlists/', payload)
    emit('saved', data)
  } catch (failure) {
    error.value = errorMessage(failure, '저장하지 못했습니다.')
  } finally {
    isSaving.value = false
  }
}

onMounted(() => dialog.value.showModal())
onUnmounted(() => clearTimeout(timer))
</script>

<style scoped>
dialog {
  box-sizing: border-box;
  width: min(560px, calc(100vw - 32px));
  max-height: calc(100dvh - 32px);
  padding: 28px;
  border: 1px solid #2d2d2d;
  border-radius: 12px;
  background: #181818;
  color: white;
}

dialog::backdrop {
  background: rgba(0, 0, 0, 0.75);
}

h2 {
  margin: 0 0 20px;
  font-size: 22px;
}

label {
  display: block;
  margin-bottom: 14px;
  color: #aaa;
  font-size: 14px;
}

input {
  box-sizing: border-box;
  width: 100%;
  margin-top: 6px;
  padding: 11px 12px;
  border: 1px solid #333;
  border-radius: 6px;
  background: #222;
  color: white;
  font-size: 15px;
}

ul {
  margin: 0;
  padding: 0;
  list-style: none;
}

.results {
  height: 220px;
  overflow-y: auto;
  border: 1px solid #2d2d2d;
  border-radius: 6px;
}

.results button {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  padding: 8px 12px;
  border: 0;
  background: none;
  color: white;
  text-align: left;
  cursor: pointer;
}

.results button:hover {
  background: #242424;
}

.results button:disabled {
  color: #777;
  cursor: default;
}

.results img {
  width: 32px;
  height: 46px;
  border-radius: 3px;
  object-fit: cover;
}

.mark {
  margin-left: auto;
  color: #22c55e;
  font-size: 13px;
  white-space: nowrap;
}

.empty {
  padding: 24px;
  color: #888;
  text-align: center;
}

.count {
  margin: 16px 0 8px;
  color: #aaa;
  font-size: 14px;
}

.picked {
  display: flex;
  gap: 8px;
  padding: 4px 4px 8px;
  overflow-x: auto;
}

.picked li {
  position: relative;
  flex: none;
}

.picked img {
  width: 56px;
  height: 82px;
  border-radius: 4px;
  object-fit: cover;
}

.picked button {
  position: absolute;
  top: 0;
  right: 0;
  width: 24px;
  height: 24px;
  padding: 0;
  border: 0;
  border-radius: 0 4px 0 8px;
  background: rgba(0, 0, 0, 0.8);
  color: white;
  cursor: pointer;
}

.error {
  color: #ff7b7b;
  font-size: 14px;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 20px;
}

.actions button {
  padding: 10px 22px;
  border: 1px solid #444;
  border-radius: 6px;
  background: none;
  color: white;
  cursor: pointer;
}

.actions .primary {
  border-color: transparent;
  background: #15803d;
}

.actions .primary:disabled {
  background: #333;
  color: #888;
  cursor: default;
}
</style>
