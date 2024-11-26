<template>
    <div class="ticket-list">
      <div v-for="post in posts" :key="post.id" 
           :class="['ticket-item', { 'completed': post.status === 'completed' }]">
        <div class="status-badge" :class="post.category">
          {{ getCategoryLabel(post.category) }}
        </div>
        <div class="ticket-content">
          <div class="ticket-header">
            <h3>{{ post.movieTitle }}</h3>
            <span class="theater">{{ post.theater }}</span>
          </div>
          <div class="ticket-details">
            <p>상영일시: {{ post.showingDate }} {{ post.showingTime }}</p>
            <p>좌석: {{ post.seats }}</p>
            <p>가격: {{ post.price.toLocaleString() }}원</p>
          </div>
          <p class="description">{{ post.description }}</p>
          <div class="ticket-footer">
            <span>연락처: {{ post.contact }}</span>
            <span>작성자: {{ post.author }}</span>
            <span>등록일: {{ post.createdAt }}</span>
          </div>
        </div>
        <div class="action-buttons">
          <button v-if="post.status === 'active'"
                  @click="$emit('mark-completed', post.id)"
                  class="complete-btn">
            거래완료
          </button>
          <button @click="$emit('delete-post', post.id)" 
                  class="delete-btn">
            삭제
          </button>
        </div>
      </div>
    </div>
  </template>
  
  <script>
  export default {
    name: 'TicketList',
    props: {
      posts: {
        type: Array,
        required: true
      }
    },
    setup() {
      const getCategoryLabel = (category) => {
        const labels = {
          exchange: '교환',
          transfer: '양도',
          cancel: '취소매칭'
        }
        return labels[category]
      }
  
      return {
        getCategoryLabel
      }
    }
  }
  </script>
  
  <style scoped>
  .ticket-list {
    display: flex;
    flex-direction: column;
    gap: 20px;
  }
  
  .ticket-item {
    border: 1px solid #ddd;
    border-radius: 8px;
    padding: 20px;
    background-color: #fff;
    position: relative;
  }
  
  .ticket-item.completed {
    opacity: 0.7;
  }
  
  .status-badge {
    position: absolute;
    top: -10px;
    right: 20px;
    padding: 5px 15px;
    border-radius: 15px;
    color: white;
    font-weight: bold;
  }
  
  .status-badge.exchange { background-color: #2196F3; }
  .status-badge.transfer { background-color: #4CAF50; }
  .status-badge.cancel { background-color: #FF5722; }
  
  .ticket-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 15px;
  }
  
  .ticket-details {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    margin: 10px 0;
  }
  
  .description {
    margin: 15px 0;
    color: #666;
  }
  
  .ticket-footer {
    display: flex;
    justify-content: space-between;
    color: #666;
    font-size: 0.9em;
    margin-top: 15px;
  }
  
  .action-buttons {
    margin-top: 15px;
    display: flex;
    gap: 10px;
    justify-content: flex-end;
  }
  
  .complete-btn {
    background-color: #4CAF50;
  }
  
  .delete-btn {
    background-color: #ff4444;
  }
  
  button {
    padding: 5px 15px;
    border: none;
    border-radius: 4px;
    color: white;
    cursor: pointer;
  }
  
  button:hover {
    opacity: 0.9;
  }
  </style>
  