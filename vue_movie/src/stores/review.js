import { defineStore } from 'pinia'
import { ref } from 'vue'

import { api } from '@/api/client'

/** 지금 보고 있는 영화의 리뷰와 댓글. */
export const useReviewStore = defineStore('review', () => {
  const movieId = ref(null)
  const reviews = ref([])

  async function load(id = movieId.value) {
    if (id !== movieId.value) reviews.value = []
    movieId.value = id
    const { data } = await api.get(`movies/${id}/reviews_comments/`)
    // 응답을 기다리는 동안 다른 영화로 이동했다면 버린다.
    if (id === movieId.value) reviews.value = data.reviews
  }

  async function change(request) {
    await request
    await load()
  }

  const saveReview = (form, id) =>
    change(id ? api.patch(`reviews/${id}/`, form) : api.post(`movies/${movieId.value}/create_review/`, form))
  const removeReview = (id) => change(api.delete(`reviews/${id}/`))
  const saveComment = (reviewId, content, id) =>
    change(id ? api.patch(`comments/${id}/`, { content }) : api.post(`reviews/${reviewId}/create_comment/`, { content }))
  const removeComment = (id) => change(api.delete(`comments/${id}/`))

  return { movieId, reviews, load, saveReview, removeReview, saveComment, removeComment }
})
