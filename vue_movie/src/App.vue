<template>
  <header>
    <RouterLink class="logo" :to="{ name: 'MainView' }">
      <img src="@/assets/logo.png" alt="WANTVIE">
    </RouterLink>
    <nav class="main-nav">
      <RouterLink class="nav-link" :to="{ name: 'TheaterReview' }">Cinema Info</RouterLink>
      <RouterLink class="nav-link" :to="{ name: 'Ticket' }">Ticket Info</RouterLink>
    </nav>
    <div v-if="account.isLogin" class="auth-buttons">
      <button class="nav-btn logout-btn" @click="logOut">로그아웃</button>
      <RouterLink v-if="account.user" class="nav-btn" :to="{ name: 'ProfileView', params: { id: account.user.id } }">
        Profile
      </RouterLink>
    </div>
    <div v-else class="auth-buttons">
      <RouterLink class="nav-btn" :to="{ name: 'LogInView' }">Login</RouterLink>
      <RouterLink class="nav-btn signup-btn" :to="{ name: 'SignUpView' }">Sign Up</RouterLink>
    </div>
  </header>
  <RouterView />
  <footer>
    <p>
      리뷰와 게시글 일부는 예시입니다.
      <template v-if="status.data?.demo">영화, 날씨 정보에도 예시가 섞여 있습니다.</template>
    </p>
    <p>
      This product uses the TMDB API but is not endorsed or certified by
      <a href="https://www.themoviedb.org" target="_blank" rel="noopener">TMDB</a>.
    </p>
  </footer>
</template>

<script setup>
import { useRouter } from 'vue-router'

import { useAccountStore } from '@/stores/account'
import { useCatalogStore } from '@/stores/catalog'

const account = useAccountStore()
const router = useRouter()
const status = useCatalogStore().load('status/')

// 토큰이 만료됐다면 client.js가 로그아웃 상태로 바꾼다.
account.fetchUser().catch(() => {})

async function logOut() {
  await account.logOut()
  router.push({ name: 'MainView' })
}
</script>

<style scoped>
header{
  background: #0e0e0e;
  width: 100%;
  height: 8vh;
  display: flex;
  justify-content: center;
  align-items: center;
  position: sticky;
  top: 0;
}
.logo {
  position: absolute;
  text-decoration: none;
  padding: 20px;
  margin: 20px;
}
.logo img{
  width: 250px;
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

footer {
  padding: 48px 20px;
  background-color: #141414;
  color: #8a8a8a;
  font-size: 12px;
  text-align: center;
}

footer a {
  text-decoration: underline;
}

header {
  z-index: 100;
  min-height: 56px;
}

.logo {
  z-index: 1;
}

.nav-link:hover,
.nav-link.router-link-active {
  color: #22c55e;
}

@media (max-width: 1000px) {
  .logo {
    left: 16px;
    margin: 0;
    padding: 0;
  }

  .logo img {
    width: 130px;
    display: block;
  }

  .main-nav {
    width: auto;
    left: 170px;
    margin: 0;
    gap: 24px;
  }

  .auth-buttons {
    right: 16px;
  }

  .nav-btn {
    padding: 8px 14px;
    font-size: 13px;
  }
}

@media (max-width: 600px) {
  header {
    display: grid;
    grid-template-columns: 1fr auto;
    align-items: center;
    gap: 8px;
    height: auto;
    padding: 10px 16px;
    box-sizing: border-box;
  }

  .logo,
  .main-nav,
  .auth-buttons {
    position: static;
  }

  .logo img {
    width: 110px;
  }

  .main-nav {
    grid-row: 2;
    grid-column: 1 / -1;
  }
}
</style>
