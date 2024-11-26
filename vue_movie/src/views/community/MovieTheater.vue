// src/App.vue
<template>
  <div class="Cinema-container">
    <header class="Cinema-header">
      <h1>영화관 리뷰 게시판</h1>
      <nav>
        <button @click="currentView = 'list'">리뷰 목록</button>
        <button @click="currentView = 'write'">리뷰 작성</button>
      </nav>
    </header>

    <review-list v-if="currentView === 'list'" 
      :reviews="reviews"
      @delete-review="deleteReview"
    />
    <review-form v-else
      @add-review="addReview"
    />
  </div>
</template>

<script>
import { ref } from 'vue'
import ReviewList from '@/components/community/ReviewList.vue'
import ReviewForm from '@/components/community/ReviewForm.vue'

export default {
  name: 'App',
  components: {
    ReviewList,
    ReviewForm
  },
  setup() {
    const currentView = ref('list')
    const reviews = ref([
      {
        id: 1,
        movieTitle: '인터스텔라',
        theater: 'CGV 강남',
        rating: 5,
        content: '편안하고 조용한 좋은 좌석...',
        author: '영화팬1',
        date: '2024-03-15'
      },
      // 초기 더미 데이터
    ])

    const addReview = (newReview) => {
      reviews.value.push({
        id: reviews.value.length + 1,
        ...newReview,
        date: new Date().toISOString().split('T')[0]
      })
      currentView.value = 'list'
    }

    const deleteReview = (id) => {
      reviews.value = reviews.value.filter(review => review.id !== id)
    }

    return {
      currentView,
      reviews,
      addReview,
      deleteReview
    }
  }
}
</script>

<style>
.Cinema-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.Cinema-header {
  margin-bottom: 30px;
  text-align: center;
}

nav {
  margin-top: 20px;
}

button {
  margin: 0 10px;
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  background-color: #4CAF50;
  color: white;
  cursor: pointer;
}

button:hover {
  background-color: #45a049;
}
</style>

