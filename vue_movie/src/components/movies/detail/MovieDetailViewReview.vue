<template>
  <div class="review-section">
    <div class="review-box">
      <div class="rating-stars">
        <span 
          v-for="star in 5" 
          :key="star"
          @click="rating = star"
          class="star"
          :class="{ 'selected': star <= rating }"
        >
          {{ star <= rating ? '★' : '☆' }}
        </span>
      </div>
      <div class="input-box">
        <input 
          type="text" 
          v-model="content" 
          class="review-input"
          placeholder="영화 어떠셨나요?"
          @keyup.enter="submitReview"
        >
        <button 
          class="submit-button" 
          @click="submitReview"
          :disabled="!isValidInput"
        >
          {{ editReview ? '수정' : '작성' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useReviewStore } from '@/stores/review';
import { ref, computed, watch } from 'vue'

const store = useReviewStore()
const props = defineProps({
  movieId: {
    type: [String, Number],
    required: true
  },
  editReview: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['submit'])

const rating = ref(props.editReview?.rank || 0)
const content = ref(props.editReview?.content || '')

// 입력값 유효성 검사
const isValidInput = computed(() => {
  return content.value.trim() && rating.value > 0
})

// editReview props 변경 감지
watch(() => props.editReview, (newVal) => {
  if (newVal) {
    rating.value = newVal.rank || 0
    content.value = newVal.content || ''
  }
})

const submitReview = async () => {
  if (!isValidInput.value) {
    alert('별점과 내용을 모두 입력해주세요.')
    return
  }

  try {
    const reviewData = {
      rank: rating.value,
      content: content.value.trim()
    }

    if (props.editReview) {
      await store.updateReview(props.editReview.id, reviewData, props.movieId)
    } else {
      await store.createReview(props.movieId, reviewData)
    }

    emit('submit')
    rating.value = 0
    content.value = ''
  } catch (error) {
    console.error('리뷰 제출 실패:', error)
    alert('리뷰 작성에 실패했습니다.')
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
</style>