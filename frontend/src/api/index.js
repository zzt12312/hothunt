import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 60000
})

export default {
  // 视频摘要
  getVideoSummary(url) {
    return api.post('/video/summary', { url })
  },
  getVideoHistory(page, size) {
    return api.get('/video/history', { params: { page, size } })
  },

  // 小红书热点
  getXhsHot() {
    return api.get('/xhs/hot')
  },
  getXhsSummary() {
    return api.get('/xhs/summary')
  },

  // 飞书
  sendFeishu() {
    return api.post('/feishu/send')
  },
  getFeishuConfig() {
    return api.get('/feishu/config')
  },
  setFeishuConfig(config) {
    return api.post('/feishu/config', config)
  },

  // 趋势
  getTrendData(days) {
    return api.get('/trend/data', { params: { days } })
  }
}