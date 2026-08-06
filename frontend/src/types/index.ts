// ===== Task Types =====
export type TaskStatus = 'todo' | 'in_progress' | 'done' | 'cancelled'
export type TaskPriority = 'high' | 'medium' | 'low'

export interface Task {
  id: number
  title: string
  description: string
  status: TaskStatus
  priority: TaskPriority
  due_date: string | null
  tags: string[]
  created_at: string | null
  updated_at: string | null
  output_count: number
}

export interface TaskCreate {
  title: string
  description?: string
  status?: TaskStatus
  priority?: TaskPriority
  due_date?: string | null
  tags?: string[]
}

export interface TaskUpdate {
  title?: string
  description?: string
  status?: TaskStatus
  priority?: TaskPriority
  due_date?: string | null
  tags?: string[]
}

export interface TaskStats {
  total: number
  todo: number
  in_progress: number
  done: number
  cancelled: number
  completion_rate: number
}

// ===== Output Types =====
export type OutputCategory = 'document' | 'code' | 'design' | 'meeting' | 'other'

export interface Output {
  id: number
  title: string
  description: string
  category: OutputCategory
  task_id: number | null
  task_title: string | null
  url: string
  value_note: string
  created_at: string | null
}

export interface OutputCreate {
  title: string
  description?: string
  category?: OutputCategory
  task_id?: number | null
  url?: string
  value_note?: string
}

export interface OutputUpdate {
  title?: string
  description?: string
  category?: OutputCategory
  task_id?: number | null
  url?: string
  value_note?: string
}

// ===== Dashboard Types =====
export interface ValueMetric {
  id: number
  date: string
  total_tasks: number
  completed_tasks: number
  in_progress_tasks: number
  completion_rate: number
  total_outputs: number
  high_priority_completed: number
  created_at: string | null
}

export interface DashboardData {
  today_stats: ValueMetric
  trend: ValueMetric[]
  task_status_distribution: Record<string, number>
  output_category_distribution: Record<string, number>
  recent_completions: Array<{
    id: number
    title: string
    priority: string
    tags: string[]
    updated_at: string | null
  }>
}

// ===== Label Maps =====
export const TASK_STATUS_LABELS: Record<TaskStatus, string> = {
  todo: '待办',
  in_progress: '进行中',
  done: '已完成',
  cancelled: '已取消',
}

export const TASK_PRIORITY_LABELS: Record<TaskPriority, string> = {
  high: '高',
  medium: '中',
  low: '低',
}

export const OUTPUT_CATEGORY_LABELS: Record<OutputCategory, string> = {
  document: '文档',
  code: '代码',
  design: '设计',
  meeting: '会议',
  other: '其他',
}
