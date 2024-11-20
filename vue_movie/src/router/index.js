import LogInView from '@/views/accounts/LogInView.vue'
import MovieView from '@/views/movies/MovieView.vue'
import ProfileView from '@/views/accounts/ProfileView.vue'
import SignUpView from '@/views/accounts/SignUpView.vue'
import { createRouter, createWebHistory } from 'vue-router'
import MovieDetailView from '@/views/movies/MovieDetailView.vue'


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
      path: '/accounts/profile',
      name: 'ProfileView',
      component: ProfileView
    },
    {
      path: '/weather/:id',
      name: 'WeatherDetail',
      component: MovieDetailView
    }
  ],
})

export default router
