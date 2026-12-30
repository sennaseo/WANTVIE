import { defineStore } from 'pinia'
import { reactive, watch } from 'vue'

import { api, token } from '@/api/client'

/** 영화, 플레이리스트, 배우의 좋아요 상태. 로그인하면 불러오고 로그아웃하면 비운다. */
export const useLikesStore = defineStore('likes', () => {
  const liked = reactive({ movies: new Set(), playlists: new Set(), actors: new Set() })
  // 누른 뒤 서버가 알려 준 최신 개수
  const counts = reactive({ movies: {}, playlists: {}, actors: {} })

  watch(
    token,
    (current) => {
      for (const kind of Object.keys(liked)) {
        liked[kind].clear()
        if (!current) continue
        api
          .get(`${kind}/liked/`)
          .then(({ data }) => {
            if (token.value !== current) return
            data[kind].forEach((item) => liked[kind].add(item.id))
          })
          .catch(() => {})
      }
    },
    { immediate: true },
  )

  async function toggle(kind, id) {
    const { data } = await api.post(`${kind}/${id}/like/`)
    liked[kind][data.is_liked ? 'add' : 'delete'](id)
    counts[kind][id] = data.like_count
  }

  return { liked, counts, toggle }
})
