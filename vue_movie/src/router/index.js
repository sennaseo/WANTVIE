import LogInView from '@/views/accounts/LogInView.vue'
import MovieView from '@/views/movies/MovieView.vue'
import ProfileView from '@/views/accounts/ProfileView.vue'
import SignUpView from '@/views/accounts/SignUpView.vue'
import { createRouter, createWebHistory } from 'vue-router'
import MovieDetailView from '@/views/movies/MovieDetailView.vue'
import { useMovieStore } from '@/stores/movie'
import { useAccountStore } from '@/stores/account'
import MovieTicket from '@/views/community/MovieTicket.vue'
import MovieTheater from '@/views/community/MovieTheater.vue'

// 인증이 필요한 라우트들을 위한 가드
const requireAuth = (to, from, next) => {
  const movieStore = useMovieStore()
  
  if (!movieStore.isAuthenticated) {
    // 현재 접근하려던 페이지 경로를 쿼리 파라미터로 저장
    next({
      name: 'LogInView',
      query: { redirect: to.fullPath }
    })
  } else {
    next()
  }
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'MainView',
      component: MovieView,
    },
    {
      path: '/accounts/signup',
      name: 'SignUpView',
      component: SignUpView
    },
    {
      path: '/accounts/login',
      name: 'LogInView',
      component: LogInView
    },
    {
      path: '/profile/:id',
      name: 'ProfileView',
      component: ProfileView,
      beforeEnter: async (to, from, next) => {
        const store = useAccountStore()
        
        // id가 없고 로그인된 경우, 현재 사용자의 id로 리다이렉트
        if (!to.params.id && store.isLogin) {
          if (!store.currentUser) {
            await store.fetchCurrentUser()
          }
          if (store.currentUser) {
            next({ name: 'ProfileView', params: { id: store.currentUser.id } })
          } else {
            next()
          }
        } else {
          next()
        }
      } // 프로필 페이지는 인증 필요
    },
    {
      path: '/ticket',
      name: 'Ticket',
      component: MovieTicket,
      beforeEnter: requireAuth  // 프로필 페이지는 인증 필요
    },
    {
      path: '/theater',
      name: 'TheaterReview',
      component: MovieTheater,
      beforeEnter: requireAuth  // 프로필 페이지는 인증 필요
    },
    {
      path: '/movies/:id',
      name: 'MovieDetail',
      component: MovieDetailView,
      beforeEnter: requireAuth  // 프로필 페이지는 인증 필요
    }
  ],
})
// 전역 네비게이션 가드
router.beforeEach((to, from, next) => {
  // localStorage에서 직접 토큰 확인
  const isAuthenticated = localStorage.getItem('token') !== null
  
  if (to.meta.requiresAuth && !isAuthenticated) {
    // 현재 접근하려던 페이지 경로를 쿼리 파라미터로 저장
    next({
      name: 'LogInView',
      query: { redirect: to.fullPath }
    })
  } else {
    next()
  }
})

router.beforeEach(async (to, from, next) => {
  const accountStore = useAccountStore()
  
  if (accountStore.token && !accountStore.currentUser) {
    await accountStore.fetchCurrentUser()
  }
  
  next()
})

export default router
