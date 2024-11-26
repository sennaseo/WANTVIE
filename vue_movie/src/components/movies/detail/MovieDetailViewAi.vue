<template>
    <section class="ai-review-section">
      <div class="ai-review-header">
        <h2>AI 리뷰 분석</h2>
        <button 
          @click="generateSummary" 
          :disabled="isLoading"
          class="generate-button"
        >
          {{ isLoading ? '분석중...' : '리뷰 분석하기' }}
        </button>
      </div>
  
      <!-- 로딩 상태 -->
      <div v-if="isLoading" class="loading-state">
        <div class="ai-loader"></div>
        <p>AI가 리뷰를 분석하고 있습니다...</p>
      </div>
  
      <!-- 에러 상태 -->
      <div v-if="error" class="error-state">
        <p class="error-message">{{ error }}</p>
      </div>
  
      <!-- 분석 결과 -->
      <div v-if="summary" class="summary-container">
        <div class="summary-header">
          <h3>{{ summary.movie_title }}</h3>
          <span class="review-count">총 {{ summary.review_count }}개의 리뷰 분석</span>
        </div>
        
        <div class="summary-content">
          <div v-html="formattedSummary" class="formatted-summary"></div>
        </div>
        
        <div class="summary-footer">
          <span class="ai-badge">AI 분석</span>
          <span class="generation-time">
            {{ new Date().toLocaleDateString('ko-KR') }} 생성
          </span>
        </div>
      </div>
    </section>
  </template>
  
  <script setup>
  import { ref, computed } from 'vue'
  import { useRoute } from 'vue-router'
  import axios from 'axios'
  
  const route = useRoute()
  const summary = ref(null)
  const isLoading = ref(false)
  const error = ref(null)
  
  // 마크다운 형식의 불릿 포인트를 HTML로 변환
  const formattedSummary = computed(() => {
    if (!summary.value?.summary) return ''
    return summary.value.summary
      .split('\n')
      .map(line => {
        if (line.startsWith('•')) {
          return `<div class="summary-point">${line}</div>`
        }
        return `<p>${line}</p>`
      })
      .join('')
  })
  
  // AI 리뷰 요약 생성 요청
  const generateSummary = async () => {
    try {
      isLoading.value = true
      error.value = null
      
      const response = await axios.post(
        `/api/v1/movies/${route.params.id}/generate_review_summary_api/`
      )
      
      summary.value = response.data
    } catch (err) {
      error.value = err.response?.data?.error || '리뷰 분석 중 오류가 발생했습니다.'
      console.error('AI 리뷰 분석 오류:', err)
    } finally {
      isLoading.value = false
    }
  }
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
    background: #2563eb;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    transition: background-color 0.3s;
  }
  
  .generate-button:hover:not(:disabled) {
    background: #1d4ed8;
  }
  
  .generate-button:disabled {
    background: #4b5563;
    cursor: not-allowed;
  }
  
  .loading-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 32px;
    color: #9ca3af;
  }
  
  .ai-loader {
    width: 40px;
    height: 40px;
    border: 3px solid #2563eb;
    border-radius: 50%;
    border-top-color: transparent;
    animation: spin 1s linear infinite;
    margin-bottom: 16px;
  }
  
  @keyframes spin {
    to { transform: rotate(360deg); }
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
  
  .summary-header h3 {
    font-size: 1.25rem;
    font-weight: 600;
    color: #e5e7eb;
    margin: 0;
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
  
  .summary-point {
    margin: 12px 0;
    padding-left: 24px;
    position: relative;
  }
  
  .summary-point::before {
    content: "•";
    position: absolute;
    left: 8px;
    color: #2563eb;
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
  </style>