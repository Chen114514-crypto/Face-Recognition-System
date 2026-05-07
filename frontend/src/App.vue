<template>
  <router-view v-if="isPublicPage" />
  <el-container v-else class="app-wrapper">
    <el-aside width="220px" class="sidebar hidden-xs-only">
      <LayoutSidebar />
    </el-aside>
    
    <el-drawer
      v-model="drawerVisible"
      direction="ltr"
      :with-header="false"
      size="240px"
      class="mobile-drawer hidden-sm-and-up"
    >
      <LayoutSidebar @close="drawerVisible = false" />
    </el-drawer>

    <el-container>
      <el-header class="header">
        <div class="header-left">
          <el-icon class="hamburger hidden-sm-and-up" @click="drawerVisible = true"><Expand /></el-icon>
          <span class="page-title hidden-xs-only">{{ $route.meta.title }}</span>
          <span class="page-title hidden-sm-and-up" style="font-size: 16px;">{{ $route.meta.title }}</span>
        </div>
        <div class="header-right">
          <el-tag class="hidden-xs-only">{{ currentTime }}</el-tag>
          <el-button type="primary" size="small" plain @click="goToCheckin" class="hidden-xs-only">
            <el-icon><VideoCamera /></el-icon> 开始签到
          </el-button>
          
          <el-button type="primary" size="small" circle @click="goToCheckin" class="hidden-sm-and-up">
            <el-icon><VideoCamera /></el-icon>
          </el-button>

          <el-dropdown @command="handleCommand">
            <el-button size="small" text>
              <el-icon><UserFilled /></el-icon>
              <span class="hidden-xs-only" style="margin-left:4px">{{ currentUser?.name || '管理员' }}</span>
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
import LayoutSidebar from './components/LayoutSidebar.vue'

const router = useRouter()
const route = useRoute()
const currentTime = ref('')
const currentUser = ref(null)
const drawerVisible = ref(false)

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
}
.header {
  background: #fff;
  border-bottom: 1px solid #eee;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  box-shadow: 0 1px 4px rgba(0,21,41,.08);
}
@media (min-width: 768px) {
  .header { padding: 0 24px; }
}
.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}
.hamburger {
  font-size: 20px;
  cursor: pointer;
  color: #333;
}
.page-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}
.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}
@media (min-width: 768px) {
  .header-right { gap: 12px; }
}
.main-content {
  background: #f0f2f5;
  overflow-y: auto;
  padding: 12px;
}
@media (min-width: 768px) {
  .main-content { padding: 24px; }
}

.mobile-drawer .el-drawer__body {
  padding: 0;
}

@media (max-width: 767px) {
  .el-dialog {
    width: 90% !important;
  }
  .mb-xs-12 {
    margin-bottom: 12px;
  }
}
</style>
