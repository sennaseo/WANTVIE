import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

import { api, setToken, token } from '@/api/client'

export const useAccountStore = defineStore('account', () => {
  const profile = ref(null)
  const isLogin = computed(() => !!token.value)
  const user = computed(() => (isLogin.value ? profile.value : null))

  async function fetchUser() {
    if (!isLogin.value) return
    const { data } = await api.get('auth/user/')
    profile.value = { id: data.pk, username: data.username }
  }

  async function start(request) {
    // 만료된 토큰이 남아 있으면 로그인 요청도 거절되므로 먼저 지운다.
    setToken(null)
    const { data } = await request()
    setToken(data.key)
    await fetchUser()
  }

  const logIn = (form) => start(() => api.post('auth/login/', form))
  const signUp = (form) => start(() => api.post('auth/signup/', form))
  const logInAsGuest = () => start(() => api.post('guest/'))

  async function logOut() {
    await api.post('auth/logout/').catch(() => {})
    setToken(null)
  }

  return { user, isLogin, fetchUser, logIn, signUp, logInAsGuest, logOut }
})
