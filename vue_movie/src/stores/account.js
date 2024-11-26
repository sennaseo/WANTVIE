import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import axios from 'axios'
import router from '@/router'

export const useAccountStore = defineStore('account', () => {
  const API_URL = 'http://127.0.0.1:8000'
  const token = ref(localStorage.getItem('token') || null)
  const currentUser = ref(null)


  // 로그인 상태 확인
  const isLogin = computed(() => {
    return token.value !== null
  })

  // axios 인터셉터 설정
  axios.interceptors.request.use(
    config => {
      if (token.value) {
        config.headers.Authorization = `Token ${token.value}`
      }
      return config
    },
    error => {
      return Promise.reject(error)
    }
  )

 // userId를 computed로 제공
 const userId = computed(() => currentUser.value?.pk || currentUser.value?.id)

  // 사용자 정보 가져오기
  const fetchCurrentUser = async () => {
    if (!token.value) return null

    try {
      const response = await axios({
        method: 'GET',
        url: `${API_URL}/accounts/user/`,
        headers: {
          Authorization: `Token ${token.value}`
        }
      })
      
      console.log('User API Response:', response.data)
      
      // 사용자 정보 설정
      currentUser.value = {
        ...response.data,
        // pk나 id가 없는 경우를 위한 기본값
        pk: response.data.pk || response.data.id,
        id: response.data.id || response.data.pk
      }

      console.log('Current user set to:', currentUser.value)
      return currentUser.value
    } catch (err) {
      console.error('Failed to fetch user info:', err)
      return null
    }
  }
  // 회원가입
  const signUp = async function(payload) {
    try {
      const { username, password1, password2 } = payload
      
      const response = await axios({
        method: 'post',
        url: `${API_URL}/accounts/signup/`,
        data: { username, password1, password2 }
      })

      console.log('회원가입이 완료되었습니다.')
      const password = password1
      await logIn({ username, password })
    } catch (err) {
      console.error('회원가입 에러:', err.response?.data || err.message)
      throw err
    }
  }

  // 로그인
  const logIn = async function(payload) {
    try {
      const { username, password } = payload
      
      const response = await axios({
        method: 'post',
        url: `${API_URL}/accounts/login/`,
        data: { username, password }
      })

      token.value = response.data.key
      localStorage.setItem('token', response.data.key)
      
      // 로그인 후 사용자 정보 가져오기
      await fetchCurrentUser()
      
      router.push({ name: 'MainView' })
      console.log('로그인 성공')
    } catch (err) {
      console.error('로그인 에러:', err.response?.data || err.message)
      throw err
    }
  }
  
  // 로그아웃
  const logOut = async function() {
    try {
      if (!token.value) {
        console.log('이미 로그아웃 상태입니다.')
        return
      }

      await axios({
        method: 'post',
        url: `${API_URL}/accounts/logout/`,
        headers: {
          Authorization: `Token ${token.value}`
        }
      })

      token.value = null
      currentUser.value = null
      localStorage.removeItem('token')
      router.push({ name: 'MainView' })
      console.log('로그아웃 되었습니다.')
    } catch (err) {
      console.error('로그아웃 에러:', err.response?.data || err.message)
      
      // 에러가 발생하더라도 클라이언트 측 토큰은 제거
      token.value = null
      currentUser.value = null
      localStorage.removeItem('token')
    }
  }
  // 초기화 시 사용자 정보 가져오기
  const initializeStore = async () => {
    if (token.value) {
      await fetchCurrentUser()
    }
  }

  // 토큰 유효성 검사
  const checkAuth = async () => {
    if (!token.value) return false

    try {
      await fetchUserInfo()
      return true
    } catch (err) {
      return false
    }
  }

  // 스토어 초기화
  initializeStore()

  return { 
    fetchCurrentUser,
    signUp, 
    logIn, 
    logOut, 
    isLogin, 
    token,
    currentUser, 
    API_URL,
    checkAuth 
  }
}, {
  persist: {
    key: 'account-store',
    paths: ['token', 'currentUser']
  }
})