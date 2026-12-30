<template>
  <main class="board">
    <div class="board-header">
      <h1>영화관 리뷰</h1>
      <button :class="{ primary: !isWriting }" @click="toggleForm">{{ isWriting ? '취소' : '리뷰 작성' }}</button>
    </div>

    <form v-if="isWriting" class="board-form" @submit.prevent="submit">
      <label>영화 제목<input v-model.trim="form.movie_title" required maxlength="100"></label>
      <label>극장<input v-model.trim="form.theater" required maxlength="100"></label>
      <label class="wide">
        평점
        <select v-model.number="form.rating">
          <option v-for="n in [5, 4, 3, 2, 1]" :key="n" :value="n">{{ '★'.repeat(n) }} {{ n }}점</option>
        </select>
      </label>
      <label class="wide">내용<textarea v-model.trim="form.content" required maxlength="2000"></textarea></label>
      <p v-if="formError" class="error wide" role="alert">{{ formError }}</p>
      <button class="primary wide" :disabled="isSaving">등록</button>
    </form>

    <article v-for="review in posts" :key="review.id" class="post">
      <div class="post-head">
        <h2>{{ review.theater }}</h2>
        <span class="muted">{{ review.movie_title }}</span>
        <span class="stars" :aria-label="`${review.rating}점`">{{ '★'.repeat(review.rating) }}{{ '☆'.repeat(5 - review.rating) }}</span>
      </div>
      <p class="content">{{ review.content }}</p>
      <div class="post-foot">
        <RouterLink :to="{ name: 'ProfileView', params: { id: review.user } }">{{ review.username }}</RouterLink>
        <span>{{ timeAgo(review.created_at) }}</span>
        <button v-if="review.user === account.user?.id" class="push" @click="remove(review.id)">삭제</button>
      </div>
    </article>
    <PostListState :posts="posts" :total="total" :is-loading="isLoading" :error="error" @more="loadMore" @retry="load()" />
  </main>
</template>

<script setup>
import { reactive, ref } from 'vue'

import { api, errorMessage } from '@/api/client'
import PostListState from '@/components/community/PostListState.vue'
import { useLogin } from '@/composables/useLogin'
import { usePosts } from '@/composables/usePosts'
import { useAccountStore } from '@/stores/account'
import { timeAgo } from '@/utils'
import '@/components/community/board.css'

const URL = 'theater-reviews/'
const EMPTY = { movie_title: '', theater: '', rating: 5, content: '' }

const account = useAccountStore()
const { requireLogin } = useLogin()
const { posts, total, isLoading, error, load, loadMore, removePost } = usePosts(URL)
const form = reactive({ ...EMPTY })
const isWriting = ref(false)
const isSaving = ref(false)
const formError = ref('')

function toggleForm() {
  if (requireLogin()) isWriting.value = !isWriting.value
}

async function submit() {
  isSaving.value = true
  formError.value = ''
  try {
    await api.post(URL, form)
    Object.assign(form, EMPTY)
    isWriting.value = false
    load()
  } catch (failure) {
    formError.value = errorMessage(failure, '등록하지 못했습니다.')
  } finally {
    isSaving.value = false
  }
}

function remove(id) {
  if (confirm('리뷰를 삭제할까요?')) removePost(id).catch((failure) => (error.value = errorMessage(failure)))
}

load()
</script>
