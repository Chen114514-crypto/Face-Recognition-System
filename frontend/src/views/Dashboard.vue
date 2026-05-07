<template>
  <div class="dashboard">
    <el-row :gutter="16" class="overview-row">
      <el-col :xs="12" :sm="12" :md="6" v-for="item in overviewItems" :key="item.key" class="mb-xs-12">
        <el-card class="overview-card" shadow="hover" :style="{ borderLeft: `4px solid ${item.color}` }">
          <div class="overview-content">
            <div class="overview-info">
              <p class="overview-label">{{ item.label }}</p>
              <p class="overview-value" :style="{ color: item.color }">{{ stats[item.key] }}</p>
            </div>
            <el-icon :size="40" :style="{ color: item.color, opacity: 0.3 }">
              <component :is="item.icon" />
            </el-icon>
          </div>
        </el-card>
      </el-col>
    </el-row>
    <el-row :gutter="16">
      <el-col :xs="24" :md="14" class="mb-xs-12">
        <el-card shadow="hover" class="chart-card">
          <template #header><span>近7天签到趋势</span></template>
          <div ref="chartRef" style="height:300px" />
        </el-card>
      </el-col>
      <el-col :xs="24" :md="10">
        <el-card shadow="hover" class="chart-card">
          <template #header><span>人脸注册情况</span></template>
          <div ref="pieRef" style="height:300px" />
        </el-card>
      </el-col>
    </el-row>
    <el-row :gutter="16" style="margin-top:16px">
      <el-col :span="24">
        <el-card shadow="hover" class="table-card">
          <template #header>
            <div style="display:flex;justify-content:space-between;align-items:center">
              <span>今日课程出勤率</span>
              <el-button size="small" text @click="loadAttendanceRates"><el-icon><Refresh /></el-icon> 刷新</el-button>
            </div>
          </template>
          <div v-if="attendanceRates.length === 0" style="text-align:center;color:#ccc;padding:40px">
            暂无数据（需先为课程添加学生名单）
          </div>
          <div v-else>
            <div ref="rateChartRef" style="height:260px" />
            <el-table :data="attendanceRates" size="small" style="margin-top:12px">
              <el-table-column prop="course_name" label="课程" />
              <el-table-column label="应到/已到" width="110">
                <template #default="{ row }">{{ row.checked_in_count }} / {{ row.enrolled_count }} 人</template>
              </el-table-column>
              <el-table-column label="出勤率" width="160">
                <template #default="{ row }">
                  <el-progress
                    :percentage="row.attendance_rate"
                    :color="row.attendance_rate >= 80 ? '#52c41a' : row.attendance_rate >= 60 ? '#fa8c16' : '#ff4d4f'"
                    :stroke-width="8"
                  />
                </template>
              </el-table-column>
              <el-table-column label="缺勤学生" min-width="180">
                <template #default="{ row }">
                  <span v-if="row.absent_users.length === 0" style="color:#52c41a">全员到齐</span>
                  <template v-else>
                    <el-tag v-for="u in row.absent_users.slice(0, 5)" :key="u.user_id" size="small" type="danger" style="margin:2px">{{ u.name }}</el-tag>
                    <span v-if="row.absent_users.length > 5" style="font-size:12px;color:#999">等{{ row.absent_users.length }}人</span>
                  </template>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>
