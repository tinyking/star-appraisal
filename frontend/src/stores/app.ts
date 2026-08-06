import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { DashboardData, Task, TaskStats, Output } from '../types'
import { dashboardApi } from '../api/dashboard'
import { taskApi } from '../api/tasks'
import { outputApi } from '../api/outputs'

export const useAppStore = defineStore('app', () => {
  // Dashboard
  const dashboard = ref<DashboardData | null>(null)
  const dashboardLoading = ref(false)

  async function fetchDashboard() {
    dashboardLoading.value = true
    try {
      const res = await dashboardApi.get()
      dashboard.value = res.data
    } finally {
      dashboardLoading.value = false
    }
  }

  // Tasks
  const tasks = ref<Task[]>([])
  const taskStats = ref<TaskStats | null>(null)
  const tasksLoading = ref(false)

  async function fetchTasks(params?: { status?: string; priority?: string; search?: string }) {
    tasksLoading.value = true
    try {
      const res = await taskApi.list(params)
      tasks.value = res.data
    } finally {
      tasksLoading.value = false
    }
  }

  async function fetchTaskStats() {
    try {
      const res = await taskApi.stats()
      taskStats.value = res.data
    } catch { /* ignore */ }
  }

  // Outputs
  const outputs = ref<Output[]>([])
  const outputsLoading = ref(false)

  async function fetchOutputs(params?: { category?: string; task_id?: number; search?: string }) {
    outputsLoading.value = true
    try {
      const res = await outputApi.list(params)
      outputs.value = res.data
    } finally {
      outputsLoading.value = false
    }
  }

  return {
    dashboard, dashboardLoading, fetchDashboard,
    tasks, taskStats, tasksLoading, fetchTasks, fetchTaskStats,
    outputs, outputsLoading, fetchOutputs,
  }
})
