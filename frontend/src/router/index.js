import { createRouter, createWebHistory } from 'vue-router'
const PUBLIC_ROUTES = ['/login', '/register']
const routes = [
  { path: '/', redirect: '/checkin' },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录', public: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue'),
    meta: { title: '注册', public: true }
  },
  {
    path: '/checkin',
    name: 'CheckIn',
    component: () => import('../views/CheckIn.vue'),
    meta: { title: '人脸签到' }
  },
  {
    path: '/attendance',
    name: 'Attendance',
    component: () => import('../views/AttendanceList.vue'),
    meta: { title: '签到记录' }
  },
  {
    path: '/users',
    name: 'Users',
    component: () => import('../views/UserManagement.vue'),
    meta: { title: '用户管理' }
  },
  {
    path: '/courses',
    name: 'Courses',
    component: () => import('../views/CourseManagement.vue'),
    meta: { title: '课程管理' }
  },
  {
    path: '/schedule',
    name: 'Schedule',
    component: () => import('../views/ScheduleManagement.vue'),
    meta: { title: '课表管理' }
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('../views/Dashboard.vue'),
    meta: { title: '数据统计' }
  },
  {
    path: '/account',
    name: 'AccountSettings',
    component: () => import('../views/AccountSettings.vue'),
    meta: { title: '账号管理' }
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/checkin'
  }
]
const router = createRouter({
  history: createWebHistory(),
  routes
})
router.beforeEach((to) => {
  document.title = `${to.meta.title || ''} - 人脸签到系统`
  const isPublic = PUBLIC_ROUTES.includes(to.path)
  const token = localStorage.getItem('token')
  if (!isPublic && !token) {
    return '/login'
  }
  if (isPublic && token && (to.path === '/login' || to.path === '/register')) {
    return '/'
  }
})
export default router
