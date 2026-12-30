import axios from 'axios'
import { ref } from 'vue'

const TOKEN_KEY = 'token'

export const token = ref(localStorage.getItem(TOKEN_KEY))

export function setToken(value) {
  token.value = value
  if (value) localStorage.setItem(TOKEN_KEY, value)
  else localStorage.removeItem(TOKEN_KEY)
}

export const api = axios.create({ baseURL: '/api/v1/', timeout: 60_000 })

api.interceptors.request.use((config) => {
  if (token.value) config.headers.Authorization = `Token ${token.value}`
  return config
})

// 토큰이 만료되면 로그아웃 상태로 바꾸고, 조회 요청은 비로그인으로 한 번 더 보낸다.
api.interceptors.response.use(undefined, (error) => {
  const { config, response } = error
  const sent = config?.headers?.Authorization
  if (response?.status === 401 && sent) {
    // 그사이 새로 로그인했다면 새 토큰은 지우지 않는다.
    if (sent === `Token ${token.value}`) setToken(null)
    if (config.method === 'get') {
      delete config.headers.Authorization
      return api.request(config)
    }
  }
  return Promise.reject(error)
})

/** 서버가 보낸 안내 문구를 꺼낸다. */
export function errorMessage(error, fallback = '요청을 처리하지 못했습니다.') {
  const { status, data } = error.response ?? {}
  if (status === 401) return '로그인이 필요합니다.'
  if (status === 429) return '요청이 많습니다. 잠시 후 다시 시도해 주세요.'
  if (!data || typeof data !== 'object') return fallback
  return data.detail ?? Object.values(data).flat().find((text) => typeof text === 'string') ?? fallback
}
