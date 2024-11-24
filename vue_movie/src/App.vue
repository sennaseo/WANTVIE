<template>
  <div class="position-relative">
    <header>
    <RouterLink class="logo" :to="{name: 'MainView'}">MOVIS</RouterLink> 
    <nav class="nav-link main-nav">
      <a href="#" class="nav-link">Cinema Info</a>
      <a href="#" class="nav-link">Ticket Info</a>
    </nav>
      <!-- 로그인 상태에 따라 다른 버튼들 표시 -->
      <div class="auth-buttons" v-if="!accountStore.isLogin">
        <RouterLink 
          class="nav-btn login-btn" 
          :to="{name: 'LogInView'}"
        >
          Login
        </RouterLink>
        <RouterLink 
          class="nav-btn signup-btn" 
          :to="{name: 'SignUpView'}"
        >
          Sign Up
        </RouterLink>
      </div>
      <div v-else class="auth-buttons">
        <div>
    <button @click="handleLogout" :disabled="isLoading" class="logout-button">
      {{ isLoading ? '로그아웃 중...' : '로그아웃' }}
    </button>
    <button v-if="showForceLogout" @click="handleForceLogout" class="force-logout-button">
      강제 로그아웃
    </button>
  </div>
        <RouterLink 
          class="nav-btn" 
          :to="{name: 'ProfileView'}"
        >
          Profile
        </RouterLink>
      </div>
    </header>
    <RouterView />
  </div>
</template>

<script setup>
import { RouterLink, RouterView } from 'vue-router'
import { useAccountStore } from '@/stores/account'  // store import

// account store 사용
const accountStore = useAccountStore()

import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()
const isLoading = ref(false)
const showForceLogout = ref(false)

const handleLogout = async () => {
  isLoading.value = true
  try {
    await authStore.logout()
    router.push('/login')
  } catch (error) {
    console.error('Logout failed:', error)
    showForceLogout.value = true
  } finally {
    isLoading.value = false
  }
}

const handleForceLogout = async () => {
  try {
    await authStore.forceLogout()
    router.push('/login')
  } catch (error) {
    console.error('Force logout failed:', error)
    // 강제 로그아웃 실패 시에도 페이지 리로드
    window.location.reload()
  }
}
</script>

<style scoped>
.position-relative{
  position: relative;
  height: 100%;
}
header{
  background: #0e0e0e;
  width: 100%;
  height: 8vh;
  display: flex;
  justify-content: center;
  align-items: center;
  position: sticky;
  top: 0;
  z-index: 2000;
}
.logo {
  position: absolute;
  top: -25px;
  font-weight: bold;
  font-size: 30px;
  text-decoration: none;
  padding: 20px;
  margin: 20px;
  color: white
}

.main-nav {
  width: 90%;
  position: absolute;
  display: flex;
  gap: 70px;
  align-items: center;
  justify-content: flex-start;
  margin: 30px;
}

.nav-link {
  color: #ffffff;
  text-decoration: none;
  text-decoration-line: none;
  font-size: 14px;
}
.nav-btn {
  top: 15px;
  right: 40px;
  padding: 10px 30px;
  border: 1px solid #c7c7c7;
  color: #f5f5f5;
  border-radius: 20px;
  text-decoration: none;
  font-size: 15px;
  font-weight: bold;
  background: transparent; /* button 요소를 위해 추가 */
  cursor: pointer; /* button 요소를 위해 추가 */
}

.nav-btn:hover{
  background-color: #c7c7c7;
}

/* 기존 스타일은 유지하고 아래 스타일만 추가 */
.auth-buttons {
  position: absolute;
  right: 40px;
  display: flex;
  gap: 10px;
}

.login-btn, .signup-btn {
  position: static; /* position: absolute 제거 */
  top: auto;
  right: auto;
}

.logout-btn:hover {
  background-color: #c73535; /* 로그아웃 버튼은 다른 색상으로 구분 */
  border-color: #c73535;
}
</style>
