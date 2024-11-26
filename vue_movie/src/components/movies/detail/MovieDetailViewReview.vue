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
          ☆
        </span>
      </div>
      <div class="input-box">
        <input 
          type="text" 
          v-model="content" 
          class="review-input"
          placeholder="리뷰 남기기"
        >
        <button class="submit-button" @click="submitReview">
          {{ editReview ? '수정하기' : '리뷰 남기기' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useReviewStore } from '@/stores/review';
import { ref, watch, onMounted } from 'vue'

const store = useReviewStore()
const props = defineProps({
  modelValue: Boolean,
  movieId: {
    type: [String, Number],
    required: true
  },
  editReview: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['update:modelValue', 'submit'])
const rating = ref(0)
const content = ref('')

// props.editReview 변경 감지
watch(() => props.editReview, (newVal) => {
  if (newVal) {
    rating.value = newVal.rank
    content.value = newVal.content
  }
}, { immediate: true })

// editReview props가 변경될 때 폼 데이터 업데이트
watch(() => props.editReview, (newVal) => {
  if (newVal) {
    rating.value = newVal.rank || 0  // rank로 변경
    content.value = newVal.content || ''
  }
}, { immediate: true })

const resetForm = () => {
  rating.value = 0
  content.value = ''
}

const submitReview = async () => {
  if (!content.value.trim() || !rating.value) {
    alert('별점과 내용을 모두 입력해주세요.')
    return
  }

  try {
    const reviewData = {
      rank: rating.value,  // rating 대신 rank 사용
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
    emit('update:modelValue', false)
  } catch (error) {
    console.error('리뷰 제출 실패:', error)
    alert('리뷰 작성에 실패했습니다.')
  }
}

onMounted(() => {
  if (props.editReview) {
    rating.value = props.editReview.rank || 0  // rank로 변경
    content.value = props.editReview.content || ''
  }
})
</script>

<style scoped>
.review-section {
  color: #fff;
  padding: 16px 0;
}

.review-box {
  background: #1a1a1a;
  border-radius: 4px;
  padding: 16px;
}

.rating-stars {
  margin-bottom: 12px;
}

.star {
  color: #666;
  font-size: 18px;
  cursor: pointer;
  margin-right: 2px;
}

.star.selected {
  color: #ffd700;
}

.input-box {
  background: #262626;
  border-radius: 4px;
  padding: 8px 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.review-input {
  flex: 1;
  background: transparent;
  border: none;
  color: #999;
  font-size: 13px;
  padding: 4px 0;
  margin-right: 8px;
}

.review-input:focus {
  outline: none;
}

.review-input::placeholder {
  color: #666;
}

.submit-button {
  background: none;
  border: none;
  color: #666;
  font-size: 12px;
  cursor: pointer;
  white-space: nowrap;
}

/* Handle input autofill */
.review-input:-webkit-autofill,
.review-input:-webkit-autofill:hover,
.review-input:-webkit-autofill:focus {
  -webkit-text-fill-color: #999;
  -webkit-box-shadow: 0 0 0px 1000px #262626 inset;
  transition: background-color 5000s ease-in-out 0s;
}
</style>