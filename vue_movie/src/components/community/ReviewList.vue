<template>
    <div class="review-list">
      <div v-for="review in reviews" :key="review.id" class="review-item">
        <div class="review-header">
          <h3>{{ review.movieTitle }}</h3>
          <span class="theater">{{ review.theater }}</span>
          <div class="rating">
            ⭐️ {{ review.rating }}/5
          </div>
        </div>
        <p class="content">{{ review.content }}</p>
        <div class="review-footer">
          <span class="author">작성자: {{ review.author }}</span>
          <span class="date">{{ review.date }}</span>
          <button @click="$emit('delete-review', review.id)" class="delete-btn">삭제</button>
        </div>
      </div>
    </div>
  </template>
  
  <script>
  export default {
    name: 'ReviewList',
    props: {
      reviews: {
        type: Array,
        required: true
      }
    }
  }
  </script>
  
  <style scoped>
  .review-list {
    display: flex;
    flex-direction: column;
    gap: 20px;
  }
  
  .review-item {
    border: 1px solid #ddd;
    border-radius: 8px;
    padding: 15px;
    background-color: #fff;
  }
  
  .review-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
  }
  
  .theater {
    color: #666;
  }
  
  .rating {
    color: #f8c51d;
  }
  
  .content {
    margin: 10px 0;
  }
  
  .review-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    color: #666;
    font-size: 0.9em;
  }
  
  .delete-btn {
    background-color: #ff4444;
    padding: 4px 8px;
    font-size: 0.8em;
  }
  
  .delete-btn:hover {
    background-color: #cc0000;
  }
  </style>
  