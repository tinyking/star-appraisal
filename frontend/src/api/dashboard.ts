import api from './index'
import type { DashboardData } from '../types'

export const dashboardApi = {
  get() {
    return api.get<DashboardData>('/dashboard')
  },
}
