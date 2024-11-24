import { defineStore } from 'pinia'
import axios from 'axios'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    token: null,
    isAuthenticated: false,
    API_URL: 'http://127.0.0.1:8000'
  }),

  actions: {
    // axios 인스턴스 생성
    createAxiosInstance() {
      const instance = axios.create({
        baseURL: this.API_URL,
        withCredentials: true, // 중요: 쿠키 전송을 위해 필요
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': this.getCSRFToken(),
        }
      })

      // 응답 인터셉터 추가
      instance.interceptors.response.use(
        response => response,
        error => {
          if (error.response?.status === 401) {
            this.clearAuth()
          }
          return Promise.reject(error)
        }
      )

      return instance
    },

    // CSRF 토큰 가져오기
    getCSRFToken() {
      const name = 'csrftoken='
      const decodedCookie = decodeURIComponent(document.cookie)
      const cookieArray = decodedCookie.split(';')
      
      for (let cookie of cookieArray) {
        cookie = cookie.trim()
        if (cookie.indexOf(name) === 0) {
          return cookie.substring(name.length, cookie.length)
        }
      }
      return ''
    },

    // 로그인
    async login(credentials) {
      try {
        const instance = this.createAxiosInstance()
        const response = await instance.post('/api/v1/accounts/login/', credentials)
        
        if (response.data.token) {
          this.token = response.data.token
          this.user = response.data.user
          this.isAuthenticated = true
          
          // 토큰을 localStorage에 저장
          localStorage.setItem('token', response.data.token)
        }
        
        return response
      } catch (error) {
        console.error('Login error:', error)
        throw error
      }
    },

    // 로그아웃
    async logout() {
      try {
        const instance = this.createAxiosInstance()
        
        // Django 세션 로그아웃
        await instance.post('/api/v1/accounts/logout/', {}, {
          headers: {
            'X-CSRFToken': this.getCSRFToken()
          }
        })

        // 로컬 상태 및 스토리지 클리어
        this.clearAuth()
        
        // 페이지 리로드
        window.location.href = '/'
      } catch (error) {
        console.error('Logout error:', error)
        // 에러가 발생해도 로컬 데이터는 클리어
        this.clearAuth()
        throw error
      }
    },

    // 강제 로그아웃
    async forceLogout() {
      try {
        const instance = this.createAxiosInstance()
        
        // Django 세션 로그아웃 시도
        await instance.post('/api/v1/accounts/logout/', {}, {
          headers: {
            'X-CSRFToken': this.getCSRFToken()
          }
        })
      } catch (error) {
        console.error('Force logout error:', error)
      } finally {
        // 로컬 상태 클리어
        this.clearAuth()
        
        // 모든 쿠키 삭제
        document.cookie.split(';').forEach(cookie => {
          document.cookie = cookie
            .replace(/^ +/, '')
            .replace(/=.*/, `=;expires=${new Date(0).toUTCString()};path=/;domain=${window.location.hostname}`)
        })
        
        // localStorage 클리어
        localStorage.clear()
        
        // sessionStorage 클리어
        sessionStorage.clear()
        
        // 페이지 리로드
        window.location.reload()
      }
    },

    // 인증 상태 클리어
    clearAuth() {
      this.user = null
      this.token = null
      this.isAuthenticated = false
      localStorage.removeItem('token')
    },

    // 토큰 체크 및 자동 로그인
    async checkAuth() {
      const token = localStorage.getItem('token')
      if (token) {
        try {
          const instance = this.createAxiosInstance()
          const response = await instance.get('/api/v1/accounts/user/')
          
          this.user = response.data
          this.token = token
          this.isAuthenticated = true
        } catch (error) {
          this.clearAuth()
        }
      }
    }
  }
})