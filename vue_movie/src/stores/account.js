import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import axios from 'axios'
import router from '@/router'

export const useAccountStore = defineStore('account', () => {
  const API_URL = 'http://127.0.0.1:8000'
  const token = ref(null)
  const isLogin = computed(() => {
    return token.value !== null
  })

  const signUp = function(payload) {
    const username = payload.username
    const password1 = payload.password1
    const password2 = payload.password2

    axios({
      method: 'post',
      url: `${API_URL}/accounts/signup/`,
      data: {
        username, password1, password2
      }
    })
    .then(res => {
      console.log('회원가입이 완료되었습니다.')
      const password = password1
      logIn({username, password})
    })
    .catch(err => {
      console.error('회원가입 에러:', err.response?.data || err.message)
    })
  }

  const logIn = function(payload) {
    const username = payload.username
    const password = payload.password

    axios({
      method: 'post',
      url: `${API_URL}/accounts/login/`,
      data: {
        username, password
      }
    })
    .then(res => {
      token.value = res.data.key
      // 토큰을 localStorage에도 저장
      localStorage.setItem('token', res.data.key)
      router.push({name: 'MainView'})
      console.log('로그인 성공')
    })
    .catch(err => {
      console.error('로그인 에러:', err.response?.data || err.message)
    })
  }

  const logOut = async function() {
    try {
      // 로그아웃 요청 전에 토큰이 있는지 확인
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

      // 로그아웃 성공 시 상태 초기화
      token.value = null
      localStorage.removeItem('token') // localStorage의 토큰도 제거
      router.push({ name: 'MainView' })
      console.log('로그아웃 되었습니다.')
    } catch (err) {
      console.error('로그아웃 에러:', err.response?.data || err.message)
      
      // 에러가 발생하더라도 클라이언트 측 토큰은 제거
      token.value = null
      localStorage.removeItem('token')
    }
  }

  // 초기화 시 localStorage에서 토큰 복구
  const initializeStore = () => {
    const savedToken = localStorage.getItem('token')
    if (savedToken) {
      token.value = savedToken
    }
  }


  return { logOut, isLogin, signUp, logIn, token, API_URL }
}, {persist: true})
