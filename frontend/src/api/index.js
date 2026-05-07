import axios from 'axios'
import { ElMessage } from 'element-plus'
const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      } else {
        const msg = error.response?.data?.detail || '账号或密码错误'
        import('element-plus').then(({ ElMessage }) => ElMessage.error(msg))
      }
      return Promise.reject(error)
    }
    const msg = error.response?.data?.detail || error.message || '请求失败'
    import('element-plus').then(({ ElMessage }) => ElMessage.error(msg))
    return Promise.reject(error)
  }
)
export const userApi = {
  list: (params) => api.get('/users', { params }),
  get: (id) => api.get(`/users/${id}`),
  create: (data) => api.post('/users', data),
  update: (id, data) => api.put(`/users/${id}`, data),
  delete: (id) => api.delete(`/users/${id}`),
  clearFace: (id) => api.delete(`/users/${id}/face`),
}
export const faceApi = {
  register: (data) => api.post('/face/register', data),
  recognize: (data) => api.post('/face/recognize', data),
  getPhoto: (userId) => `/api/face/photo/${userId}`,
}
export const attendanceApi = {
  list: (params) => api.get('/attendance', { params }),
  create: (data) => api.post('/attendance', data),
  checkout: (id) => api.put(`/attendance/${id}/checkout`),
  delete: (id) => api.delete(`/attendance/${id}`),
  todayStats: () => api.get('/attendance/stats/today'),
}
export const courseApi = {
  list: () => api.get('/courses'),
  create: (data) => api.post('/courses', data),
  update: (id, data) => api.put(`/courses/${id}`, data),
  delete: (id) => api.delete(`/courses/${id}`),
}
export const statsApi = {
  overview: () => api.get('/stats'),
}
export const authApi = {
  captcha: () => api.get('/auth/captcha'),
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
  getMe: () => api.get('/auth/me'),
  updateMe: (data) => api.put('/auth/me', data),
  updatePassword: (data) => api.put('/auth/password', data),
}
export const scheduleApi = {
  list: (params) => api.get('/schedules', { params }),
  current: () => api.get('/schedules/current'),
  create: (data) => api.post('/schedules', data),
  update: (id, data) => api.put(`/schedules/${id}`, data),
  delete: (id) => api.delete(`/schedules/${id}`),
  upsert: (data) => api.post('/schedules/upsert', data),
  batchSet: (data) => api.post('/schedules/batch-set', data),
  presetSlots: () => api.get('/schedules/preset-slots'),
}
export const enrollmentApi = {
  list: (courseId, tc = '') => api.get(`/courses/${courseId}/enrollments`, { params: { teaching_class: tc } }),
  add: (courseId, userIds, tc = '') => api.post(`/courses/${courseId}/enrollments`, { user_ids: userIds, teaching_class: tc }),
  remove: (courseId, userId, tc = '') => api.delete(`/courses/${courseId}/enrollments/${userId}`, { params: { teaching_class: tc } }),
  attendanceRate: (courseId, date, tc = '') => api.get(`/courses/${courseId}/attendance-rate`, { params: { target_date: date, teaching_class: tc } }),
}
export default api
