import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import axios from 'axios'
import router from '@/router'

export const useAccountStore = defineStore('account', () => {
  const API_URL = 'http://127.0.0.1:8000'
  const token = ref(localStorage.getItem('token') || null)
  const currentUser = ref(null)
  const followData = ref({
    isFollowing: false,
    followersCount: 0,
    followingsCount: 0
  })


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

  // 현재 사용자 정보 가져오기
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
      
      console.log('Current user API response:', response.data)
      
      currentUser.value = {
        ...response.data,
        id: response.data.pk || response.data.id
      }

      console.log('Current user set to:', currentUser.value)
      return currentUser.value
    } catch (err) {
      console.error('Failed to fetch current user:', err)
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

  // 팔로우/팔로잉
  // 팔로우/언팔로우 토글
  // 팔로우/언팔로우 토글
  const toggleFollow = async (userId) => {
    if (!userId) {
      console.error('사용자 ID가 필요합니다')
      return
    }

    try {
      const response = await axios({
        method: 'POST',
        url: `${API_URL}/api/v1/follow/${userId}`,
        headers: {
          Authorization: `Token ${token.value}`
        }
      })
      
      followData.value = {
        isFollowing: response.data.is_following,
        followersCount: response.data.followers_count,
        followingsCount: response.data.followings_count
      }
      
      return response.data
    } catch (err) {
      console.error('팔로우 토글 에러:', err.response?.data || err.message)
      throw err
    }
  }

  // 팔로워 목록 가져오기
  const getFollowers = async (userId) => {
    if (!userId) return []
    
    try {
      const response = await axios({
        method: 'GET',
        url: `${API_URL}/api/v1/followers/${userId}`,
        headers: {
          Authorization: `Token ${token.value}`
        }
      })
      return response.data
    } catch (err) {
      console.error('팔로워 목록 조회 에러:', err.response?.data || err.message)
      return []
    }
  }

  // 팔로잉 목록 가져오기
  const getFollowings = async (userId) => {
    if (!userId) return []
    
    try {
      const response = await axios({
        method: 'GET',
        url: `${API_URL}/api/v1/followings/${userId}`,
        headers: {
          Authorization: `Token ${token.value}`
        }
      })
      return response.data
    } catch (err) {
      console.error('팔로잉 목록 조회 에러:', err.response?.data || err.message)
      return []
    }
  }

 // dj-rest-auth는 별도의 프로필 엔드포인트가 없으므로 사용자 정보로 대체
  const getProfileInfo = async (userId) => {
    try {
      // 본인 프로필인 경우 현재 사용자 정보 사용
      if (String(userId) === String(currentUser.value?.id)) {
        if (!currentUser.value) {
          await fetchCurrentUser()
        }
        return currentUser.value
      }
      
      // 다른 사용자의 기본 정보 반환
      // 실제 프로필 정보가 필요한 경우 백엔드에 프로필 API 추가 필요
      return {
        id: userId,
        username: `User ${userId}` // 임시 사용자명
      }
    } catch (err) {
      console.error('프로필 정보 조회 에러:', err)
      throw err
    }
  }

  

  return { 
    fetchCurrentUser,
    signUp, 
    logIn, 
    logOut, 
    isLogin: computed(() => token.value !== null), 
    token,
    currentUser, 
    API_URL,
    checkAuth,
    // 팔로우/팔로잉
    followData,
    toggleFollow,
    getFollowers,
    getFollowings,
    getProfileInfo
  }
}, {
  persist: {
    key: 'account-store',
    paths: ['token', 'currentUser']
  }
})