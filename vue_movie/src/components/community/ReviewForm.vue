// src/components/ReviewForm.vue
<template>
  <div class="review-form">
    <h2>새 리뷰 작성</h2>
    <form @submit.prevent="submitReview">
      <div class="form-group">
        <label>영화 제목</label>
        <input v-model="reviewData.movieTitle" required>
      </div>

      <div class="form-group">
        <label>극장</label>
        <input v-model="reviewData.theater" required>
      </div>

      <div class="form-group">
        <label>평점</label>
        <select v-model="reviewData.rating" required>
          <option v-for="n in 5" :key="n" :value="n">{{ n }}</option>
        </select>
      </div>

      <div class="form-group">
        <label>리뷰 내용</label>
        <textarea v-model="reviewData.content" required></textarea>
      </div>

      <div class="form-group">
        <label>작성자</label>
        <input v-model="reviewData.author" required>
      </div>

      <button type="submit">리뷰 등록</button>
    </form>
  </div>
</template>

<script>
import { reactive } from 'vue'

export default {
  name: 'ReviewForm',
  emits: ['add-review'],
  setup(props, { emit }) {
    const reviewData = reactive({
      movieTitle: '',
      theater: '',
      rating: 5,
      content: '',
      author: ''
    })

    const submitReview = () => {
      emit('add-review', { ...reviewData })
      
      // 폼 초기화
      reviewData.movieTitle = ''
      reviewData.theater = ''
      reviewData.rating = 5
      reviewData.content = ''
      reviewData.author = ''
    }

    return {
      reviewData,
      submitReview
    }
  }
}
</script>

<style scoped>
.review-form {
  max-width: 600px;
  margin: 0 auto;
}

.form-group {
  margin-bottom: 20px;
}

label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
}

input, select, textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

textarea {
  height: 100px;
  resize: vertical;
}

button {
  width: 100%;
  padding: 10px;
  background-color: #4CAF50;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1.1em;
}

button:hover {
  background-color: #45a049;
}
</style>