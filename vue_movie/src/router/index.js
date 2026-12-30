import { createRouter, createWebHistory } from 'vue-router'

import MovieView from '@/views/movies/MovieView.vue'

export default createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'MainView', component: MovieView },
    {
      path: '/movies/:id(\\d+)',
      name: 'MovieDetail',
      component: () => import('@/views/movies/MovieDetailView.vue'),
    },
    {
      path: '/playlists/:id(\\d+)',
      name: 'PlaylistView',
      component: () => import('@/views/movies/PlaylistView.vue'),
    },
    {
      path: '/profile/:id(\\d+)',
      name: 'ProfileView',
      component: () => import('@/views/accounts/ProfileView.vue'),
    },
    {
      path: '/accounts/signup',
      name: 'SignUpView',
      component: () => import('@/views/accounts/SignUpView.vue'),
    },
    {
      path: '/accounts/login',
      name: 'LogInView',
      component: () => import('@/views/accounts/LogInView.vue'),
    },
    {
      path: '/ticket',
      name: 'Ticket',
      component: () => import('@/views/community/MovieTicket.vue'),
    },
    {
      path: '/theater',
      name: 'TheaterReview',
      component: () => import('@/views/community/MovieTheater.vue'),
    },
    { path: '/:path(.*)*', name: 'NotFound', component: () => import('@/views/NotFoundView.vue') },
  ],
  scrollBehavior: (to, from, saved) => saved ?? { top: 0 },
})
