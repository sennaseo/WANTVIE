<template>
  <div class="comment-section">
    <button class="comment-toggle" :aria-expanded="isExpanded" @click="isExpanded = !isExpanded">
      댓글 {{ review.comments.length }}개
      <span class="toggle-icon" :class="{ rotated: isExpanded }">▼</span>
    </button>

    <div v-if="isExpanded" class="comment-container">
      <form v-if="account.isLogin" class="comment-form" @submit.prevent="submit()">
        <input v-model.trim="newComment" placeholder="댓글을 입력하세요" aria-label="댓글" maxlength="1000" class="comment-input">
        <button class="comment-submit-btn" :disabled="!newComment || isSaving">댓글 작성</button>
      </form>
      <p v-if="error" class="no-comments" role="alert">{{ error }}</p>

      <div v-if="review.comments.length" class="comments-list">
        <div v-for="comment in review.comments" :key="comment.id" class="comment-item">
          <form v-if="editing?.id === comment.id" class="comment-form" @submit.prevent="submit(comment.id)">
            <input v-model.trim="editing.content" aria-label="댓글 수정" maxlength="1000" class="comment-input">
            <button class="action-btn" :disabled="!editing.content || isSaving">확인</button>
            <button type="button" class="action-btn" @click="editing = null">취소</button>
          </form>
          <div v-else class="comment-content">
            <div class="comment-user-info">
              <span class="username">{{ comment.username }}</span>
              <p class="comment-text">{{ comment.content }}</p>
              <span class="comment-date">{{ timeAgo(comment.created_at) }}</span>
            </div>
            <div v-if="comment.user === account.user?.id" class="comment-actions">
              <button class="action-btn" @click="editing = { id: comment.id, content: comment.content }">수정</button>
              <button class="action-btn" @click="remove(comment.id)">삭제</button>
            </div>
          </div>
        </div>
      </div>
      <p v-else class="no-comments">첫 댓글을 작성해보세요.</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

import { errorMessage } from '@/api/client'
import { useAccountStore } from '@/stores/account'
import { useReviewStore } from '@/stores/review'
import { timeAgo } from '@/utils'

const props = defineProps({ review: { type: Object, required: true } })

const account = useAccountStore()
const store = useReviewStore()
const isExpanded = ref(false)
const newComment = ref('')
const editing = ref(null)
const isSaving = ref(false)
const error = ref('')

async function run(request, onDone) {
  isSaving.value = true
  error.value = ''
  try {
    await request
    onDone?.()
  } catch (failure) {
    error.value = errorMessage(failure)
  } finally {
    isSaving.value = false
  }
}

function submit(id) {
  const content = id ? editing.value.content : newComment.value
  run(store.saveComment(props.review.id, content, id), () => {
    if (id) editing.value = null
    else newComment.value = ''
  })
}

function remove(id) {
  if (confirm('댓글을 삭제할까요?')) run(store.removeComment(id))
}
</script>

<style scoped>
.comment-section {
  margin-top: 12px;
  padding: 0 16px;
}

.comment-form {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.comment-input {
  flex: 1;
  background: #262626;
  border: none;
  border-radius: 4px;
  padding: 8px 12px;
  color: #fff;
  font-size: 14px;
}

.comment-submit-btn {
  background: #333;
  color: white;
  border: none;
  border-radius: 4px;
  padding: 8px 16px;
  cursor: pointer;
  transition: background-color 0.2s;
  font-size: 13px;
}

.comment-submit-btn:hover:not(:disabled) {
  background: #444;
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.comment-item {
  background: #1a1a1a;
  border-radius: 4px;
  padding: 12px;
}

.comment-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.comment-user-info {
  flex: 1;
}

.username {
  font-size: 12px;
  color: #888;
  font-weight: 500;
}

.comment-text {
  margin: 4px 0;
  color: #ccc;
  font-size: 14px;
}

.comment-date {
  font-size: 11px;
  color: #666;
}

.action-btn {
  background: none;
  border: none;
  color: #666;
  font-size: 12px;
  cursor: pointer;
  padding: 4px 8px;
}

.action-btn:hover {
  color: #999;
}

.no-comments {
  text-align: center;
  color: #666;
  padding: 16px;
  font-size: 14px;
}

/* 토글 버튼 스타일 */
.comment-toggle {
  display: flex;
  align-items: center;
  gap: 4px;
  background: none;
  border: none;
  color: #666;
  font-size: 13px;
  cursor: pointer;
  padding: 4px 8px;
  transition: color 0.2s;
}

.comment-toggle:hover {
  color: #999;
}

.toggle-icon {
  display: inline-block;
  transition: transform 0.3s ease;
  font-size: 10px;
}

.toggle-icon.rotated {
  transform: rotate(180deg);
}

/* 댓글 컨테이너 */
.comment-container {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #333;
}

.comment-input {
  min-width: 0;
}

.comment-text {
  overflow-wrap: anywhere;
}

.comment-actions {
  white-space: nowrap;
}
</style>
