<template>
    <div class="ticket-board">
      <header>
        <h1>영화티켓 교환/양도/취소 게시판</h1>
        <nav>
          <button @click="currentView = 'list'">게시글 목록</button>
          <button @click="currentView = 'write'">게시글 작성</button>
        </nav>
      </header>
  
      <div class="filter-section">
        <select v-model="selectedCategory">
          <option value="all">전체</option>
          <option value="exchange">교환</option>
          <option value="transfer">양도</option>
          <option value="cancel">취소매칭</option>
        </select>
        <div class="search-box">
          <input type="text" v-model="searchTerm" placeholder="영화명으로 검색">
        </div>
      </div>
  
      <ticket-list 
        v-if="currentView === 'list'"
        :posts="filteredPosts"
        @delete-post="deletePost"
        @mark-completed="markAsCompleted"
      />
      <ticket-form 
        v-else
        @add-post="addPost"
      />
    </div>
  </template>
  
  <script>
  import { ref, computed } from 'vue'
  import TicketList from '@/components/community/TicketList.vue'
  import TicketForm from '@/components/community/TicketForm.vue'
  
  export default {
    name: 'TicketBoard',
    components: {
      TicketList,
      TicketForm
    },
    setup() {
      const currentView = ref('list')
      const selectedCategory = ref('all')
      const searchTerm = ref('')
      
      const posts = ref([
        {
          id: 1,
          category: 'exchange',
          movieTitle: '듄: 파트2',
          theater: 'CGV 용산',
          showingDate: '2024-03-20',
          showingTime: '19:30',
          seats: 'J12, J13',
          price: 15000,
          description: 'CGV 용산 19:30 2장 교환희망, 다른 시간대로 교환원합니다.',
          contact: '010-****-5678',
          author: '티켓매니아',
          status: 'active',
          createdAt: '2024-03-15'
        },
        // 더미 데이터
      ])
  
      const filteredPosts = computed(() => {
        let filtered = posts.value
        
        if (selectedCategory.value !== 'all') {
          filtered = filtered.filter(post => post.category === selectedCategory.value)
        }
        
        if (searchTerm.value) {
          const term = searchTerm.value.toLowerCase()
          filtered = filtered.filter(post => 
            post.movieTitle.toLowerCase().includes(term)
          )
        }
        
        return filtered
      })
  
      const addPost = (newPost) => {
        posts.value.push({
          id: posts.value.length + 1,
          ...newPost,
          status: 'active',
          createdAt: new Date().toISOString().split('T')[0]
        })
        currentView.value = 'list'
      }
  
      const deletePost = (id) => {
        posts.value = posts.value.filter(post => post.id !== id)
      }
  
      const markAsCompleted = (id) => {
        const post = posts.value.find(p => p.id === id)
        if (post) {
          post.status = 'completed'
        }
      }
  
      return {
        currentView,
        selectedCategory,
        searchTerm,
        posts,
        filteredPosts,
        addPost,
        deletePost,
        markAsCompleted
      }
    }
  }
  </script>
  
  <style>
  .ticket-board {
    max-width: 900px;
    margin: 0 auto;
    padding: 20px;
  }
  
  .filter-section {
    display: flex;
    gap: 20px;
    margin: 20px 0;
  }
  
  select, input {
    padding: 8px;
    border: 1px solid #ddd;
    border-radius: 4px;
  }
  
  .search-box {
    flex-grow: 1;
  }
  
  .search-box input {
    width: 100%;
  }
  </style>