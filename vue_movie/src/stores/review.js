import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import axios from 'axios'
import router from '@/router'
import { useAccountStore } from './account' 

export const useReviewStore = defineStore('review', () => {
  const reviews = ref([])
  const comments = ref([])
  const userReviews = ref([])
  const API_URL = 'http://127.0.0.1:8000'
  const accountStore = useAccountStore()

  // 초기 상태 리셋 함수 추가
  const resetState = () => {
    reviews.value = []
    comments.value = []
  }

  // axios 인터셉터 설정
  axios.interceptors.response.use(
    response => response,
    error => {
      if (error.response?.status === 401) {
        accountStore.token = null
        router.push('/login')
      }
      return Promise.reject(error)
    }
  )  

  // API 헤더 설정
  const getHeaders = () => {
    const token = accountStore.token
    if (!token) {
      throw new Error('인증 토큰이 없습니다.')
    }
    return {
      Authorization: `Token ${token}`
    }
  }


  // 리뷰 및 댓글 목록 조회
  const getReviews = async (movieId) => {
    if (!movieId) return

    try {
      const response = await axios({
        method: 'GET',
        url: `${API_URL}/api/v1/movies/${movieId}/reviews_comments/`,
        headers: getHeaders()
      })
      
      if (response.data.reviews && Array.isArray(response.data.reviews)) {
        reviews.value = response.data.reviews
        console.log('Reviews loaded:', reviews.value)
        
        // 리뷰의 댓글 가져오기
        await refreshComments()
      }
    } catch (err) {
      console.error('Reviews fetch error:', err.response || err)
      reviews.value = []
    }
  }

  // 프로필에서 유저 리뷰 가져오기
  // 사용자의 리뷰 목록 조회
  const getUserReviews = async () => {
    try {
      const response = await axios({
        method: 'GET',
        url: `${API_URL}/api/v1/user/reviews_comments/`,
        headers: getHeaders()
      })
      
      if (response.data?.reviews && Array.isArray(response.data.reviews)) {
        userReviews.value = response.data.reviews
        console.log('User reviews loaded:', userReviews.value)
      }
      return response.data.reviews
    } catch (err) {
      console.error('User reviews fetch error:', err.response || err)
      userReviews.value = []
      throw err
    }
  }


  const refreshComments = async () => {
    try {
      const response = await axios({
        method: 'GET',
        url: `${API_URL}/api/v1/user/reviews_comments/`,
        headers: getHeaders()
      })

      if (response.data.comments) {
        // 댓글을 리뷰 ID별로 그룹화
        const commentsByReview = {}
        response.data.comments.forEach(comment => {
          if (!commentsByReview[comment.review]) {
            commentsByReview[comment.review] = []
          }
          commentsByReview[comment.review].push(comment)
        })
        comments.value = commentsByReview
        console.log('Comments grouped by review:', comments.value)
      }
    } catch (err) {
      console.error('Comments fetch error:', err.response || err)
      comments.value = {}
    }
  }



  // 특정 리뷰의 댓글 조회
  const getReviewComments = computed(() => (reviewId) => {
    return comments.value[reviewId] || []
  })

  // 리뷰 생성
  const createReview = async (movieId, reviewData) => {
    try {
      const response = await axios({
        method: 'POST',
        url: `${API_URL}/api/v1/movies/${movieId}/create_review/`,
        data: {
          content: reviewData.content,
          rank: reviewData.rating,
        },
        headers: getHeaders()
      })
      
      await getReviews(movieId)
      return response.data
    } catch (err) {
      console.error('Review creation error:', err.response || err)
      throw err
    }
  }
  // 리뷰 수정  
  const updateReview = async (reviewId, reviewData, movieId) => {
    try {
      console.log('Updating review:', { reviewId, reviewData, movieId })
      const response = await axios({
        method: 'PUT',
        url: `${API_URL}/api/v1/reviews/${reviewId}/`,
        data: {
          content: reviewData.content,
          rank: reviewData.rank
        },
        headers: getHeaders()
      })
      
      console.log('Review updated successfully:', response.data)
      await getReviews(movieId)
      return response.data
    } catch (err) {
      console.error('Review update error:', err.response?.data || err)
      throw err
    }
  }
  // 리뷰 삭제
  const deleteReview = async (reviewId, movieId) => {
    try {
      console.log('Deleting review:', reviewId)
      await axios({
        method: 'DELETE',
        url: `${API_URL}/api/v1/reviews/${reviewId}/`,
        headers: getHeaders()
      })
      
      console.log('Review deleted successfully')
      await getReviews(movieId)
    } catch (err) {
      console.error('Review deletion error:', err.response?.data || err)
      throw err
    }
  }
 
  // 댓글 생성
  const createComment = async (reviewId, content) => {
    try {
      const response = await axios({
        method: 'POST',
        url: `${API_URL}/api/v1/reviews/${reviewId}/create_comment/`,
        data: { content },
        headers: getHeaders()
      })

      console.log('Comment created:', response.data)
      
      // 댓글 목록 새로고침
      await refreshComments()

      return response.data
    } catch (err) {
      console.error('Comment creation error:', err.response || err)
      throw err
    }
  }

  // 댓글 수정
  const updateComment = async (commentId, content) => {
    try {
      const response = await axios({
        method: 'PUT',
        url: `${API_URL}/api/v1/comments/${commentId}/`,
        data: { content },
        headers: getHeaders()
      })

      console.log('Comment updated:', response.data)
      
      // 댓글 목록 새로고침
      await refreshComments()

      return response.data
    } catch (err) {
      console.error('Comment update error:', err.response || err)
      throw err
    }
  }

    // 댓글 삭제
  const deleteComment = async (commentId) => {
    try {
      console.log('Deleting comment:', commentId)
      
      const response = await axios({
        method: 'DELETE',
        url: `${API_URL}/api/v1/comments/${commentId}/`,
        headers: getHeaders()
      })

      console.log('Comment deleted')
      
      // 댓글 목록 새로고침
      await refreshComments()

      return response.data
    } catch (err) {
      console.error('Comment deletion error:', err.response || err)
      throw err
    }
  }

  return { 
    API_URL,
    reviews,
    comments,
    getReviews,
    getReviewComments,
    createReview,
    updateReview, 
    deleteReview,
    createComment,
    updateComment,
    deleteComment,
    resetState,
    userReviews,
    getUserReviews,
  }
}, {persist: true})