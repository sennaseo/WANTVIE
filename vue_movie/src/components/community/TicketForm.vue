<template>
    <div class="ticket-form">
      <h2>게시글 작성</h2>
      <form @submit.prevent="submitPost">
        <div class="form-group">
          <label>카테고리</label>
          <select v-model="postData.category" required>
            <option value="exchange">교환</option>
            <option value="transfer">양도</option>
            <option value="cancel">취소매칭</option>
          </select>
        </div>
  
        <div class="form-group">
          <label>영화 제목</label>
          <input v-model="postData.movieTitle" required>
        </div>
  
        <div class="form-group">
          <label>극장</label>
          <input v-model="postData.theater" required>
        </div>
  
        <div class="form-row">
          <div class="form-group">
            <label>상영 날짜</label>
            <input type="date" v-model="postData.showingDate" required>
          </div>
  
          <div class="form-group">
            <label>상영 시간</label>
            <input type="time" v-model="postData.showingTime" required>
          </div>
        </div>
  
        <div class="form-row">
          <div class="form-group">
            <label>좌석</label>
            <input v-model="postData.seats" placeholder="예: A1, A2" required>
          </div>
  
          <div class="form-group">
            <label>가격</label>
            <input type="number" v-model="postData.price" required>
          </div>
        </div>
  
        <div class="form-group">
          <label>상세 내용</label>
          <textarea v-model="postData.description" required></textarea>
        </div>
  
        <div class="form-row">
          <div class="form-group">
            <label>연락처</label>
            <input v-model="postData.contact" required>
          </div>
  
          <div class="form-group">
            <label>작성자</label>
            <input v-model="postData.author" required>
          </div>
        </div>
  
        <button type="submit">게시글 등록</button>
      </form>
    </div>
  </template>
  
  <script>
  import { reactive } from 'vue'
  
  export default {
    name: 'TicketForm',
    emits: ['add-post'],
    setup(props, { emit }) {
      const postData = reactive({
        category: 'exchange',
        movieTitle: '',
        theater: '',
        showingDate: '',
        showingTime: '',
        seats: '',
        price: '',
        description: '',
        contact: '',
        author: ''
      })
  
      const submitPost = () => {
        emit('add-post', { ...postData })
        
        // 폼 초기화
        Object.keys(postData).forEach(key => {
          postData[key] = key === 'category' ? 'exchange' : ''
        })
      }
  
      return {
        postData,
        submitPost
      }
    }
  }
  </script>
  
  <style scoped>
  .ticket-form {
    max-width: 700px;
    margin: 0 auto;
    padding: 20px;
  }
  
  .form-group {
    margin-bottom: 20px;
    width: 100%;
  }
  
  .form-row {
    display: flex;
    gap: 20px;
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
    padding: 12px;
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