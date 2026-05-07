<template>
  <div class="checkin-page">
    <el-alert
      v-if="conflictSchedule"
      :title="`课表签到【${conflictSchedule.course_name}】已到时间（${conflictSchedule.start_time}～${conflictSchedule.end_time}），当前正在手动签到`"
      type="warning"
      show-icon
      :closable="false"
      style="margin-bottom:12px"
    >
      <template #default>
        <el-button size="small" type="warning" plain @click="keepManual">继续手动签到</el-button>
        <el-button size="small" type="primary" style="margin-left:8px" @click="switchToSchedule">切换到课表签到</el-button>
      </template>
    </el-alert>
    <el-row :gutter="20">
      <el-col :xs="24" :md="14" class="mb-xs-12">
        <el-card class="camera-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>
                <el-icon><VideoCamera /></el-icon> 人脸识别签到
                <el-tag size="small" :type="cameraOwner === 'manual' ? 'primary' : cameraOwner === 'schedule' ? 'success' : 'info'" style="margin-left:8px">
                  {{ cameraOwner === 'manual' ? '手动' : cameraOwner === 'schedule' ? '课表' : '待机' }}
                </el-tag>
              </span>
              <el-tag v-if="isRunning && autoStopEnabled && cameraOwner === 'manual' && remainSec > 0" type="warning" size="small">
                <el-icon><Timer /></el-icon>
                {{ Math.floor(remainSec / 60) }}:{{ String(remainSec % 60).padStart(2, '0') }}
              </el-tag>
            </div>
          </template>
          <div class="camera-container">
            <video ref="videoRef" autoplay muted playsinline class="camera-video" v-show="isRunning" />
            <div v-if="lastResult" class="result-overlay" :class="lastResult.success ? 'success' : 'fail'">
              <el-icon size="40"><component :is="lastResult.success ? 'CircleCheck' : 'CircleClose'" /></el-icon>
              <p class="result-name">{{ lastResult.name || '未识别' }}</p>
              <p class="result-msg">{{ lastResult.message }}</p>
            </div>
            <div v-if="!isRunning" class="camera-placeholder">
              <el-icon size="60" color="#ccc"><VideoCamera /></el-icon>
              <p style="font-size: 13px;">请从列表中选择签到方式</p>
            </div>
          </div>
          <div class="status-bar" v-if="isRunning">
            <el-tag type="success" size="small" class="hidden-xs-only">自动识别中</el-tag>
            <span class="fps-text hidden-xs-only">间隔 {{ intervalSec }}s</span>
            <el-slider v-model="intervalSec" :min="1" :max="5" :step="1" style="width:80px; margin-right: 12px;" size="small" />
            <el-button type="danger" size="small" @click="stopCamera">停止识别</el-button>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :md="10">
        <el-card class="mode-card" :class="{ 'mode-active': cameraOwner === 'manual' }" shadow="hover">
          <template #header>
            <div class="card-header">
              <span><el-icon><User /></el-icon> 手动签到</span>
              <el-tag v-if="cameraOwner === 'manual'" type="primary" size="small">进行中</el-tag>
            </div>
          </template>
          <el-form label-width="70px" size="small">
            <el-form-item label="选择课程">
              <el-select v-model="manualCourseId" placeholder="选择课程（必选）" style="width:100%" :disabled="cameraOwner === 'manual'">
                <el-option v-for="c in courses" :key="c.id" :label="c.name" :value="c.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="定时关闭">
              <el-checkbox v-model="autoStopEnabled" :disabled="cameraOwner === 'manual'">启用</el-checkbox>
              <el-select v-if="autoStopEnabled" v-model="autoStopMinutes" size="small" style="width:90px;margin-left:8px" :disabled="cameraOwner === 'manual'">
                <el-option :value="1" label="1分钟" />
                <el-option :value="3" label="3分钟" />
                <el-option :value="5" label="5分钟" />
                <el-option :value="10" label="10分钟" />
                <el-option :value="15" label="15分钟" />
                <el-option :value="30" label="30分钟" />
              </el-select>
            </el-form-item>
          </el-form>
          <div v-if="manualCourseId && manualRate" class="rate-panel">
            <div class="rate-row">
              <span>应到人数</span><strong>{{ manualRate.enrolled_count }} 人</strong>
            </div>
            <div class="rate-row">
              <span>已签到</span><strong style="color:#52c41a">{{ manualRate.checked_in_count }} 人</strong>
            </div>
            <el-progress
              :percentage="manualRate.attendance_rate"
              :color="manualRate.attendance_rate >= 80 ? '#52c41a' : manualRate.attendance_rate >= 60 ? '#fa8c16' : '#ff4d4f'"
              :stroke-width="12"
              style="margin-top:8px"
            />
            <div style="text-align:center;font-size:13px;color:#666;margin-top:4px">
              出勤率 {{ manualRate.attendance_rate }}%
            </div>
          </div>
          <div style="margin-top:12px;display:flex;gap:8px">
            <el-button
              v-if="cameraOwner !== 'manual'"
              type="primary"
              :disabled="!manualCourseId || isRunning"
              style="flex:1"
              @click="startManual"
            >
              开始手动签到
            </el-button>
            <el-button
              v-if="cameraOwner === 'manual'"
              type="danger"
              style="flex:1"
              @click="stopCamera"
            >
              结束签到
            </el-button>
            <el-button size="small" text @click="refreshManualRate" v-if="manualCourseId">
              <el-icon><Refresh /></el-icon>
            </el-button>
          </div>
        </el-card>
        <el-card class="mode-card" :class="{ 'mode-active': cameraOwner === 'schedule' }" style="margin-top:12px" shadow="hover">
          <template #header>
            <div class="card-header">
              <span><el-icon><Calendar /></el-icon> 课表签到</span>
              <el-tag v-if="cameraOwner === 'schedule'" type="success" size="small">进行中</el-tag>
              <el-tag v-else-if="activeSchedule" type="warning" size="small">已屏蔽</el-tag>
              <el-tag v-else type="info" size="small">{{ nextSchedule ? '等待中' : '无课表' }}</el-tag>
            </div>
          </template>
          <div v-if="activeSchedule" class="schedule-info">
            <div class="info-row"><span>课程</span><strong>{{ activeSchedule.course_name }}</strong></div>
            <div class="info-row"><span>时间</span><strong>{{ activeSchedule.start_time }} ~ {{ activeSchedule.end_time }}</strong></div>
            <div class="info-row" v-if="activeSchedule.location"><span>地点</span><strong>{{ activeSchedule.location }}</strong></div>
            <el-tag type="success" size="small" style="margin-top:8px">当前时间段内</el-tag>
            <div v-if="scheduleBlocked" style="margin-top:8px">
              <el-alert type="warning" :closable="false" title="已被手动签到屏蔽" show-icon />
            </div>
          </div>
          <div v-else-if="nextSchedule" class="schedule-info">
            <div class="info-row"><span>下一节</span><strong>{{ nextSchedule.course_name }}</strong></div>
            <div class="info-row"><span>时间</span><strong>{{ nextSchedule.start_time }} ~ {{ nextSchedule.end_time }}</strong></div>
            <el-tag type="info" size="small" style="margin-top:8px">等待开始</el-tag>
          </div>
          <div v-else class="empty-tip">今日暂无课表安排</div>
        </el-card>
        <el-card class="today-list-card" style="margin-top:12px" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>今日签到（{{ todayRecords.length }}人）</span>
              <el-button size="small" text @click="loadTodayRecords"><el-icon><Refresh /></el-icon></el-button>
            </div>
          </template>
          <el-scrollbar max-height="260px">
            <div v-if="todayRecords.length === 0" class="empty-tip">暂无签到记录</div>
            <div v-for="record in todayRecords" :key="record.id" class="checkin-item">
              <el-avatar size="32" :style="{ background: getAvatarColor(record.user_name) }">
                {{ record.user_name?.charAt(0) }}
              </el-avatar>
              <div class="checkin-info">
                <span class="checkin-name">{{ record.user_name }}</span>
                <span class="checkin-sid">{{ record.student_id }}</span>
              </div>
              <div class="checkin-meta">
                <el-tag size="small" :type="record.status === 'present' ? 'success' : 'warning'">
                  {{ record.status === 'present' ? '正常' : '迟到' }}
                </el-tag>
                <span style="font-size:11px;color:#999">{{ formatTime(record.check_in_time) }}</span>
              </div>
            </div>
          </el-scrollbar>
        </el-card>
      </el-col>
    </el-row>
    <canvas ref="canvasRef" style="display:none" width="640" height="480" />
  </div>
