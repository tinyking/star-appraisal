<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import { useAppStore } from '../stores/app'
import { TASK_STATUS_LABELS, TASK_PRIORITY_LABELS } from '../types'
import type { Task, TaskStatus } from '../types'

const store = useAppStore()

// ---- Kanban columns ----
const kanbanColumns: { status: TaskStatus; label: string }[] = [
  { status: 'todo', label: '待办' },
  { status: 'in_progress', label: '进行中' },
  { status: 'done', label: '已完成' },
  { status: 'cancelled', label: '已取消' },
]

function tasksByStatus(status: TaskStatus) {
  return store.tasks.filter(t => t.status === status)
}

// ---- Filters ----
const filterStatus = ref('')
const filterPriority = ref('')
const searchQuery = ref('')

async function loadTasks() {
  await store.fetchTasks({
    status: filterStatus.value || undefined,
    priority: filterPriority.value || undefined,
    search: searchQuery.value || undefined,
  })
}

// ---- Modal ----
const showModal = ref(false)
const editingTask = ref<Task | null>(null)
const form = ref({
  title: '',
  description: '',
  status: 'todo' as TaskStatus,
  priority: 'medium' as string,
  due_date: '',
  tags: '',
})

function openCreate() {
  editingTask.value = null
  form.value = { title: '', description: '', status: 'todo', priority: 'medium', due_date: '', tags: '' }
  showModal.value = true
}

function openEdit(task: Task) {
  editingTask.value = task
  form.value = {
    title: task.title,
    description: task.description,
    status: task.status,
    priority: task.priority,
    due_date: task.due_date ? task.due_date.slice(0, 10) : '',
    tags: task.tags.join(', '),
  }
  showModal.value = true
}

async function saveTask() {
  const { taskApi } = await import('../api/tasks')
  const payload = {
    title: form.value.title,
    description: form.value.description,
    status: form.value.status,
    priority: form.value.priority,
    due_date: form.value.due_date ? new Date(form.value.due_date).toISOString() : null,
    tags: form.value.tags ? form.value.tags.split(',').map(s => s.trim()).filter(Boolean) : [],
  }
  if (editingTask.value) {
    await taskApi.update(editingTask.value.id, payload)
  } else {
    await taskApi.create(payload)
  }
  showModal.value = false
  await loadTasks()
  await store.fetchTaskStats()
}

async function deleteTask(id: number) {
  if (!confirm('确认删除这个任务？')) return
  const { taskApi } = await import('../api/tasks')
  await taskApi.delete(id)
  await loadTasks()
  await store.fetchTaskStats()
}

async function quickChangeStatus(task: Task, newStatus: TaskStatus) {
  const { taskApi } = await import('../api/tasks')
  await taskApi.update(task.id, { status: newStatus })
  await loadTasks()
  await store.fetchTaskStats()
}

// ---- View mode ----
const viewMode = ref<'kanban' | 'list'>('kanban')

onMounted(async () => {
  await loadTasks()
  await store.fetchTaskStats()
})
</script>

