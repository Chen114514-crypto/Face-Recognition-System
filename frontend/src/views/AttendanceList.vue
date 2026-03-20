<template>
  <div class="attendance-page">
    <el-row :gutter="16" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card" shadow="hover">
          <el-statistic title="今日签到" :value="todayStats.today_checkins" suffix="人" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card" shadow="hover">
          <el-statistic title="总人数" :value="todayStats.total_users" suffix="人" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card" shadow="hover">
          <el-statistic title="今日迟到" :value="todayStats.today_late" suffix="人" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card" shadow="hover">
          <el-statistic title="出勤率" :value="todayStats.attendance_rate" suffix="%" />
        </el-card>
      </el-col>
    </el-row>
    <el-card class="filter-card" shadow="hover">
      <el-row :gutter="16" align="middle">
        <el-col :span="5">
          <el-input v-model="keyword" placeholder="搜索姓名/学号" clearable @change="loadData">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
        </el-col>
        <el-col :span="5">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            @change="loadData"
            style="width:100%"
          />
        </el-col>
        <el-col :span="4">
          <el-select v-model="filterStatus" placeholder="出勤状态" clearable @change="loadData">
            <el-option label="正常" value="present" />
            <el-option label="迟到" value="late" />
            <el-option label="请假" value="leave" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-select v-model="filterCourse" placeholder="选择课程" clearable @change="loadData">
            <el-option v-for="c in courses" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-col>
        <el-col :span="6" style="text-align:right">
          <el-button type="primary" @click="openManualDialog">
            <el-icon><Plus /></el-icon> 手动签到
          </el-button>
          <el-button @click="exportData">
            <el-icon><Download /></el-icon> 导出
          </el-button>
        </el-col>
      </el-row>
    </el-card>
    <el-card shadow="hover" class="table-card">
      <el-table :data="records" v-loading="loading" stripe class="custom-table">
        <el-table-column prop="student_id" label="学号" width="130" />
        <el-table-column prop="user_name" label="姓名" width="100" />
        <el-table-column prop="course_name" label="课程" width="120">
          <template #default="{ row }">{{ row.course_name || '通用签到' }}</template>
        </el-table-column>
        <el-table-column label="签到时间" width="170">
          <template #default="{ row }">{{ formatDatetime(row.check_in_time) }}</template>
        </el-table-column>
        <el-table-column label="签退时间" width="170">
          <template #default="{ row }">{{ row.check_out_time ? formatDatetime(row.check_out_time) : '-' }}</template>
        </el-table-column>
        <el-table-column label="状态" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="方式" width="90" align="center">
          <template #default="{ row }">
            <el-tag type="info" size="small">{{ methodLabel(row.check_in_method) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="置信度" width="100" align="center">
          <template #default="{ row }">
            <span v-if="row.confidence">{{ (row.confidence * 100).toFixed(1) }}%</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160" align="center">
          <template #default="{ row }">
            <el-button size="small" type="primary" text @click="checkout(row)" :disabled="!!row.check_out_time">
              签退
            </el-button>
            <el-popconfirm title="确认删除此记录？" @confirm="deleteRecord(row.id)">
              <template #reference>
                <el-button size="small" type="danger" text>删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next"
          @change="loadData"
        />
      </div>
    </el-card>
    <el-dialog v-model="manualDialogVisible" title="手动签到" width="400px">
      <el-form :model="manualForm" label-width="80px">
        <el-form-item label="选择用户">
          <el-select v-model="manualForm.user_id" filterable placeholder="搜索用户" style="width:100%">
            <el-option
              v-for="u in allUsers"
              :key="u.id"
              :label="`${u.name} (${u.student_id})`"
              :value="u.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="课程">
          <el-select v-model="manualForm.course_id" clearable placeholder="选择课程（可选）" style="width:100%">
            <el-option v-for="c in courses" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="manualForm.status" style="width:100%">
            <el-option label="正常" value="present" />
            <el-option label="迟到" value="late" />
            <el-option label="请假" value="leave" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="manualForm.remark" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="manualDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitManual" :loading="manualSubmitting">确认签到</el-button>
      </template>
    </el-dialog>
  </div>
</template>
<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { attendanceApi, courseApi, userApi } from '../api'
import dayjs from 'dayjs'
const records = ref([])
const total = ref(0)
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const keyword = ref('')
const dateRange = ref([])
const filterStatus = ref('')
const filterCourse = ref(null)
const courses = ref([])
const allUsers = ref([])
const todayStats = ref({ today_checkins: 0, total_users: 0, today_late: 0, attendance_rate: 0 })
const manualDialogVisible = ref(false)
const manualSubmitting = ref(false)
const manualForm = ref({ user_id: null, course_id: null, status: 'present', remark: '', check_in_method: 'manual' })
const formatDatetime = (t) => t ? dayjs(t).format('YYYY-MM-DD HH:mm:ss') : '-'
const statusType = (s) => ({ present: 'success', late: 'warning', absent: 'danger', leave: 'info' }[s] || 'info')
const statusLabel = (s) => ({ present: '正常', late: '迟到', absent: '缺勤', leave: '请假' }[s] || s)
const methodLabel = (m) => ({ face: '人脸', manual: '手动', card: '刷卡' }[m] || m)
const loadData = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      keyword: keyword.value || undefined,
      start_date: dateRange.value?.[0] || undefined,
      end_date: dateRange.value?.[1] || undefined,
      status: filterStatus.value || undefined,
      course_id: filterCourse.value || undefined,
    }
    const res = await attendanceApi.list(params)
    records.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}
