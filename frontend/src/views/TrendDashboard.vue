<template>
  <div class="trend-dashboard">
    <div class="header">
      <el-button class="back-btn" @click="$router.push('/')">
        ← 返回首页
      </el-button>
      <h1>📊 热点趋势大屏</h1>
      <span class="update-time">更新时间: {{ updateTime }}</span>
    </div>

    <div v-if="loading" class="loading">
      <el-icon class="is-loading" :size="40"><Loading /></el-icon>
      <span>加载数据中...</span>
    </div>

    <div v-else class="charts-grid">
      <el-card class="chart-card">
        <h3>🔤 热点词云</h3>
        <div ref="wordCloudRef" class="chart"></div>
      </el-card>

      <el-card class="chart-card">
        <h3>📈 热度趋势</h3>
        <div ref="trendLineRef" class="chart"></div>
      </el-card>

      <el-card class="chart-card">
        <h3>🥧 分类分布</h3>
        <div ref="categoryPieRef" class="chart"></div>
      </el-card>

      <el-card class="chart-card">
        <h3>🏆 TOP10 热点</h3>
        <div ref="topBarRef" class="chart"></div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { Loading } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import 'echarts-wordcloud'
import api from '@/api'

const loading = ref(true)
const updateTime = ref('')
const wordCloudRef = ref(null)
const trendLineRef = ref(null)
const categoryPieRef = ref(null)
const topBarRef = ref(null)

let charts = []

const loadData = async () => {
  loading.value = true
  try {
    const res = await api.getTrendData(7)
    if (res.data.code === 0) {
      const data = res.data.data
      updateTime.value = new Date().toLocaleString()
      renderCharts(data)
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const renderCharts = (data) => {
  // 词云
  const wordCloud = echarts.init(wordCloudRef.value)
  wordCloud.setOption({
    series: [{
      type: 'wordCloud',
      data: data.top_keywords,
      sizeRange: [12, 60],
      rotationRange: [0, 90],
      textStyle: {
        color: () => {
          return 'rgb(' + [
            Math.round(Math.random() * 160),
            Math.round(Math.random() * 160),
            Math.round(Math.random() * 160)
          ].join(',') + ')'
        }
      }
    }]
  })
  charts.push(wordCloud)

  // 趋势折线图
  const trendLine = echarts.init(trendLineRef.value)
  trendLine.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: data.timeline },
    yAxis: { type: 'value' },
    series: [{
      data: data.heat_trend,
      type: 'line',
      smooth: true,
      areaStyle: { opacity: 0.3 },
      itemStyle: { color: '#409eff' }
    }]
  })
  charts.push(trendLine)

  // 分类饼图
  const pieData = Object.entries(data.category_dist)
    .filter(([_, v]) => v > 0)
    .map(([k, v]) => ({ name: k, value: v }))

  const categoryPie = echarts.init(categoryPieRef.value)
  categoryPie.setOption({
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: pieData,
      label: { formatter: '{b}: {c}' }
    }]
  })
  charts.push(categoryPie)

  // TOP10条形图
  const topData = data.top_keywords.slice(0, 10)
  const topBar = echarts.init(topBarRef.value)
  topBar.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'value' },
    yAxis: { type: 'category', data: topData.map(i => i.name) },
    series: [{
      type: 'bar',
      data: topData.map(i => i.value),
      itemStyle: { color: '#f56c6c' }
    }]
  })
  charts.push(topBar)
}

onMounted(() => {
  loadData()
})

onUnmounted(() => {
  charts.forEach(chart => chart.dispose())
})
</script>

<style scoped>
.trend-dashboard {
  padding: 20px;
  min-height: 100vh;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
}

.header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 20px;
}

.header h1 {
  color: #fff;
  flex: 1;
}

.back-btn {
  color: #fff;
  background: transparent;
}

.update-time {
  color: #909399;
}

.loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 400px;
  color: #909399;
  gap: 20px;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.chart-card {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
}

.chart-card :deep(.el-card__body) {
  padding: 20px;
}

.chart-card h3 {
  color: #fff;
  margin-bottom: 15px;
}

.chart {
  width: 100%;
  height: 300px;
}
</style>
