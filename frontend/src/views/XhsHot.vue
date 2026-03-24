<template>
  <div class="xhs-hot">
    <div class="container">
      <el-button class="back-btn" @click="$router.push('/')">
        ← 返回首页
      </el-button>

      <div class="header">
        <h2>📕 小红书热点</h2>
        <el-button @click="loadData" :loading="loading">🔄 刷新</el-button>
      </div>

      <div v-if="loading" class="loading">
        <el-icon class="is-loading"><Loading /></el-icon>
        <span>加载中...</span>
      </div>

      <template v-else>
        <el-card class="summary-card" v-if="summary">
          <template #header>
            <span>💡 AI分析</span>
          </template>
          <div class="summary-content">
            <p v-html="formatSummary(summary)"></p>
          </div>
        </el-card>

        <el-table :data="hotList" style="width: 100%" v-if="hotList.length">
          <el-table-column type="index" width="60" label="排名" />
          <el-table-column prop="title" label="话题" min-width="300">
            <template #default="{ row }">
              <a :href="row.link" target="_blank" class="topic-link">
                {{ row.title }}
              </a>
            </template>
          </el-table-column>
          <el-table-column prop="heat" label="热度" width="120">
            <template #default="{ row }">
              <span class="heat">🔥 {{ formatHeat(row.heat) }}</span>
            </template>
          </el-table-column>
        </el-table>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Loading } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const loading = ref(false)
const hotList = ref([])
const summary = ref('')

const loadData = async () => {
  loading.value = true
  try {
    const [hotRes, summaryRes] = await Promise.all([
      api.getXhsHot(),
      api.getXhsSummary()
    ])

    if (hotRes.data.code === 0) {
      hotList.value = hotRes.data.data.list || []
    }
    if (summaryRes.data.code === 0) {
      summary.value = summaryRes.data.data.summary || ''
    }
  } catch (e) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

const formatHeat = (heat) => {
  if (heat >= 10000) {
    return (heat / 10000).toFixed(1) + '万'
  }
  return heat
}

const formatSummary = (text) => {
  return text.replace(/\n/g, '<br>')
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.xhs-hot {
  padding: 40px;
  max-width: 1000px;
  margin: 0 auto;
}

.container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.back-btn {
  width: fit-content;
}

h2 {
  color: #303133;
}

.loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 40px;
  color: #909399;
}

.summary-card {
  margin-bottom: 20px;
}

.summary-content {
  line-height: 1.8;
  color: #606266;
}

.topic-link {
  color: #409eff;
  text-decoration: none;
}

.topic-link:hover {
  text-decoration: underline;
}

.heat {
  color: #f56c6c;
  font-weight: bold;
}
</style>
