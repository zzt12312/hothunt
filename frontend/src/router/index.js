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
  },
  {
    path: '/xhs',
    name: 'XhsHot',
    component: () => import('@/views/XhsHot.vue')
  },
  {
    path: '/trend',
    name: 'TrendDashboard',
    component: () => import('@/views/TrendDashboard.vue')
  },
  {
    path: '/settings',
    name: 'Settings',
    component: () => import('@/views/Settings.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router