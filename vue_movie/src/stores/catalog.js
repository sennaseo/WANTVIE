import { defineStore } from 'pinia'
import { reactive } from 'vue'

import { api, errorMessage } from '@/api/client'

export const WEATHERS = {
  clear: '맑음',
  clouds: '흐림',
  rain: '비',
  snow: '눈',
  drizzle: '이슬비',
  thunderstorm: '천둥번개',
  mist: '안개',
  dust: '미세먼지',
}

export const GENRES = {
  comedy: ['코미디', 'new_movies/comedy/'],
  romance: ['로맨스', 'new_movies/romance/'],
  action: ['액션', 'new_movies/action/'],
  documentary: ['다큐멘터리', 'new_movies/documentary/'],
  music: ['음악', 'new_movies/music/'],
  drama: ['드라마', 'new_movies/drama/'],
  thriller: ['스릴러/공포', 'new_thriller_movies/'],
  fantasy: ['판타지/SF', 'new_fantasy_movies/'],
  war: ['전쟁/역사', 'new_war_movies/'],
  animation: ['애니메이션', 'new_animation_movies/'],
}

/** 메인 화면의 영화 목록. 주소별로 따로 저장해 한 목록의 오류가 다른 목록에 번지지 않는다. */
export const useCatalogStore = defineStore('catalog', () => {
  const lists = reactive({})

  function load(url, { force = false } = {}) {
    if (lists[url] && !force && !lists[url].error) return lists[url]
    lists[url] ??= { data: null, movies: [], isLoading: false, error: null }
    const list = lists[url]
    list.isLoading = true
    list.error = null
    api
      .get(url)
      .then(({ data }) => Object.assign(list, { data, movies: data.movies ?? [] }))
      .catch((error) => (list.error = errorMessage(error, '영화를 불러오지 못했습니다.')))
      .finally(() => (list.isLoading = false))
    return list
  }

  return { load }
})
