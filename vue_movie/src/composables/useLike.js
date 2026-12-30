import { ref } from 'vue'

import { useLikesStore } from '@/stores/likes'
import { useLogin } from './useLogin'

/** kind: movies | playlists | actors */
export function useLike(kind) {
  const likes = useLikesStore()
  const { requireLogin } = useLogin()
  const pendingId = ref(null)

  const isLiked = (id) => likes.liked[kind].has(id)
  const likeCount = (id, initial = 0) => likes.counts[kind][id] ?? initial

  async function toggleLike(id) {
    if (!requireLogin() || pendingId.value) return
    pendingId.value = id
    try {
      await likes.toggle(kind, id)
    } catch (error) {
      // 토큰이 만료된 경우 로그인 화면으로 보낸다.
      if (error.response?.status === 401) requireLogin()
    } finally {
      pendingId.value = null
    }
  }

  return { isLiked, likeCount, toggleLike, pendingId }
}
