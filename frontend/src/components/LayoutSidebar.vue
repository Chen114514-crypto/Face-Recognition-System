<template>
  <div class="sidebar-container">
    <div class="logo">
      <el-icon size="28" color="#fff"><Camera /></el-icon>
      <span>人脸签到系统</span>
    </div>
    <el-menu
      :default-active="$route.path"
      router
      background-color="#001529"
      text-color="#ccc"
      active-text-color="#1890ff"
      class="sidebar-menu"
      @select="handleSelect"
    >
      <el-menu-item index="/checkin">
        <el-icon><VideoCamera /></el-icon>
        <span>人脸签到</span>
      </el-menu-item>
      <el-menu-item index="/attendance">
        <el-icon><List /></el-icon>
        <span>签到记录</span>
      </el-menu-item>
      <el-menu-item index="/users">
        <el-icon><User /></el-icon>
        <span>用户管理</span>
      </el-menu-item>
      <el-menu-item index="/courses">
        <el-icon><Notebook /></el-icon>
        <span>课程管理</span>
      </el-menu-item>
      <el-menu-item index="/schedule">
        <el-icon><Calendar /></el-icon>
        <span>课表管理</span>
      </el-menu-item>
      <el-menu-item index="/dashboard">
        <el-icon><DataAnalysis /></el-icon>
        <span>数据统计</span>
      </el-menu-item>
    </el-menu>
    <div class="sidebar-footer">
      <div class="status-indicator">
        <span class="pulsing-dot"></span>
        <span>系统运行中</span>
      </div>
    </div>
  </div>
</template>

<script setup>
const emit = defineEmits(['close'])
const handleSelect = () => {
  emit('close')
}
</script>

<style scoped>
.sidebar-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: #001529;
}
.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 20px 16px;
  color: white;
  font-size: 16px;
  font-weight: 600;
  border-bottom: 1px solid rgba(255,255,255,0.1);
  background: #000c17;
}
.sidebar-menu {
  flex: 1;
  border-right: none !important;
}
.sidebar-menu .el-menu-item {
  height: 50px;
  line-height: 50px;
}
.sidebar-menu .el-menu-item.is-active {
  background-color: #1890ff !important;
  color: white !important;
}
.sidebar-footer {
  padding: 16px;
  display: flex;
  justify-content: center;
  align-items: center;
  border-top: 1px solid rgba(255,255,255,0.05);
}
.status-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  background: rgba(82, 196, 26, 0.1);
  border: 1px solid rgba(82, 196, 26, 0.2);
  color: #52c41a;
  padding: 6px 16px;
  border-radius: 16px;
  font-size: 13px;
  font-weight: 500;
  transition: all 0.3s;
  cursor: default;
}
.status-indicator:hover {
  background: rgba(82, 196, 26, 0.15);
  box-shadow: 0 0 8px rgba(82, 196, 26, 0.2);
}
.pulsing-dot {
  width: 8px;
  height: 8px;
  background-color: #52c41a;
  border-radius: 50%;
  position: relative;
}
.pulsing-dot::after {
  content: "";
  position: absolute;
  top: -4px;
  left: -4px;
  right: -4px;
  bottom: -4px;
  border-radius: 50%;
  border: 2px solid #52c41a;
  animation: pulse-anim 2s infinite ease-out;
}
@keyframes pulse-anim {
  0% { transform: scale(0.5); opacity: 1; }
  100% { transform: scale(1.5); opacity: 0; }
}
</style>
