<template>
  <main class="board">
    <div class="board-header">
      <h1>영화 티켓 교환 · 양도</h1>
      <button :class="{ primary: !isWriting }" @click="toggleForm">{{ isWriting ? '취소' : '글 작성' }}</button>
    </div>

    <TicketForm v-if="isWriting" @saved="onSaved" />

    <div class="filters">
      <select v-model="category" aria-label="분류">
        <option value="">전체</option>
        <option v-for="(label, key) in CATEGORIES" :key="key" :value="key">{{ label }}</option>
      </select>
      <input v-model.trim="search" type="search" placeholder="영화 제목으로 검색" aria-label="영화 제목">
    </div>

    <TicketItem v-for="ticket in posts" :key="ticket.id" :ticket="ticket" @remove="remove" />
    <PostListState :posts="posts" :total="total" :is-loading="isLoading" :error="error" @more="loadMore" @retry="reload" />
  </main>
</template>

<script setup>
import { onUnmounted, ref, watch } from 'vue'

import { errorMessage } from '@/api/client'
import { CATEGORIES } from '@/components/community/categories'
import PostListState from '@/components/community/PostListState.vue'
import TicketForm from '@/components/community/TicketForm.vue'
import TicketItem from '@/components/community/TicketItem.vue'
import { useLogin } from '@/composables/useLogin'
import { usePosts } from '@/composables/usePosts'
import '@/components/community/board.css'

const { requireLogin } = useLogin()
const { posts, total, isLoading, error, load, loadMore, removePost } = usePosts('tickets/')
const isWriting = ref(false)
const category = ref('')
const search = ref('')

const reload = () => load({ category: category.value, search: search.value })

let timer
watch(search, () => {
  clearTimeout(timer)
  timer = setTimeout(reload, 300)
})
watch(category, reload, { immediate: true })
onUnmounted(() => clearTimeout(timer))

function toggleForm() {
  if (requireLogin()) isWriting.value = !isWriting.value
}

function onSaved() {
  isWriting.value = false
  reload()
}

function remove(id) {
  if (confirm('글을 삭제할까요?')) removePost(id).catch((failure) => (error.value = errorMessage(failure)))
}
</script>

<style scoped>
.filters {
  display: grid;
  grid-template-columns: 140px 1fr;
  gap: 12px;
  margin-bottom: 20px;
}
</style>
