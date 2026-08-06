import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'dashboard',
      component: () => import('../views/DashboardView.vue'),
      meta: { title: '价值看板' },
    },
    {
      path: '/tasks',
      name: 'tasks',
      component: () => import('../views/TasksView.vue'),
      meta: { title: '任务管理' },
    },
    {
      path: '/outputs',
      name: 'outputs',
      component: () => import('../views/OutputsView.vue'),
      meta: { title: '产出记录' },
    },
  ],
})

export default router
