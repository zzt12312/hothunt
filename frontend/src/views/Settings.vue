<template>
  <div class="settings">
    <div class="container">
      <el-button class="back-btn" @click="$router.push('/')">
        ← 返回首页
      </el-button>

      <h2>⚙️ 设置</h2>

      <el-card class="config-card">
        <template #header>
          <span>📨 飞书机器人配置</span>
        </template>

        <el-form :model="form" label-width="120px">
          <el-form-item label="Webhook地址">
            <el-input
              v-model="form.webhook_url"
              placeholder="请输入飞书机器人Webhook地址"
            />
          </el-form-item>

          <el-form-item label="开启定时推送">
            <el-switch v-model="form.push_enabled" />
          </el-form-item>

          <el-form-item label="推送时间" v-if="form.push_enabled">
            <el-time-select
              v-model="form.push_time"
              start="06:00"
              end="22:00"
              step="00:30"
              placeholder="选择时间"
            />
          </el-form-item>

          <el-form-item>
            <el-button type="primary" @click="saveConfig" :loading="saving">
              保存配置
            </el-button>
            <el-button @click="testSend">测试发送</el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const form = ref({
  webhook_url: '',
  push_enabled: false,
  push_time: '09:00'
})
const saving = ref(false)

const loadConfig = async () => {
  try {
    const res = await api.getFeishuConfig()
    if (res.data.code === 0) {
      const data = res.data.data
      form.value.webhook_url = data.webhook_url
      form.value.push_enabled = data.push_enabled
      form.value.push_time = `${String(data.push_hour).padStart(2, '0')}:${String(data.push_minute).padStart(2, '0')}`
    }
  } catch (e) {
    ElMessage.error('加载配置失败')
  }
}

const saveConfig = async () => {
  saving.value = true
  try {
    const [hour, minute] = form.value.push_time.split(':').map(Number)
    const res = await api.setFeishuConfig({
      webhook_url: form.value.webhook_url,
      push_enabled: form.value.push_enabled,
      push_hour: hour,
      push_minute: minute
    })
    if (res.data.code === 0) {
      ElMessage.success('保存成功')
    }
  } catch (e) {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

const testSend = async () => {
  try {
    const res = await api.sendFeishu()
    if (res.data.code === 0) {
      ElMessage.success('发送成功')
    } else {
      ElMessage.error(res.data.message)
    }
  } catch (e) {
    ElMessage.error('发送失败')
  }
}

onMounted(() => {
  loadConfig()
})
</script>

<style scoped>
.settings {
  padding: 40px;
  max-width: 600px;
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
</style>
