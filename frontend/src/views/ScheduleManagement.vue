<template>
  <div class="schedule-page">
    <el-card class="toolbar-card" shadow="hover">
      <div class="toolbar-row">
        <div class="toolbar-left">
          <span>第</span>
          <el-select v-model="selectedWeek" style="width: 100px" @change="loadWeekSchedules">
            <el-option v-for="w in 16" :key="w" :value="w" :label="`${w}周`" />
          </el-select>
          <span>课表</span>
        </div>
        <div class="toolbar-right">
          <el-select v-model="rangeStart" style="width: 90px">
            <el-option v-for="w in 16" :key="`s-${w}`" :value="w" :label="`${w}周`" />
          </el-select>
          <span style="color: #666">至</span>
          <el-select v-model="rangeEnd" style="width: 90px">
            <el-option v-for="w in 16" :key="`e-${w}`" :value="w" :label="`${w}周`" />
          </el-select>
          <el-button type="primary" :loading="applying" @click="applyRange" plain>
            <el-icon><CopyDocument /></el-icon> 批量应用当前周排课
          </el-button>
        </div>
      </div>
    </el-card>
    <el-card shadow="hover" class="schedule-grid-card">
      <el-table :data="slots" border v-loading="loading" class="custom-schedule-table">
        <el-table-column prop="label" label="时段" width="180">
          <template #default="{ row }">
            <div class="slot-label">{{ row.label }}</div>
            <div class="slot-time">{{ row.start_time }} - {{ row.end_time }}</div>
          </template>
        </el-table-column>
        <el-table-column v-for="(d, dayIdx) in weekdays" :key="d" :label="d" min-width="150" align="center">
          <template #default="{ row }">
            <div class="cell-content" @click="openCellDialog(dayIdx, row.slot_key)" :class="{ 'has-course': cellData(dayIdx, row.slot_key) }">
              <template v-if="cellData(dayIdx, row.slot_key)">
                <div class="cell-course">{{ cellData(dayIdx, row.slot_key).course_name }}</div>
                <div class="cell-class" v-if="cellData(dayIdx, row.slot_key).teaching_class">
                  <el-tag size="small" type="success" effect="plain">{{ cellData(dayIdx, row.slot_key).teaching_class }}</el-tag>
                </div>
                <div class="cell-location" v-if="cellData(dayIdx, row.slot_key).location">
                  <el-icon><Location /></el-icon> {{ cellData(dayIdx, row.slot_key).location }}
                </div>
              </template>
              <div v-else class="cell-empty">
                <el-icon><Plus /></el-icon> 排课
              </div>
            </div>
          </template>
        </el-table-column>
      </el-table>
      <div class="tip">
        提示：点击上方表格单元格进行排课。可以通过为同一课程指定不同的“教学班”来隔离不同时间段的学生名单。
      </div>
    </el-card>
    <el-card class="enroll-card" shadow="hover">
      <template #header>
        <div class="enroll-header">
          <div class="enroll-title">
            <el-icon><User /></el-icon> 课程名单管理 
          </div>
          <div class="enroll-controls">
            <el-select
              v-model="rosterCourseId"
              filterable
              clearable
              placeholder="1. 选择课程"
              style="width: 180px"
              @change="onRosterChange"
            >
              <el-option v-for="c in courses" :key="c.id" :label="c.name" :value="c.id" />
            </el-select>
            <el-select
              v-model="rosterTeachingClass"
              filterable
              allow-create
              clearable
              placeholder="2. 教学班 (可直接输入)"
              style="width: 180px"
              @change="onRosterChange"
              :disabled="!rosterCourseId"
            >
              <el-option v-for="cls in activeClassesForCourse" :key="cls" :label="cls || '默认班级'" :value="cls" />
            </el-select>
          </div>
        </div>
      </template>
      <el-row :gutter="24">
        <el-col :span="12">
          <div class="panel-box">
            <div class="panel-title">
              <span>已在名单 <el-tag size="small" type="info" round>{{ enrolled.length }}</el-tag></span>
              <el-button size="small" type="danger" plain @click="removeAll" :disabled="!rosterCourseId || !enrolled.length">清空</el-button>
            </div>
            <div class="panel-content">
              <el-scrollbar height="320px">
                <div v-if="!rosterCourseId" class="empty-tip"><el-empty description="请先选择课程和教学班" :image-size="60" /></div>
                <div v-else-if="enrolled.length === 0" class="empty-tip"><el-empty description="暂无学生" :image-size="60" /></div>
                <div v-for="u in enrolled" :key="u.user_id" class="student-row">
                  <el-avatar size="32" :style="{ background: getColor(u.name), flexShrink: 0 }">{{ u.name?.charAt(0) }}</el-avatar>
                  <div class="student-info">
                    <span class="sname">{{ u.name }}</span>
                    <span class="ssid">{{ u.student_id }}</span>
                    <el-tag v-if="!u.has_face" size="small" type="warning" effect="dark">未注册人脸</el-tag>
                  </div>
                  <el-button size="small" type="danger" text @click="removeStudent(u.user_id)">移除</el-button>
                </div>
              </el-scrollbar>
            </div>
          </div>
        </el-col>
        <el-col :span="12">
          <div class="panel-box">
            <div class="panel-title">
              <span>未添加学生</span>
              <div>
                <el-input v-model="searchKeyword" placeholder="搜索姓名/学号..." size="small" clearable style="width: 140px; margin-right: 8px;" />
                <el-button size="small" type="primary" plain @click="addAll" :disabled="!rosterCourseId || !availableUsers.length">全部添加</el-button>
              </div>
            </div>
            <div class="panel-content">
              <el-scrollbar height="320px">
                <div v-if="!rosterCourseId" class="empty-tip"><el-empty description="请先选择课程和教学班" :image-size="60" /></div>
                <div v-else-if="availableUsers.length === 0" class="empty-tip">
                  <el-empty :description="searchKeyword ? '无匹配结果' : '没有可添加学生'" :image-size="60" />
                </div>
                <div v-for="u in availableUsers" :key="u.id" class="student-row">
                  <el-avatar size="32" :style="{ background: getColor(u.name), flexShrink: 0 }">{{ u.name?.charAt(0) }}</el-avatar>
                  <div class="student-info">
                    <span class="sname">{{ u.name }}</span>
                    <span class="ssid">{{ u.student_id }}</span>
                    <el-tag v-if="!u.has_face" size="small" type="warning" effect="dark">未注册人脸</el-tag>
                  </div>
                  <el-button size="small" type="primary" text @click="addStudent(u.id)">添加</el-button>
                </div>
              </el-scrollbar>
            </div>
          </div>
        </el-col>
      </el-row>
    </el-card>
    <el-dialog v-model="cellDialogVisible" title="时段排课" width="450px" @closed="closeCellDialog" custom-class="cell-dialog">
      <el-form label-width="85px" :model="cellForm">
        <el-form-item label="选择课程">
          <el-select v-model="cellForm.course_id" placeholder="必填，请选择一门课程" filterable clearable style="width: 100%">
            <el-option v-for="c in courses" :key="c.id" :label="`${c.name} ${c.code ? '('+c.code+')' : ''}`" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="教学班">
          <el-input v-model="cellForm.teaching_class" placeholder="如: 一班、周一班 (以区分不同学生名单)" clearable />
        </el-form-item>
        <el-form-item label="上课地点">
          <el-input v-model="cellForm.location" placeholder="如: A栋301" clearable />
        </el-form-item>
        <el-form-item label="自动签到">
          <el-switch v-model="cellForm.auto_checkin" active-text="允许当堂人脸签到" />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button type="danger" @click="clearCell" v-if="cellForm.originalExists" plain>清空此时段</el-button>
          <div style="flex: 1"></div>
          <el-button @click="cellDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="saveCell" :disabled="!cellForm.course_id">保存配置</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>
