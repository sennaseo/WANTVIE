<template>
  <article class="post" :class="{ completed: ticket.is_completed }">
    <div class="post-head">
      <span class="badge" :class="ticket.category">{{ CATEGORIES[ticket.category] }}</span>
      <h2>{{ ticket.movie_title }}</h2>
      <span class="muted">{{ ticket.theater }}</span>
      <span v-if="ticket.is_completed" class="muted">거래 완료</span>
    </div>
    <dl>
      <div><dt>상영</dt><dd>{{ formatDateTime(ticket.showing_at) }}</dd></div>
      <div><dt>좌석</dt><dd>{{ ticket.seats }}</dd></div>
      <div><dt>가격</dt><dd>{{ ticket.price.toLocaleString() }}원</dd></div>
    </dl>
    <p class="content">{{ ticket.content }}</p>
    <div class="post-foot">
      <RouterLink :to="{ name: 'ProfileView', params: { id: ticket.user } }">{{ ticket.username }}</RouterLink>
      <span>{{ timeAgo(ticket.created_at) }}</span>
      <button class="push" :aria-expanded="isOpen" @click="isOpen = !isOpen">댓글 {{ ticket.comments.length }}</button>
      <template v-if="ticket.user === account.user?.id">
        <button v-if="!ticket.is_completed" @click="complete">거래 완료</button>
        <button @click="$emit('remove', ticket.id)">삭제</button>
      </template>
    </div>
    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <div v-if="isOpen" class="comments">
      <p v-for="comment in ticket.comments" :key="comment.id">
        <strong>{{ comment.username }}</strong> {{ comment.content }}
        <span class="muted">{{ timeAgo(comment.created_at) }}</span>
      </p>
      <form @submit.prevent="addComment">
        <input v-model.trim="content" maxlength="500" placeholder="댓글을 입력하세요" aria-label="댓글">
        <button :disabled="!content || isSaving">작성</button>
      </form>
    </div>
  </article>
</template>

<script setup>
import { ref } from 'vue'

import { api, errorMessage } from '@/api/client'
import { useLogin } from '@/composables/useLogin'
import { useAccountStore } from '@/stores/account'
import { formatDateTime, timeAgo } from '@/utils'
import { CATEGORIES } from './categories'

const props = defineProps({ ticket: { type: Object, required: true } })
defineEmits(['remove'])

const account = useAccountStore()
const { requireLogin } = useLogin()
const isOpen = ref(false)
const isSaving = ref(false)
const content = ref('')
const error = ref('')

async function run(request) {
  isSaving.value = true
  error.value = ''
  try {
    return (await request()).data
  } catch (failure) {
    error.value = errorMessage(failure)
  } finally {
    isSaving.value = false
  }
}

async function addComment() {
  if (!requireLogin()) return
  const comment = await run(() => api.post(`tickets/${props.ticket.id}/comments/`, { content: content.value }))
  if (!comment) return
  props.ticket.comments.push(comment)
  content.value = ''
}

async function complete() {
  const saved = await run(() => api.patch(`tickets/${props.ticket.id}/`, { is_completed: true }))
  if (saved) props.ticket.is_completed = true
}
</script>

<style scoped>
.completed {
  opacity: 0.6;
}

.badge {
  padding: 4px 12px;
  border-radius: 14px;
  color: white;
  font-size: 13px;
}

.exchange {
  background: #1d5fa8;
}

.transfer {
  background: #15803d;
}

.cancel {
  background: #b4431f;
}

dl {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 28px;
  margin: 14px 0 0;
  font-size: 14px;
}

dl div {
  display: flex;
  gap: 8px;
}

dt {
  color: #999;
}

dd {
  margin: 0;
}

.comments {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #2d2d2d;
  font-size: 14px;
  overflow-wrap: anywhere;
}

.comments p {
  margin: 0 0 12px;
}

.comments form {
  display: flex;
  gap: 8px;
}

.comments form button {
  flex: none;
}
</style>
