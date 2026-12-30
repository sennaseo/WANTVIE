import { ref } from 'vue'

import { api, errorMessage } from '@/api/client'

/** 게시판 공통 동작. url: theater-reviews/ | tickets/ */
export function usePosts(url) {
  const posts = ref([])
  const total = ref(0)
  const isLoading = ref(false)
  const error = ref('')
  let filters = {}
  let latest = 0

  async function fetchPage(offset) {
    const request = ++latest
    isLoading.value = true
    error.value = ''
    try {
      const { data } = await api.get(url, { params: { ...filters, offset } })
      // 검색어를 빠르게 바꾸면 늦게 온 이전 결과는 버린다.
      if (request !== latest) return
      posts.value = offset ? [...posts.value, ...data.results] : data.results
      total.value = data.count
    } catch (failure) {
      if (request === latest) error.value = errorMessage(failure, '글을 불러오지 못했습니다.')
    } finally {
      if (request === latest) isLoading.value = false
    }
  }

  function load(params = {}) {
    filters = params
    return fetchPage(0)
  }
  const loadMore = () => fetchPage(posts.value.length)

  async function removePost(id) {
    await api.delete(`${url}${id}/`)
    posts.value = posts.value.filter((post) => post.id !== id)
    total.value -= 1
  }

  return { posts, total, isLoading, error, load, loadMore, removePost }
}