<template>
  <div>
    <div class="page-header">
      <h1 class="page-title">📋 任务管理</h1>
      <p class="page-subtitle">管理你的工作任务，追踪每项任务的执行状态</p>
    </div>

    <!-- Stats -->
    <div class="stats-row" v-if="store.taskStats">
      <div class="stat-card">
        <span class="stat-label">全部任务</span>
        <span class="stat-value primary">{{ store.taskStats.total }}</span>
      </div>
      <div class="stat-card">
        <span class="stat-label">进行中</span>
        <span class="stat-value info">{{ store.taskStats.in_progress }}</span>
      </div>
      <div class="stat-card">
        <span class="stat-label">已完成</span>
        <span class="stat-value success">{{ store.taskStats.done }}</span>
      </div>
      <div class="stat-card">
        <span class="stat-label">完成率</span>
        <span class="stat-value warning">{{ store.taskStats.completion_rate }}%</span>
      </div>
    </div>

    <!-- Toolbar -->
    <div class="toolbar">
      <input
        v-model="searchQuery"
        class="form-input"
        style="width: 240px;"
        placeholder="搜索任务..."
        @input="loadTasks"
      />
      <select v-model="filterStatus" class="form-select" style="width: 130px;" @change="loadTasks">
        <option value="">全部状态</option>
        <option value="todo">待办</option>
        <option value="in_progress">进行中</option>
        <option value="done">已完成</option>
        <option value="cancelled">已取消</option>
      </select>
      <select v-model="filterPriority" class="form-select" style="width: 130px;" @change="loadTasks">
        <option value="">全部优先级</option>
        <option value="high">高</option>
        <option value="medium">中</option>
        <option value="low">低</option>
      </select>
      <div class="toolbar-spacer" />
      <div style="display: flex; gap: 4px; background: var(--bg-tertiary); border-radius: var(--radius-sm); padding: 3px;">
        <button
          :class="['btn btn-sm', viewMode === 'kanban' ? 'btn-primary' : 'btn-secondary']"
          @click="viewMode = 'kanban'"
        >看板</button>
        <button
          :class="['btn btn-sm', viewMode === 'list' ? 'btn-primary' : 'btn-secondary']"
          @click="viewMode = 'list'"
        >列表</button>
      </div>
      <button class="btn btn-primary" @click="openCreate">+ 新建任务</button>
    </div>

    <!-- Kanban View -->
    <div v-if="viewMode === 'kanban'" class="kanban-board">
      <div v-for="col in kanbanColumns" :key="col.status" class="kanban-column">
        <div class="kanban-column-header">
          {{ col.label }}
          <span class="kanban-column-count">{{ tasksByStatus(col.status).length }}</span>
        </div>
        <div
          v-for="task in tasksByStatus(col.status)"
          :key="task.id"
          class="kanban-card"
          @click="openEdit(task)"
        >
          <div class="kanban-card-title">{{ task.title }}</div>
          <div class="kanban-card-meta">
            <span :class="['badge', `badge-${task.priority}`]">{{ TASK_PRIORITY_LABELS[task.priority] }}</span>
            <span v-if="task.due_date" class="badge badge-todo">📅 {{ task.due_date.slice(0, 10) }}</span>
            <span v-if="task.output_count" class="badge badge-done">{{ task.output_count }} 个产出</span>
          </div>
        </div>
        <div v-if="tasksByStatus(col.status).length === 0" style="text-align:center; padding: 20px; color: var(--text-muted); font-size: 13px;">
          暂无任务
        </div>
      </div>
    </div>

    <!-- List View -->
    <div v-else>
      <div v-if="store.tasks.length === 0" class="empty-state">
        <div class="empty-state-icon">📋</div>
        <div class="empty-state-text">还没有任务</div>
        <div class="empty-state-hint">点击"新建任务"开始规划你的工作</div>
      </div>
      <div v-else class="card" v-for="task in store.tasks" :key="task.id" style="margin-bottom: 10px; padding: 16px 24px;">
        <div style="display: flex; align-items: center; justify-content: space-between;">
          <div style="flex:1;">
            <div style="font-weight: 600; margin-bottom: 6px;">{{ task.title }}</div>
            <div style="display: flex; gap: 8px; flex-wrap: wrap;">
              <span :class="['badge', `badge-${task.status}`]">{{ TASK_STATUS_LABELS[task.status] }}</span>
              <span :class="['badge', `badge-${task.priority}`]">{{ TASK_PRIORITY_LABELS[task.priority] }}</span>
              <span v-if="task.due_date" class="badge badge-todo">📅 {{ task.due_date.slice(0, 10) }}</span>
              <span v-if="task.output_count" class="badge badge-done">📦 {{ task.output_count }} 个产出</span>
            </div>
          </div>
          <div style="display: flex; gap: 8px; align-items: center;">
            <select
              :value="task.status"
              class="form-select"
              style="width: auto; padding: 4px 8px; font-size: 13px;"
              @change="quickChangeStatus(task, ($event.target as HTMLSelectElement).value as TaskStatus)"
            >
              <option value="todo">待办</option>
              <option value="in_progress">进行中</option>
              <option value="done">已完成</option>
              <option value="cancelled">已取消</option>
            </select>
            <button class="btn btn-sm btn-secondary" @click="openEdit(task)">编辑</button>
            <button class="btn btn-sm btn-danger" @click="deleteTask(task.id)">删除</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
      <div class="modal">
        <h3 class="modal-title">{{ editingTask ? '编辑任务' : '新建任务' }}</h3>
        <div class="form-group">
          <label class="form-label">任务标题 *</label>
          <input v-model="form.title" class="form-input" placeholder="输入任务标题..." />
        </div>
        <div class="form-group">
          <label class="form-label">描述</label>
          <textarea v-model="form.description" class="form-textarea" placeholder="任务详细描述..." />
        </div>
        <div style="display: flex; gap: 12px;">
          <div class="form-group" style="flex:1;">
            <label class="form-label">状态</label>
            <select v-model="form.status" class="form-select">
              <option value="todo">待办</option>
              <option value="in_progress">进行中</option>
              <option value="done">已完成</option>
              <option value="cancelled">已取消</option>
            </select>
          </div>
          <div class="form-group" style="flex:1;">
            <label class="form-label">优先级</label>
            <select v-model="form.priority" class="form-select">
              <option value="high">高</option>
              <option value="medium">中</option>
              <option value="low">低</option>
            </select>
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">截止日期</label>
          <input v-model="form.due_date" type="date" class="form-input" />
        </div>
        <div class="form-group">
          <label class="form-label">标签（逗号分隔）</label>
          <input v-model="form.tags" class="form-input" placeholder="前端, 优化, 紧急" />
        </div>
        <div class="modal-actions">
          <button class="btn btn-secondary" @click="showModal = false">取消</button>
          <button class="btn btn-primary" @click="saveTask" :disabled="!form.title.trim()">
            {{ editingTask ? '保存' : '创建' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
