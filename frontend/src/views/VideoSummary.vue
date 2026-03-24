<template>
  <div class="video-summary">
    <div class="container">
      <el-button class="back-btn" @click="$router.push('/')">
        ← 返回首页
      </el-button>

      <h2>📺 B站视频摘要</h2>

      <el-input
        v-model="videoUrl"
        placeholder="请输入B站视频链接，如: https://www.bilibili.com/video/BVxxx"
        size="large"
        @keyup.enter="handleSubmit"
      >
        <template #append>
          <el-button type="primary" @click="handleSubmit" :loading="loading">
            生成摘要
          </el-button>
        </template>
      </el-input>

      <div v-if="loading" class="loading">
        <el-icon class="is-loading"><Loading /></el-icon>
        <span>{{ loadingText }}</span>
      </div>

      <el-card v-if="result" class="result-card">
        <template #header>
          <div class="result-header">
            <span>{{ result.video_info?.title }}</span>
          </div>
        </template>
        <div class="result-content">
          <p class="author">👤 {{ result.video_info?.author }}</p>
          <el-divider />
          <div class="summary">
            <h4>📝 AI摘要</h4>
            <p>{{ result.summary }}</p>
          </div>
        </div>
      </el-card>

      <el-empty v-if="error" :description="error" />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Loading } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const videoUrl = ref('')
const loading = ref(false)
const loadingText = ref('正在获取视频信息...')
const result = ref(null)
const error = ref('')

const handleSubmit = async () => {
  if (!videoUrl.value) {
    ElMessage.warning('请输入视频链接')
    return
  }

  loading.value = true
  error.value = ''
  result.value = null
  loadingText.value = '正在获取视频信息...'

  try {
    loadingText.value = '正在获取字幕...'
    const res = await api.getVideoSummary(videoUrl.value)

    if (res.data.code === 0) {
      result.value = res.data.data
      ElMessage.success(res.data.data.from_cache ? '从缓存获取' : '生成成功')
    } else {
      error.value = res.data.message
    }
  } catch (e) {
    error.value = '请求失败，请稍后重试'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.video-summary {
  padding: 40px;
  max-width: 800px;
  margin: 0 auto;
}

.container {
  display: flex;
  flex-direction: column;
  gap: 20px;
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

.result-card {
  margin-top: 20px;
}

.result-header {
  font-weight: bold;
}

.author {
  color: #909399;
  margin-bottom: 10px;
}

.summary h4 {
  margin-bottom: 10px;
  color: #303133;
}

.summary p {
  line-height: 1.8;
  color: #606266;
}
</style>
