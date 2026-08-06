import api from './index'
import type { Output, OutputCreate, OutputUpdate } from '../types'

export const outputApi = {
  list(params?: { category?: string; task_id?: number; search?: string }) {
    return api.get<Output[]>('/outputs', { params })
  },
  get(id: number) {
    return api.get<Output>(`/outputs/${id}`)
  },
  create(data: OutputCreate) {
    return api.post<Output>('/outputs', data)
  },
  update(id: number, data: OutputUpdate) {
    return api.put<Output>(`/outputs/${id}`, data)
  },
  delete(id: number) {
    return api.delete(`/outputs/${id}`)
  },
}