<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { statsApi, attendanceApi, courseApi, enrollmentApi } from '../api'
import * as echarts from 'echarts'
import dayjs from 'dayjs'
const stats = ref({ total_users: 0, face_registered: 0, today_checkins: 0, total_checkins: 0 })
const overviewItems = [
  { key: 'total_users', label: '总用户数', color: '#1890ff', icon: 'User' },
  { key: 'face_registered', label: '已注册人脸', color: '#52c41a', icon: 'Camera' },
  { key: 'today_checkins', label: '今日签到', color: '#fa8c16', icon: 'Calendar' },
  { key: 'total_checkins', label: '累计签到', color: '#722ed1', icon: 'List' },
]
const chartRef = ref(null)
const pieRef = ref(null)
const rateChartRef = ref(null)
const attendanceRates = ref([])
let lineChart = null, pieChart = null, rateChart = null
const loadStats = async () => {
  try { stats.value = await statsApi.overview() } catch (e) {}
}
const loadAttendanceRates = async () => {
  try {
    const courses = await courseApi.list()
    const results = await Promise.all(courses.map(c => enrollmentApi.attendanceRate(c.id).catch(() => null)))
    attendanceRates.value = results.filter(r => r && r.enrolled_count > 0)
    renderRateChart()
  } catch (e) {}
}
const renderRateChart = () => {
  if (!rateChartRef.value || attendanceRates.value.length === 0) return
  if (!rateChart) rateChart = echarts.init(rateChartRef.value)
  rateChart.setOption({
    tooltip: { trigger: 'axis', formatter: '{b}: {c}%' },
    xAxis: { type: 'category', data: attendanceRates.value.map(r => r.course_name), axisLabel: { interval: 0 } },
    yAxis: { type: 'value', min: 0, max: 100, axisLabel: { formatter: '{value}%' } },
    series: [{
      type: 'bar',
      data: attendanceRates.value.map(r => ({
        value: r.attendance_rate,
        itemStyle: { color: r.attendance_rate >= 80 ? '#52c41a' : r.attendance_rate >= 60 ? '#fa8c16' : '#ff4d4f' }
      })),
      label: { show: true, position: 'top', formatter: '{c}%' },
    }],
    grid: { left: 50, right: 20, bottom: 40, top: 30 },
  })
}
const initCharts = async () => {
  const days = Array.from({ length: 7 }, (_, i) => dayjs().subtract(6 - i, 'day'))
  const dayLabels = days.map(d => d.format('MM-DD'))
  const counts = []
  for (const day of days) {
    try {
      const res = await attendanceApi.list({ start_date: day.format('YYYY-MM-DD'), end_date: day.format('YYYY-MM-DD'), page_size: 1 })
      counts.push(res.total)
    } catch (e) { counts.push(0) }
  }
  if (chartRef.value) {
    lineChart = echarts.init(chartRef.value)
    lineChart.setOption({
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: dayLabels },
      yAxis: { type: 'value', minInterval: 1 },
      series: [{ name: '签到人数', type: 'line', data: counts, smooth: true, areaStyle: { opacity: 0.2 }, itemStyle: { color: '#1890ff' } }],
      grid: { left: 40, right: 20, bottom: 30, top: 20 },
    })
  }
  if (pieRef.value) {
    pieChart = echarts.init(pieRef.value)
    pieChart.setOption({
      tooltip: { trigger: 'item' },
      legend: { bottom: '0%' },
      series: [{
        type: 'pie', radius: ['40%', '70%'],
        data: [
          { value: stats.value.face_registered, name: '已注册', itemStyle: { color: '#52c41a' } },
          { value: Math.max(0, stats.value.total_users - stats.value.face_registered), name: '未注册', itemStyle: { color: '#d9d9d9' } },
        ],
        label: { formatter: '{b}: {c}人\n({d}%)' },
      }],
    })
  }
}
const handleResize = () => { lineChart?.resize(); pieChart?.resize(); rateChart?.resize() }
onMounted(async () => {
  await loadStats()
  await Promise.all([initCharts(), loadAttendanceRates()])
  window.addEventListener('resize', handleResize)
})
onUnmounted(() => {
  lineChart?.dispose(); pieChart?.dispose(); rateChart?.dispose()
  window.removeEventListener('resize', handleResize)
})
</script>
<style scoped>
.dashboard { padding-bottom: 24px; }
.overview-row { margin-bottom: 16px; }
.overview-card { border-radius: 8px; }
.overview-content { display: flex; align-items: center; justify-content: space-between; }
.overview-label { color: #999; font-size: 14px; }
.overview-value { font-size: 32px; font-weight: 700; margin-top: 8px; }
.chart-card { border-radius: 8px; }
.table-card { border-radius: 8px; }
@media (max-width: 767px) {
  .mb-xs-12 {
    margin-bottom: 12px;
  }
}
</style>
