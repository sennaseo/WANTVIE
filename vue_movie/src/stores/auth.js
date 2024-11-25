// stores/auth.js
import { defineStore } from 'pinia'
import axios from 'axios'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    token: localStorage.getItem('token'),
    isAuthenticated: false,
    API_URL: 'http://127.0.0.1:8000'
  }),

  getters: {
    // 인증 상태 getter
    isUserAuthenticated: (state) => {
      return state.isAuthenticated && !!state.token
    }
  },

  actions: {
    // 인증 초기화
    async initializeAuth() {
      console.log('Initializing auth...')
      const token = localStorage.getItem('token')
      if (token) {
        this.token = token
        await this.checkAuth()
      }
    },

    async login(credentials) {
      try {
        console.log('Login attempt with:', credentials)
        
        const response = await axios.post(`${this.API_URL}/accounts/login/`, credentials, {
          withCredentials: true,
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': this.getCSRFToken()
          }
        })

        console.log('Login response:', response.data)

        if (response.data.key) {
          this.token = response.data.key
          localStorage.setItem('token', response.data.key)
          this.isAuthenticated = true
          
          await this.fetchUserInfo()
          return true
        }
        return false
      } catch (error) {
        console.error('Login error:', error)
        this.clearAuth()
        throw error
      }
    },

    async fetchUserInfo() {
      try {
        const response = await axios.get(`${this.API_URL}/accounts/user/`, {
          headers: {
            'Authorization': `Token ${this.token}`
          }
        })
        
        console.log('User info response:', response.data)
        
        if (response.data) {
          this.user = response.data
          this.isAuthenticated = true
          return true
        }
        return false
      } catch (error) {
        console.error('Failed to fetch user info:', error)
        this.clearAuth()
        return false
      }
    },

    async checkAuth() {
      const token = localStorage.getItem('token')
      console.log('Checking auth with token:', token)

      if (!token) {
        this.clearAuth()
        return false
      }

      try {
        this.token = token
        const success = await this.fetchUserInfo()
        this.isAuthenticated = success
        return success
      } catch (error) {
        console.error('Auth check failed:', error)
        this.clearAuth()
        return false
      }
    },

    async logout() {
      try {
        if (this.token) {
          await axios.post(`${this.API_URL}/accounts/logout/`, {}, {
            headers: {
              'Authorization': `Token ${this.token}`
            }
          })
        }
      } catch (error) {
        console.error('Logout error:', error)
      } finally {
        this.clearAuth()
      }
    },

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

    clearAuth() {
      this.user = null
      this.token = null
      this.isAuthenticated = false
      localStorage.removeItem('token')
      console.log('Auth state cleared')
    },

    createAxiosInstance() {
      const instance = axios.create({
        baseURL: this.API_URL,
        withCredentials: true,
        headers: {
          'Content-Type': 'application/json'
        }
      })

      instance.interceptors.request.use(
        config => {
          if (this.token) {
            config.headers['Authorization'] = `Token ${this.token}`
          }
          
          if (['post', 'put', 'patch', 'delete'].includes(config.method)) {
            config.headers['X-CSRFToken'] = this.getCSRFToken()
          }
          
          return config
        },
        error => Promise.reject(error)
      )

      return instance
    }
  }
})