<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { CopyDocument, Location, Plus, User } from '@element-plus/icons-vue'
import { scheduleApi, courseApi, enrollmentApi, userApi } from '../api'
const weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
const slots = ref([])
const courses = ref([])
const loading = ref(false)
const applying = ref(false)
const selectedWeek = ref(1)
const rangeStart = ref(1)
const rangeEnd = ref(16)
const scheduleMap = ref({})
const cellDialogVisible = ref(false)
const cellForm = ref({ course_id: null, teaching_class: '', location: '', auto_checkin: true, weekday: 0, slot_key: '', originalExists: false })
const rosterCourseId = ref(null)
const rosterTeachingClass = ref('')
const enrolled = ref([])
const allUsers = ref([])
const searchKeyword = ref('')
const colors = ['#1890ff', '#52c41a', '#fa8c16', '#eb2f96', '#722ed1', '#13c2c2']
const getColor = (name) => colors[(name?.charCodeAt(0) || 0) % colors.length]
const keyOf = (weekday, slotKey) => `${weekday}-${slotKey}`
const cellData = (weekday, slotKey) => scheduleMap.value[keyOf(weekday, slotKey)]
const activeClassesForCourse = computed(() => {
  if (!rosterCourseId.value) return []
  const classes = new Set()
  Object.values(scheduleMap.value).forEach(s => {
    if (s.course_id === rosterCourseId.value) classes.add(s.teaching_class || '')
  })
  return Array.from(classes)
})
const enrolledIds = computed(() => new Set(enrolled.value.map(e => e.user_id)))
const availableUsers = computed(() => {
  if (!rosterCourseId.value) return []
  const kw = searchKeyword.value.trim().toLowerCase()
  return allUsers.value.filter(u =>
    !enrolledIds.value.has(u.id) &&
    (!kw || u.name.toLowerCase().includes(kw) || u.student_id.toLowerCase().includes(kw))
  )
})
const loadSlots = async () => {
  const res = await scheduleApi.presetSlots()
  const orderedKeys = ['AM1', 'AM2', 'PM1', 'PM2', 'EV1', 'EV2']
  slots.value = orderedKeys.map(k => ({ slot_key: k, ...res[k] })).filter(Boolean)
}
const loadCourses = async () => {
  courses.value = await courseApi.list()
}
const loadWeekSchedules = async () => {
  loading.value = true
  try {
    const rows = await scheduleApi.list({ week_number: selectedWeek.value })
    const map = {}
    rows.forEach(r => { if (r.slot_key) map[keyOf(r.weekday, r.slot_key)] = r })
    scheduleMap.value = map
  } finally {
    loading.value = false
  }
}
const openCellDialog = (weekday, slotKey) => {
  const existing = cellData(weekday, slotKey)
  cellForm.value = {
    weekday,
    slot_key: slotKey,
    course_id: existing?.course_id || null,
    teaching_class: existing?.teaching_class || '',
    location: existing?.location || '',
    auto_checkin: existing ? existing.auto_checkin : true,
    originalExists: !!existing
  }
  cellDialogVisible.value = true
}
const closeCellDialog = () => {
  cellDialogVisible.value = false
}
const saveCell = async () => {
  await scheduleApi.upsert({
    week_number: selectedWeek.value,
    weekday: cellForm.value.weekday,
    slot_key: cellForm.value.slot_key,
    course_id: cellForm.value.course_id,
    teaching_class: cellForm.value.teaching_class,
    location: cellForm.value.location,
    auto_checkin: cellForm.value.auto_checkin,
  })
  cellDialogVisible.value = false
  await loadWeekSchedules()
}
const clearCell = async () => {
  await scheduleApi.upsert({
    week_number: selectedWeek.value,
    weekday: cellForm.value.weekday,
    slot_key: cellForm.value.slot_key,
    course_id: null,
  })
  cellDialogVisible.value = false
  await loadWeekSchedules()
}
const loadAllUsers = async () => {
  const first = await userApi.list({ page: 1, page_size: 100 })
  let items = first.items || []
  const total = first.total || items.length
  const pages = Math.ceil(total / 100)
  if (pages > 1) {
    const rest = await Promise.all(
      Array.from({ length: pages - 1 }, (_, idx) => userApi.list({ page: idx + 2, page_size: 100 }))
    )
    rest.forEach(r => { items = items.concat(r.items || []) })
  }
  allUsers.value = items
}
const loadEnrolled = async () => {
  if (!rosterCourseId.value) {
    enrolled.value = []
    return
  }
  enrolled.value = await enrollmentApi.list(rosterCourseId.value, rosterTeachingClass.value)
}
const onRosterChange = async () => {
  searchKeyword.value = ''
  await loadEnrolled()
}
const addStudent = async (userId) => {
  if (!rosterCourseId.value) return
  await enrollmentApi.add(rosterCourseId.value, [userId], rosterTeachingClass.value)
  await loadEnrolled()
}
const removeStudent = async (userId) => {
  if (!rosterCourseId.value) return
  await enrollmentApi.remove(rosterCourseId.value, userId, rosterTeachingClass.value)
  await loadEnrolled()
}
const addAll = async () => {
  if (!rosterCourseId.value) return
  const ids = availableUsers.value.map(u => u.id)
  if (!ids.length) return
  await enrollmentApi.add(rosterCourseId.value, ids, rosterTeachingClass.value)
  await loadEnrolled()
  ElMessage.success(`已添加 ${ids.length} 名学生`)
}
const removeAll = async () => {
  if (!rosterCourseId.value || !enrolled.value.length) return
  await Promise.all(enrolled.value.map(e => enrollmentApi.remove(rosterCourseId.value, e.user_id, rosterTeachingClass.value)))
  enrolled.value = []
  ElMessage.success('已清空名单')
}
const applyRange = async () => {
  if (rangeStart.value > rangeEnd.value) {
    ElMessage.warning('开始周不能大于结束周')
    return
  }
  applying.value = true
  try {
    const entries = Object.values(scheduleMap.value).map(v => ({
      weekday: v.weekday,
      slot_key: v.slot_key,
      course_id: v.course_id,
      teaching_class: v.teaching_class,
      auto_checkin: v.auto_checkin,
      location: v.location || '',
    }))
    await scheduleApi.batchSet({
      source_week: selectedWeek.value,
      week_start: rangeStart.value,
      week_end: rangeEnd.value,
      entries,
    })
    ElMessage.success(`已应用到第 ${rangeStart.value}-${rangeEnd.value} 周`)
  } finally {
    applying.value = false
  }
}
onMounted(async () => {
  await Promise.all([loadSlots(), loadCourses(), loadAllUsers()])
  await loadWeekSchedules()
})
</script>
<style scoped>
.schedule-page { padding-bottom: 24px; }
.toolbar-card { margin-bottom: 16px; border-radius: 8px; }
.toolbar-row { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; font-size: 14px; font-weight: 500; }
.toolbar-left, .toolbar-right { display: flex; align-items: center; gap: 12px; }
.schedule-grid-card { border-radius: 8px; margin-bottom: 20px; }
.custom-schedule-table { width: 100%; border-radius: 6px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.03); }
.custom-schedule-table :deep(.el-table__cell) { padding: 4px 0 !important; border-bottom-color: #f0f2f5 !important; border-right-color: #f0f2f5 !important; }
.custom-schedule-table :deep(th.el-table__cell) { background-color: #f7f9fa !important; font-weight: 600; color: #333; }
.slot-label { font-weight: 600; color: #333; font-size: 14px; }
.slot-time { color: #888; font-size: 12px; margin-top: 4px; }
.cell-content { height: 76px; display: flex; flex-direction: column; justify-content: center; align-items: center; border-radius: 6px; margin: 4px; padding: 4px; cursor: pointer; transition: all 0.2s; border: 1px dashed transparent; }
.cell-content:hover { background-color: #f2f7ff; border-color: #1890ff; }
.cell-content.has-course { background-color: #f0f7ff; border: 1px solid #d4e8ff; }
.cell-content.has-course:hover { box-shadow: 0 2px 10px rgba(24,144,255,0.15); border-color: #1890ff; }
.cell-course { font-size: 13px; font-weight: 600; color: #1f2d3d; text-align: center; margin-bottom: 4px; line-height: 1.2; }
.cell-class { margin-bottom: 3px; }
.cell-location { font-size: 11px; color: #73767a; display: flex; align-items: center; justify-content: center; gap: 2px; }
.cell-empty { color: #ccc; font-size: 13px; display: flex; align-items: center; gap: 4px; opacity: 0; transition: opacity 0.2s; }
.cell-content:hover .cell-empty { opacity: 1; color: #1890ff; }
.tip { margin-top: 14px; color: #8c8c8c; font-size: 13px; text-align: center; }
.enroll-card { border-radius: 8px; }
.enroll-header { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
.enroll-title { font-size: 16px; font-weight: 600; color: #333; display: flex; align-items: center; gap: 6px; }
.enroll-controls { display: flex; gap: 10px; }
.panel-box { border: 1px solid #ebeef5; border-radius: 6px; background: #fafafa; padding: 12px 0 0 0; }
.panel-title { display: flex; align-items: center; justify-content: space-between; font-weight: 600; font-size: 14px; padding: 0 16px 12px; border-bottom: 1px solid #ebeef5; }
.panel-content { background: #fff; border-bottom-left-radius: 6px; border-bottom-right-radius: 6px; }
.student-row { display: flex; align-items: center; gap: 12px; padding: 10px 16px; border-bottom: 1px solid #f5f7fa; transition: background 0.2s; }
.student-row:hover { background-color: #f5f7fa; }
.student-info { flex: 1; display: flex; align-items: center; gap: 8px; min-width: 0; flex-wrap: wrap; }
.sname { font-size: 14px; font-weight: 500; color: #333; }
.ssid { font-size: 12px; color: #909399; font-family: monospace; }
.empty-tip { padding: 40px 0; }
.dialog-footer { display: flex; justify-content: flex-end; align-items: center; width: 100%; }
</style>
