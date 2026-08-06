<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import { useAppStore } from '../stores/app'
import { TASK_PRIORITY_LABELS } from '../types'

const store = useAppStore()

onMounted(() => store.fetchDashboard())

const statsReady = computed(() => !!store.dashboard)

// SVG bar chart
const chartWidth = 600
const chartHeight = 200
const barPadding = 40
const trendData = computed(() => store.dashboard?.trend?.slice(-7) || [])

function barX(i: number) {
  const barW = (chartWidth - barPadding * 2) / Math.max(trendData.value.length, 1)
  return barPadding + i * barW + barW * 0.1
}
function barW() {
  return (chartWidth - barPadding * 2) / Math.max(trendData.value.length, 1) * 0.8
}
function barH(val: number, max: number) {
  return max > 0 ? (val / max) * (chartHeight - 30) : 0
}

const maxCompletion = computed(() => {
  if (!trendData.value.length) return 1
  return Math.max(...trendData.value.map(d => d.completion_rate), 10)
})
</script>

<template>
  <div>
    <div class="page-header">
      <h1 class="page-title">📊 价值看板</h1>
      <p class="page-subtitle">以数据呈现你的工作投入、产出与价值</p>
    </div>

    <!-- Loading -->
    <div v-if="!statsReady" style="text-align: center; padding: 60px; color: var(--text-muted);">
      加载中...
    </div>

    <template v-else-if="store.dashboard">
      <!-- Stat cards -->
      <div class="stats-row">
        <div class="stat-card">
          <span class="stat-label">全部任务</span>
          <span class="stat-value primary">{{ store.dashboard.today_stats.total_tasks }}</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">已完成</span>
          <span class="stat-value success">{{ store.dashboard.today_stats.completed_tasks }}</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">完成率</span>
          <span class="stat-value warning">{{ store.dashboard.today_stats.completion_rate }}%</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">总产出</span>
          <span class="stat-value info">{{ store.dashboard.today_stats.total_outputs }}</span>
        </div>
      </div>

      <!-- Two-column layout -->
      <div style="display: grid; grid-template-columns: 1.5fr 1fr; gap: 20px;">
        <!-- Left: Trend chart -->
        <div class="card">
          <h3 style="font-size: 16px; font-weight: 600; margin-bottom: 16px;">📈 完成率趋势（近7天）</h3>
          <svg :viewBox="`0 0 ${chartWidth} ${chartHeight}`" style="width: 100%;">
            <!-- Y axis labels -->
            <text x="5" y="20" font-size="11" fill="#94a3b8">{{ maxCompletion }}%</text>
            <text x="5" :y="chartHeight - 10" font-size="11" fill="#94a3b8">0%</text>
            <!-- Bars -->
            <g v-for="(d, i) in trendData" :key="d.date">
              <rect
                :x="barX(i)"
                :y="chartHeight - barH(d.completion_rate, maxCompletion) - 5"
                :width="barW()"
                :height="barH(d.completion_rate, maxCompletion)"
                fill="#6366f1"
                rx="3"
                opacity="0.85"
              />
              <text
                :x="barX(i) + barW() / 2"
                :y="chartHeight - 2"
                font-size="10"
                fill="#94a3b8"
                text-anchor="middle"
              >{{ d.date.slice(5) }}</text>
              <text
                :x="barX(i) + barW() / 2"
                :y="chartHeight - barH(d.completion_rate, maxCompletion) - 10"
                font-size="10"
                fill="#6366f1"
                font-weight="600"
                text-anchor="middle"
              >{{ d.completion_rate }}%</text>
            </g>
          </svg>
        </div>

        <!-- Right: Distribution -->
        <div style="display: flex; flex-direction: column; gap: 20px;">
          <!-- Task status distribution -->
          <div class="card" style="flex:1;">
            <h3 style="font-size: 16px; font-weight: 600; margin-bottom: 12px;">📋 任务状态分布</h3>
            <div style="display: flex; flex-direction: column; gap: 10px;">
              <div v-for="(val, key) in store.dashboard.task_status_distribution" :key="key" style="display: flex; align-items: center; gap: 10px;">
                <span style="width: 60px; font-size: 13px; color: var(--text-secondary);">{{ { todo: '待办', in_progress: '进行中', done: '已完成', cancelled: '已取消' }[key] }}</span>
                <div style="flex:1; height: 20px; background: var(--bg-tertiary); border-radius: 4px; overflow: hidden;">
                  <div
                    :style="{
                      width: (store.dashboard.today_stats.total_tasks > 0 ? (val / store.dashboard.today_stats.total_tasks * 100) : 0) + '%',
                      height: '100%',
                      background: key === 'done' ? '#22c55e' : key === 'in_progress' ? '#3b82f6' : key === 'cancelled' ? '#ef4444' : '#e2e8f0',
                      borderRadius: '4px',
                    }"
                  />
                </div>
                <span style="width: 30px; font-size: 13px; font-weight: 600; text-align: right;">{{ val }}</span>
              </div>
            </div>
          </div>

          <!-- Output category distribution -->
          <div class="card" style="flex:1;">
            <h3 style="font-size: 16px; font-weight: 600; margin-bottom: 12px;">📦 产出分类分布</h3>
            <div style="display: flex; flex-wrap: wrap; gap: 10px;">
              <div
                v-for="(val, key) in store.dashboard.output_category_distribution"
                :key="key"
                style="display: flex; align-items: center; gap: 6px; background: var(--bg-tertiary); padding: 6px 14px; border-radius: 20px;"
              >
                <span style="font-size: 13px; color: var(--text-secondary);">
                  {{ { document: '📄 文档', code: '💻 代码', design: '🎨 设计', meeting: '🤝 会议', other: '📌 其他' }[key] }}
                </span>
                <span style="font-size: 14px; font-weight: 700; color: var(--primary);">{{ val }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Recent completions -->
      <div class="card" style="margin-top: 20px;">
        <h3 style="font-size: 16px; font-weight: 600; margin-bottom: 12px;">✅ 最近完成</h3>
        <div v-if="store.dashboard.recent_completions.length === 0" style="text-align: center; padding: 30px; color: var(--text-muted);">
          暂无已完成任务
        </div>
        <div v-else style="display: flex; flex-direction: column; gap: 8px;">
          <div
            v-for="item in store.dashboard.recent_completions"
            :key="item.id"
            style="display: flex; align-items: center; justify-content: space-between; padding: 10px 16px; background: var(--bg-secondary); border-radius: var(--radius-sm);"
          >
            <div style="display: flex; align-items: center; gap: 8px;">
              <span style="font-size: 14px; font-weight: 500;">{{ item.title }}</span>
              <span :class="['badge', `badge-${item.priority}`]">{{ TASK_PRIORITY_LABELS[item.priority as keyof typeof TASK_PRIORITY_LABELS] }}</span>
              <span v-for="tag in item.tags" :key="tag" class="badge badge-todo">{{ tag }}</span>
            </div>
            <span style="font-size: 12px; color: var(--text-muted);">{{ item.updated_at?.slice(0, 10) }}</span>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>