</template>
<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { faceApi, attendanceApi, courseApi, scheduleApi, enrollmentApi } from '../api'
import dayjs from 'dayjs'
const videoRef = ref(null)
const canvasRef = ref(null)
const isRunning = ref(false)
const cameraOwner = ref(null)   
const intervalSec = ref(2)
const manualCourseId = ref(null)
const autoStopEnabled = ref(true)
const autoStopMinutes = ref(5)
const remainSec = ref(0)
const manualRate = ref(null)
const activeSchedule = ref(null)
const nextSchedule = ref(null)
const scheduleBlocked = ref(false)   
const conflictSchedule = ref(null)   
const lastResult = ref(null)
const todayRecords = ref([])
const courses = ref([])
let stream = null
let recognizeTimer = null
let autoStopTimer = null
let scheduleCheckTimer = null
const avatarColors = ['#1890ff', '#52c41a', '#fa8c16', '#eb2f96', '#722ed1', '#13c2c2']
const getAvatarColor = (name) => avatarColors[(name?.charCodeAt(0) || 0) % avatarColors.length]
const formatTime = (t) => dayjs(t).format('HH:mm:ss')
const startCamera = async (owner) => {
  if (isRunning.value) return
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480, facingMode: 'user' } })
    videoRef.value.srcObject = stream
    isRunning.value = true
    cameraOwner.value = owner
    startRecognizeLoop()
    if (owner === 'manual' && autoStopEnabled.value) {
      startAutoStopCountdown()
    }
  } catch (err) {
    ElMessage.error('无法访问摄像头：' + err.message)
  }
}
const stopCamera = () => {
  if (stream) { stream.getTracks().forEach(t => t.stop()); stream = null }
  if (recognizeTimer) { clearInterval(recognizeTimer); recognizeTimer = null }
  if (autoStopTimer) { clearInterval(autoStopTimer); autoStopTimer = null }
  isRunning.value = false
  cameraOwner.value = null
  remainSec.value = 0
  lastResult.value = null
  scheduleBlocked.value = false
  conflictSchedule.value = null
}
const startRecognizeLoop = () => {
  if (recognizeTimer) clearInterval(recognizeTimer)
  recognizeTimer = setInterval(async () => {
    if (!isRunning.value) return
    await doRecognize()
  }, intervalSec.value * 1000)
}
const startAutoStopCountdown = () => {
  if (autoStopTimer) clearInterval(autoStopTimer)
  remainSec.value = autoStopMinutes.value * 60
  autoStopTimer = setInterval(() => {
    remainSec.value--
    if (remainSec.value <= 0) {
      stopCamera()
      ElMessage.info(`已达到 ${autoStopMinutes.value} 分钟，摄像头已自动关闭`)
    }
  }, 1000)
}
watch(intervalSec, () => { if (isRunning.value) startRecognizeLoop() })
const doRecognize = async () => {
  const video = videoRef.value
  const canvas = canvasRef.value
  if (!video || !canvas) return
  const ctx = canvas.getContext('2d')
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height)
  const frameBase64 = canvas.toDataURL('image/jpeg', 0.8)
  const courseId = cameraOwner.value === 'manual'
    ? manualCourseId.value
    : activeSchedule.value?.course_id || null
  try {
    const result = await faceApi.recognize({ image_base64: frameBase64, course_id: courseId })
    lastResult.value = result
    if (result.success) {
      ElMessage({ message: result.message, type: result.already_checked_in ? 'warning' : 'success', duration: 3000 })
      await loadTodayRecords()
      if (cameraOwner.value === 'manual' && manualCourseId.value) {
        await refreshManualRate()
      }
    }
    setTimeout(() => { lastResult.value = null }, 3000)
  } catch (e) {}
}
const startManual = async () => {
  if (!manualCourseId.value) { ElMessage.warning('请先选择课程'); return }
  await startCamera('manual')
  await refreshManualRate()
  ElMessage.success('手动签到已开启')
}
const refreshManualRate = async () => {
  if (!manualCourseId.value) return
  try {
    manualRate.value = await enrollmentApi.attendanceRate(manualCourseId.value)
  } catch (e) {}
}
watch(manualCourseId, async (val) => {
  if (val) await refreshManualRate()
  else manualRate.value = null
})
const checkSchedule = async () => {
  try {
    const res = await scheduleApi.current()
    const prevActive = activeSchedule.value
    if (res.active) {
      activeSchedule.value = res
      if (res.auto_checkin) {
        if (cameraOwner.value === 'manual') {
          if (!scheduleBlocked.value && !conflictSchedule.value) {
            conflictSchedule.value = res
          }
        } else if (cameraOwner.value === null) {
          scheduleBlocked.value = false
          await startCamera('schedule')
          ElMessage.success(`课表签到已自动开启：${res.course_name}`)
        }
      }
    } else {
      if (prevActive?.active && cameraOwner.value === 'schedule') {
        stopCamera()
        ElMessage.info('课表时间段已结束，签到已自动停止')
      }
      activeSchedule.value = null
      conflictSchedule.value = null
      scheduleBlocked.value = false
    }
  } catch (e) {}
}
const loadTodaySchedules = async () => {
  try {
    const all = await scheduleApi.list()
    const todayWeekday = (new Date().getDay() + 6) % 7  
    const now = new Date().toTimeString().slice(0, 5)
    const todaySlots = all.filter(s => s.weekday === todayWeekday && s.is_active && s.start_time > now)
    todaySlots.sort((a, b) => a.start_time.localeCompare(b.start_time))
    nextSchedule.value = todaySlots[0] || null
  } catch (e) {}
}
const keepManual = () => {
  scheduleBlocked.value = true
  conflictSchedule.value = null
  ElMessage.info('已屏蔽本次课表自动签到，手动签到继续')
}
const switchToSchedule = async () => {
  const sched = conflictSchedule.value
  conflictSchedule.value = null
  scheduleBlocked.value = false
  stopCamera()
  await startCamera('schedule')
  ElMessage.success(`已切换到课表签到：${sched.course_name}`)
}
const loadCourses = async () => {
  try { courses.value = await courseApi.list() } catch (e) {}
}
const loadTodayRecords = async () => {
  try {
    const today = dayjs().format('YYYY-MM-DD')
    const res = await attendanceApi.list({ start_date: today, end_date: today, page_size: 100 })
    todayRecords.value = res.items || []
  } catch (e) {}
}
onMounted(async () => {
  await Promise.all([loadCourses(), loadTodayRecords(), loadTodaySchedules()])
  await checkSchedule()
  scheduleCheckTimer = setInterval(checkSchedule, 60 * 1000)
})
onUnmounted(() => {
  stopCamera()
  if (scheduleCheckTimer) clearInterval(scheduleCheckTimer)
})
</script>
<style scoped>
.checkin-page { padding-bottom: 24px; }
.camera-card { margin-bottom: 0; border-radius: 8px; }
.mode-card { margin-bottom: 0; border-radius: 8px; border: 2px solid transparent; transition: border-color 0.2s, box-shadow 0.2s; }
.today-list-card { margin-bottom: 0; border-radius: 8px; }
.mode-card.mode-active { border-color: #1890ff; box-shadow: 0 4px 12px rgba(24,144,255,0.15); }
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.camera-container {
  position: relative;
  background: #000;
  border-radius: 8px;
  overflow: hidden;
  aspect-ratio: 4/3;
  display: flex;
  align-items: center;
  justify-content: center;
}
.camera-video {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transform: scaleX(-1);
}
.camera-placeholder {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  color: #666;
  text-align: center;
  white-space: nowrap;
}
.result-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: white;
  animation: fadeIn 0.3s;
}
.result-overlay.success { background: rgba(82, 196, 26, 0.85); }
.result-overlay.fail { background: rgba(255, 77, 79, 0.85); }
.result-name { font-size: 24px; font-weight: 700; }
.result-msg { font-size: 14px; }
@keyframes fadeIn {
  from { opacity: 0; transform: scale(0.9); }
  to { opacity: 1; transform: scale(1); }
}
.status-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 0 0;
}
.fps-text { font-size: 12px; color: #999; }
.rate-panel {
  background: #f8f9ff;
  border-radius: 8px;
  padding: 12px;
  margin-top: 8px;
}
.rate-row {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  color: #666;
  margin-bottom: 4px;
}
.schedule-info {
  font-size: 13px;
}
.info-row {
  display: flex;
  justify-content: space-between;
  padding: 4px 0;
  border-bottom: 1px solid #f0f0f0;
  color: #666;
}
.empty-tip { text-align: center; color: #ccc; padding: 20px 0; font-size: 13px; }
.checkin-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}
.checkin-info { flex: 1; display: flex; flex-direction: column; }
.checkin-name { font-weight: 600; font-size: 13px; }
.checkin-sid { font-size: 11px; color: #999; }
.checkin-meta { display: flex; flex-direction: column; align-items: flex-end; gap: 2px; }
@media (max-width: 767px) {
  .mb-xs-12 {
    margin-bottom: 12px;
  }
}
</style>
