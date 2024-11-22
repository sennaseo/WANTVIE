import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import axios from 'axios'
import router from '@/router'
import { useAccountStore } from './account' 

export const useReviewStore = defineStore('review', () => {
  const reviews = ref([])
  const comments = ref([])
  const API_URL = 'http://127.0.0.1:8000'
  const accountStore = useAccountStore()

  const getHeaders = () => {
    return {
      Authorization: `Token ${accountStore.token}`
    }
  }

  // 리뷰 목록 조회
  const getReviews = (movieId) => {
    axios({
      method: 'GET',
      url: `${API_URL}/api/v1/movies/${movieId}/reviews_comments/`,
      headers: getHeaders()
    })
      .then((res) => {
        reviews.value = res.data.reviews
        comments.value = res.data.comments
        console.log('리뷰 데이터:', res.data)
      })
      .catch((err) => {
        console.log('리뷰 조회 에러:', err.response)
      })
  }
 
  // 리뷰 생성
  const createReview = (movieId, reviewData) => {
    axios({
      method: 'POST',
      url: `${API_URL}/api/v1/movies/${movieId}/create_review/`,  // URL 수정
      data: reviewData,
      headers: getHeaders()
    })
      .then((res) => {
        console.log('리뷰 생성 성공:', res.data)
        getReviews(movieId)
      })
      .catch((err) => {
        console.log('리뷰 생성 에러:', err.response)
      })
  }
 
  // 리뷰 수정  
  const updateReview = (reviewId, reviewData, movieId) => {
    if (!reviewId) {
      console.error('리뷰 ID가 없습니다')
      return
    }
    axios({
      method: 'PUT', 
      url: `${API_URL}/api/v1/reviews/${reviewId}/`,  // URL 수정
      data: reviewData,
      headers: getHeaders()
    })
      .then((res) => {
        console.log('리뷰 수정 성공:', res.data)
        getReviews(movieId)
      })
      .catch((err) => {
        console.log('리뷰 수정 에러:', err.response)
      })
  }
 
  // 리뷰 삭제
  const deleteReview = (reviewId, movieId) => {
    if (!reviewId) {
      console.error('리뷰 ID가 없습니다')
      return
    }
    axios({
      method: 'DELETE',
      url: `${API_URL}/api/v1/reviews/${reviewId}/`,  // URL 수정
      headers: getHeaders()
    })
      .then(() => {
        console.log('리뷰 삭제 성공')
        getReviews(movieId)
      })
      .catch((err) => {
        console.log('리뷰 삭제 에러:', err.response?.data || err)
      })
  }
 
  return { 
    API_URL,
    reviews,
    comments,
    getReviews,
    createReview,
    updateReview, 
    deleteReview
  }
}, {persist: true})