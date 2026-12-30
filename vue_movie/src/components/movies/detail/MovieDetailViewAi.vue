<template>
  <section class="ai-review-section">
    <div class="ai-review-header">
      <h2>AI 리뷰 분석</h2>
      <button v-if="canGenerate" :disabled="isLoading" class="generate-button" @click="generate">
        {{ isLoading ? '분석 중...' : summary.summary ? '리뷰 다시 분석하기' : '리뷰 분석하기' }}
      </button>
    </div>

    <p v-if="error" class="error-state error-message" role="alert">{{ error }}</p>

    <div v-if="summary?.summary" class="summary-container">
      <div class="summary-header">
        <span class="review-count">총 {{ summary.review_count }}개의 리뷰 분석</span>
      </div>
      <!-- 리뷰에 HTML이 있어도 글자로만 표시한다. -->
      <p class="summary-content">{{ summary.summary }}</p>
      <div class="summary-footer">
        <span class="ai-badge">{{ summary.is_demo ? 'AI 분석 예시' : 'AI 분석' }}</span>
        <span class="generation-time">{{ formatDate(summary.updated_at) }} 생성</span>
      </div>
    </div>
    <p v-else-if="summary && !error" class="review-count">
      {{ reviews.length ? '아직 분석하지 않았습니다.' : '리뷰가 등록되면 분석할 수 있습니다.' }}
    </p>
  </section>
</template>

<script setup>
import { storeToRefs } from 'pinia'
import { computed, ref, watch } from 'vue'

import { api, errorMessage } from '@/api/client'
import { useLogin } from '@/composables/useLogin'
import { useReviewStore } from '@/stores/review'
import { formatDate } from '@/utils'

const props = defineProps({ movieId: { type: Number, required: true } })

const url = `movies/${props.movieId}/generate_review_summary_api/`
const { requireLogin } = useLogin()
const { reviews } = storeToRefs(useReviewStore())
const summary = ref(null)
const isLoading = ref(false)
const error = ref('')

// 리뷰가 그대로면 다시 분석해도 같은 결과이므로 버튼을 숨긴다.
const canGenerate = computed(
  () => summary.value && reviews.value.length && (!summary.value.summary || summary.value.is_outdated),
)

async function request(method) {
  error.value = ''
  try {
    summary.value = (await api[method](url)).data
  } catch (failure) {
    error.value = errorMessage(failure, '리뷰를 분석하지 못했습니다.')
  }
}

async function generate() {
  if (!requireLogin()) return
  isLoading.value = true
  await request('post')
  isLoading.value = false
}

watch(reviews, () => request('get'), { immediate: true })
</script>

<style scoped>
.ai-review-section {
  margin: 48px 50px;
  padding: 24px;
  background: #1a1a1a;
  border-radius: 8px;
}

.ai-review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.generate-button {
  padding: 8px 16px;
  background: #146b20;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.generate-button:hover:not(:disabled) {
  background: #30a03f;
}

.generate-button:disabled {
  background: #4b5563;
  cursor: not-allowed;
}

.error-state {
  padding: 16px;
  background: #991b1b;
  border-radius: 4px;
  margin-top: 16px;
}

.error-message {
  color: #fee2e2;
}

.summary-container {
  background: #262626;
  border-radius: 6px;
  padding: 24px;
}

.summary-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.review-count {
  font-size: 0.875rem;
  color: #9ca3af;
}

.summary-content {
  margin: 24px 0;
  color: #d1d5db;
  line-height: 1.6;
}

.summary-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 24px;
  padding-top: 16px;
  border-top: 1px solid #374151;
}

.ai-badge {
  background: #1f2937;
  color: #60a5fa;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 500;
}

.generation-time {
  color: #9ca3af;
  font-size: 0.875rem;
}

@media (max-width: 768px) {
  .ai-review-section {
    margin: 24px 20px;
    padding: 16px;
  }

  .ai-review-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }

  .generate-button {
    width: 100%;
  }
}

.ai-review-header h2 {
  margin: 0;
}

.summary-content {
  white-space: pre-line;
  overflow-wrap: anywhere;
}

@media (max-width: 768px) {
  .ai-review-section {
    margin: 24px 0;
  }
}
</style>
