<template>
  <router-view v-if="isPublicPage" />
  <el-container v-else class="app-wrapper">
    <el-aside width="220px" class="sidebar">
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
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="header-left">
          <span class="page-title">{{ $route.meta.title }}</span>
        </div>
        <div class="header-right">
          <el-tag>{{ currentTime }}</el-tag>
          <el-button type="primary" size="small" plain @click="goToCheckin">
            <el-icon><VideoCamera /></el-icon> 开始签到
          </el-button>
          <el-dropdown @command="handleCommand">
            <el-button size="small" text>
              <el-icon><UserFilled /></el-icon>
              {{ currentUser?.name || '管理员' }}
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item disabled>{{ currentUser?.username }}</el-dropdown-item>
                <el-dropdown-item command="account">
                  <el-icon><User /></el-icon> 账号管理
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon> 退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>
<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
const router = useRouter()
const route = useRoute()
const currentTime = ref('')
const currentUser = ref(null)
const PUBLIC_PATHS = ['/login', '/register']
const isPublicPage = computed(() => PUBLIC_PATHS.includes(route.path))
let timer = null
const updateTime = () => {
  currentTime.value = new Date().toLocaleString('zh-CN')
}
const goToCheckin = () => router.push('/checkin')
const handleCommand = async (cmd) => {
  if (cmd === 'account') {
    router.push('/account')
  } else if (cmd === 'logout') {
    await ElMessageBox.confirm('确认退出登录？', '提示', { type: 'warning' })
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    ElMessage.success('已退出登录')
    router.push('/login')
  }
}
const syncUser = () => {
  const userStr = localStorage.getItem('user')
  if (userStr) currentUser.value = JSON.parse(userStr)
}

onMounted(() => {
  updateTime()
  timer = setInterval(updateTime, 1000)
  syncUser()
  window.addEventListener('storage', syncUser)
})
onUnmounted(() => {
  clearInterval(timer)
  window.removeEventListener('storage', syncUser)
})
</script>
<style>
.app-wrapper {
  height: 100vh;
  overflow: hidden;
}
.sidebar {
  background: #001529;
  display: flex;
  flex-direction: column;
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
.header {
  background: #fff;
  border-bottom: 1px solid #eee;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  box-shadow: 0 1px 4px rgba(0,21,41,.08);
}
.page-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}
.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}
.main-content {
  background: #f0f2f5;
  overflow-y: auto;
  padding: 24px;
}
</style>
