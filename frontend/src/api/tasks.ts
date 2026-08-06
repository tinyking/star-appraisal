import api from './index'
import type { Task, TaskCreate, TaskUpdate, TaskStats } from '../types'

export const taskApi = {
  list(params?: { status?: string; priority?: string; search?: string }) {
    return api.get<Task[]>('/tasks', { params })
  },
  get(id: number) {
    return api.get<Task>(`/tasks/${id}`)
  },
  create(data: TaskCreate) {
    return api.post<Task>('/tasks', data)
  },
  update(id: number, data: TaskUpdate) {
    return api.put<Task>(`/tasks/${id}`, data)
  },
  delete(id: number) {
    return api.delete(`/tasks/${id}`)
  },
  stats() {
    return api.get<TaskStats>('/tasks/stats')
  },
}