const loadTodayStats = async () => {
  try {
    todayStats.value = await attendanceApi.todayStats()
  } catch (e) {}
}
const checkout = async (record) => {
  await attendanceApi.checkout(record.id)
  ElMessage.success('签退成功')
  loadData()
}
const deleteRecord = async (id) => {
  await attendanceApi.delete(id)
  ElMessage.success('删除成功')
  loadData()
  loadTodayStats()
}
const openManualDialog = async () => {
  try {
    const res = await userApi.list({ page_size: 100 })
    allUsers.value = res.items
  } catch (e) {}
  manualForm.value = { user_id: null, course_id: null, status: 'present', remark: '', check_in_method: 'manual' }
  manualDialogVisible.value = true
}
const submitManual = async () => {
  if (!manualForm.value.user_id) {
    ElMessage.warning('请选择用户')
    return
  }
  manualSubmitting.value = true
  try {
    await attendanceApi.create(manualForm.value)
    ElMessage.success('手动签到成功')
    manualDialogVisible.value = false
    loadData()
    loadTodayStats()
  } finally {
    manualSubmitting.value = false
  }
}
const exportData = () => {
  const header = ['学号', '姓名', '课程', '签到时间', '状态', '置信度']
  const rows = records.value.map(r => [
    r.student_id, r.user_name, r.course_name || '通用',
    formatDatetime(r.check_in_time), statusLabel(r.status),
    r.confidence ? (r.confidence * 100).toFixed(1) + '%' : '-'
  ])
  const csv = [header, ...rows].map(r => r.join(',')).join('\n')
  const blob = new Blob(['\uFEFF' + csv], { type: 'text/csv;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `签到记录_${dayjs().format('YYYYMMDD')}.csv`
  a.click()
  URL.revokeObjectURL(url)
}
onMounted(async () => {
  courses.value = await courseApi.list()
  loadTodayStats()
  loadData()
})
</script>
<style scoped>
.attendance-page { padding-bottom: 24px; }
.stats-row { margin-bottom: 16px; }
.stat-card { text-align: center; border-radius: 8px; }
.filter-card { margin-bottom: 16px; border-radius: 8px; }
.table-card { border-radius: 8px; }
.custom-table { width: 100%; border-radius: 6px; overflow: hidden; }
.custom-table :deep(th.el-table__cell) { background-color: #f7f9fa !important; font-weight: 600; color: #333; }
.custom-table :deep(.el-table__cell) { border-bottom-color: #f0f2f5 !important; }
.pagination { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>
