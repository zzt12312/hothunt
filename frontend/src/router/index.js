import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomeView.vue')
  },
  {
    path: '/video',
    name: 'VideoSummary',
    component: () => import('@/views/VideoSummary.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router