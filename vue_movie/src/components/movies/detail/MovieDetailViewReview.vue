<template>
  <form class="review-section" @submit.prevent="submit">
    <div class="review-box">
      <div class="rating-stars" role="group" aria-label="별점">
        <button
          v-for="star in 5"
          :key="star"
          type="button"
          class="star"
          :class="{ selected: star <= form.rank }"
          :aria-label="`${star}점`"
          :aria-pressed="star === form.rank"
          @click="form.rank = star"
        >
          {{ star <= form.rank ? '★' : '☆' }}
        </button>
      </div>
      <div class="input-box">
        <input v-model.trim="form.content" class="review-input" placeholder="영화 어떠셨나요?" aria-label="리뷰 내용" maxlength="2000">
        <button class="submit-button" :disabled="!form.content || !form.rank || isSaving">
          {{ review ? '수정' : '작성' }}
        </button>
      </div>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
    </div>
  </form>
</template>

<script setup>
import { reactive, ref } from 'vue'

import { errorMessage } from '@/api/client'
import { useReviewStore } from '@/stores/review'

const props = defineProps({ review: { type: Object, default: null } })
const emit = defineEmits(['done'])

const store = useReviewStore()
const form = reactive({ rank: props.review?.rank ?? 0, content: props.review?.content ?? '' })
const isSaving = ref(false)
const error = ref('')

async function submit() {
  isSaving.value = true
  error.value = ''
  try {
    await store.saveReview(form, props.review?.id)
    emit('done')
  } catch (failure) {
    error.value = errorMessage(failure, '리뷰를 저장하지 못했습니다.')
  } finally {
    isSaving.value = false
  }
}
</script>

<style scoped>
.review-section {
  color: #fff;
  padding: 16px 0;
}

.review-box {
  background: #1a1a1a;
  border-radius: 8px;
  padding: 16px;
}

.rating-stars {
  margin-bottom: 12px;
  display: flex;
  gap: 4px;
}

.star {
  color: #666;
  font-size: 24px;
  cursor: pointer;
  transition: color 0.2s ease;
  user-select: none;
}

.star:hover,
.star.selected {
  color: #ffd700;
}

.input-box {
  background: #262626;
  border-radius: 4px;
  padding: 8px 12px;
  display: flex;
  gap: 8px;
  align-items: center;
}

.review-input {
  flex: 1;
  background: transparent;
  border: none;
  color: #fff;
  font-size: 14px;
  padding: 8px 0;
}

.review-input:focus {
  outline: none;
}

.review-input::placeholder {
  color: #666;
}

.submit-button {
  background: #333;
  border: none;
  color: #fff;
  font-size: 14px;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.submit-button:hover:not(:disabled) {
  background: #444;
}

.submit-button:disabled {
  background: #2a2a2a;
  color: #666;
  cursor: not-allowed;
}

/* Handle input autofill */
.review-input:-webkit-autofill,
.review-input:-webkit-autofill:hover,
.review-input:-webkit-autofill:focus {
  -webkit-text-fill-color: #fff;
  -webkit-box-shadow: 0 0 0px 1000px #262626 inset;
  transition: background-color 5000s ease-in-out 0s;
}

.star {
  padding: 0;
  border: 0;
  background: none;
}

.review-input {
  min-width: 0;
}

.error {
  margin: 12px 0 0;
  color: #ff7b7b;
  font-size: 14px;
}
</style>
