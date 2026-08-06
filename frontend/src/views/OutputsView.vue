<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useAppStore } from '../stores/app'
import { OUTPUT_CATEGORY_LABELS } from '../types'
import type { Output, OutputCategory } from '../types'

const store = useAppStore()

// Filters
const filterCategory = ref('')
const searchQuery = ref('')

async function loadOutputs() {
  await store.fetchOutputs({
    category: filterCategory.value || undefined,
    search: searchQuery.value || undefined,
  })
}

// Modal
const showModal = ref(false)
const editingOutput = ref<Output | null>(null)
const form = ref({
  title: '',
  description: '',
  category: 'other' as OutputCategory,
  task_id: null as number | null,
  url: '',
  value_note: '',
})

function openCreate() {
  editingOutput.value = null
  form.value = { title: '', description: '', category: 'other', task_id: null, url: '', value_note: '' }
  showModal.value = true
}

function openEdit(output: Output) {
  editingOutput.value = output
  form.value = {
    title: output.title,
    description: output.description,
    category: output.category,
    task_id: output.task_id,
    url: output.url,
    value_note: output.value_note,
  }
  showModal.value = true
}

async function saveOutput() {
  const { outputApi } = await import('../api/outputs')
  const payload = {
    title: form.value.title,
    description: form.value.description,
    category: form.value.category,
    task_id: form.value.task_id,
    url: form.value.url,
    value_note: form.value.value_note,
  }
  if (editingOutput.value) {
    await outputApi.update(editingOutput.value.id, payload)
  } else {
    await outputApi.create(payload)
  }
  showModal.value = false
  await loadOutputs()
}

async function deleteOutput(id: number) {
  if (!confirm('确认删除这条产出记录？')) return
  const { outputApi } = await import('../api/outputs')
  await outputApi.delete(id)
  await loadOutputs()
}

onMounted(loadOutputs)

const categories: OutputCategory[] = ['document', 'code', 'design', 'meeting', 'other']
</script>

<template>
  <div>
    <div class="page-header">
      <h1 class="page-title">📦 产出记录</h1>
      <p class="page-subtitle">记录你的工作产出，追溯每项成果与任务的关联</p>
    </div>

    <!-- Toolbar -->
    <div class="toolbar">
      <input
        v-model="searchQuery"
        class="form-input"
        style="width: 240px;"
        placeholder="搜索产出..."
        @input="loadOutputs"
      />
      <select v-model="filterCategory" class="form-select" style="width: 130px;" @change="loadOutputs">
        <option value="">全部分类</option>
        <option v-for="cat in categories" :key="cat" :value="cat">{{ OUTPUT_CATEGORY_LABELS[cat] }}</option>
      </select>
      <div class="toolbar-spacer" />
      <button class="btn btn-primary" @click="openCreate">+ 登记产出</button>
    </div>

    <!-- Output list -->
    <div v-if="store.outputs.length === 0" class="empty-state">
      <div class="empty-state-icon">📦</div>
      <div class="empty-state-text">还没有产出记录</div>
      <div class="empty-state-hint">完成任务后，来这里登记你的产出吧</div>
    </div>

    <div v-else class="card" v-for="output in store.outputs" :key="output.id" style="margin-bottom: 12px; padding: 18px 24px;">
      <div style="display: flex; align-items: flex-start; justify-content: space-between;">
        <div style="flex:1;">
          <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 6px;">
            <span style="font-weight: 600; font-size: 15px;">{{ output.title }}</span>
            <span :class="['badge', `badge-${output.category === 'code' ? 'in_progress' : output.category === 'design' ? 'medium' : 'todo'}`]">
              {{ OUTPUT_CATEGORY_LABELS[output.category] }}
            </span>
          </div>
          <div style="font-size: 13px; color: var(--text-secondary); margin-bottom: 4px;" v-if="output.description">
            {{ output.description }}
          </div>
          <div style="display: flex; gap: 12px; flex-wrap: wrap; font-size: 13px; color: var(--text-muted);">
            <span v-if="output.task_title">📋 关联任务：{{ output.task_title }}</span>
            <span v-if="output.value_note">💡 {{ output.value_note }}</span>
            <span v-if="output.url">
              <a :href="output.url" target="_blank" style="color: var(--primary);">🔗 查看链接</a>
            </span>
            <span>{{ output.created_at?.slice(0, 10) }}</span>
          </div>
        </div>
        <div style="display: flex; gap: 8px; flex-shrink: 0; margin-left: 16px;">
          <button class="btn btn-sm btn-secondary" @click="openEdit(output)">编辑</button>
          <button class="btn btn-sm btn-danger" @click="deleteOutput(output.id)">删除</button>
        </div>
      </div>
    </div>

    <!-- Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
      <div class="modal">
        <h3 class="modal-title">{{ editingOutput ? '编辑产出' : '登记产出' }}</h3>
        <div class="form-group">
          <label class="form-label">产出标题 *</label>
          <input v-model="form.title" class="form-input" placeholder="输入产出标题..." />
        </div>
        <div class="form-group">
          <label class="form-label">描述</label>
          <textarea v-model="form.description" class="form-textarea" placeholder="产出详细描述..." />
        </div>
        <div style="display: flex; gap: 12px;">
          <div class="form-group" style="flex:1;">
            <label class="form-label">分类</label>
            <select v-model="form.category" class="form-select">
              <option v-for="cat in categories" :key="cat" :value="cat">{{ OUTPUT_CATEGORY_LABELS[cat] }}</option>
            </select>
          </div>
          <div class="form-group" style="flex:1;">
            <label class="form-label">关联任务 ID</label>
            <input v-model.number="form.task_id" type="number" class="form-input" placeholder="选填" />
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">外部链接</label>
          <input v-model="form.url" class="form-input" placeholder="https://..." />
        </div>
        <div class="form-group">
          <label class="form-label">价值说明</label>
          <textarea v-model="form.value_note" class="form-textarea" placeholder="这个产出带来了什么价值？" style="min-height: 60px;" />
        </div>
        <div class="modal-actions">
          <button class="btn btn-secondary" @click="showModal = false">取消</button>
          <button class="btn btn-primary" @click="saveOutput" :disabled="!form.title.trim()">
            {{ editingOutput ? '保存' : '登记' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
