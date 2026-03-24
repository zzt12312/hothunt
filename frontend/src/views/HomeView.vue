<template>
  <div class="home">
    <div class="header">
      <h1>🕸️ 热点捕手 HotHunter</h1>
      <p>AI驱动的社交媒体内容聚合助手</p>
    </div>

    <div class="cards">
      <el-card class="card" @click="$router.push('/video')">
        <div class="card-content">
          <div class="icon">📺</div>
          <h3>B站视频摘要</h3>
          <p>输入B站链接，AI自动生成视频摘要</p>
        </div>
      </el-card>

      <el-card class="card" @click="$router.push('/xhs')">
        <div class="card-content">
          <div class="icon">📕</div>
          <h3>小红书热点</h3>
          <p>获取今日热点话题，AI分析趋势</p>
        </div>
      </el-card>

      <el-card class="card" @click="$router.push('/trend')">
        <div class="card-content">
          <div class="icon">📊</div>
          <h3>趋势大屏</h3>
          <p>可视化热点趋势，数据一览无余</p>
        </div>
      </el-card>

      <el-card class="card" @click="$router.push('/settings')">
        <div class="card-content">
          <div class="icon">⚙️</div>
          <h3>设置</h3>
          <p>配置飞书推送等高级功能</p>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
</script>

<style scoped>
.home {
  padding: 40px;
  max-width: 1200px;
  margin: 0 auto;
}

.header {
  text-align: center;
  margin-bottom: 40px;
}

.header h1 {
  font-size: 36px;
  color: #303133;
  margin-bottom: 10px;
}

.header p {
  font-size: 16px;
  color: #909399;
}

.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.card {
  cursor: pointer;
  transition: transform 0.3s, box-shadow 0.3s;
}

.card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
}

.card-content {
  text-align: center;
  padding: 20px;
}

.icon {
  font-size: 48px;
  margin-bottom: 15px;
}

.card-content h3 {
  margin-bottom: 10px;
  color: #303133;
}

.card-content p {
  color: #909399;
  font-size: 14px;
}
</style>