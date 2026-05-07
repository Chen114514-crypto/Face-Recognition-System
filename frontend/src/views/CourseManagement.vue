<template>
  <div class="course-page">
    <el-card class="toolbar-card" shadow="hover">
      <div style="display:flex;justify-content:space-between;align-items:center;font-weight:500;">
        <span style="font-size:15px;color:#333;display:flex;align-items:center;gap:6px;">
          <el-icon color="#1890ff"><Collection /></el-icon> 共 <el-tag size="small" type="primary" round>{{ courses.length }}</el-tag> 门课程
        </span>
        <el-button type="primary" @click="openCourseDialog()">
          <el-icon><Plus /></el-icon> 新增课程
        </el-button>
      </div>
    </el-card>

    <el-card shadow="hover" class="table-card">
      <el-table :data="courses" v-loading="loading" stripe class="custom-table">
        <el-table-column prop="name" label="课程名称" min-width="150" />
        <el-table-column prop="code" label="课程代码" width="130">
          <template #default="{ row }">
            <el-tag size="small" type="info" effect="plain" v-if="row.code">{{ row.code }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="teacher" label="教师" width="120" />
        <el-table-column prop="location" label="地点" min-width="120" />
        <el-table-column label="操作" min-width="180" align="center" fixed="right">
          <template #default="{ row }">
            <div style="display: flex; justify-content: center; align-items: center; gap: 8px; flex-wrap: nowrap; white-space: nowrap;">
              <el-button size="small" type="primary" plain round @click="openCourseDialog(row)">
                <span style="display: flex; align-items: center; height: 100%;">
                  <el-icon style="margin-right: 4px;"><Edit /></el-icon>
                  <span>编辑</span>
                </span>
              </el-button>
              <el-popconfirm title="确认删除该课程？" @confirm="deleteCourse(row.id)">
                <template #reference>
                  <el-button size="small" type="danger" plain round>
                    <span style="display: flex; align-items: center; height: 100%;">
                      <el-icon style="margin-right: 4px;"><Delete /></el-icon>
                      <span>删除</span>
                    </span>
                  </el-button>
                </template>
              </el-popconfirm>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    <el-dialog v-model="courseDialogVisible" :title="editingCourse ? '编辑课程' : '新增课程'" width="440px" @closed="resetCourseForm">
      <el-form ref="courseFormRef" :model="courseForm" :rules="courseRules" label-width="80px">
        <el-form-item label="课程名称" prop="name">
          <el-input v-model="courseForm.name" placeholder="如：高等数学" />
        </el-form-item>
        <el-form-item label="课程代码">
          <el-input v-model="courseForm.code" placeholder="如：MATH101（可选）" />
        </el-form-item>
        <el-form-item label="教师">
          <el-input v-model="courseForm.teacher" placeholder="授课教师姓名" />
        </el-form-item>
        <el-form-item label="上课地点">
          <el-select
            v-model="courseForm.location"
            filterable
            allow-create
            default-first-option
            placeholder="如选择或者直接输入：A栋301"
            style="width: 100%"
          >
            <el-option-group
              v-for="group in locationOptions"
              :key="group.label"
              :label="group.label"
            >
              <el-option
                v-for="item in group.options"
                :key="item.value"
                :label="item.label"
                :value="item.value"
              />
            </el-option-group>
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="courseForm.description" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="courseDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitCourse">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>
<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { courseApi } from '../api'
const courses = ref([])
const loading = ref(false)
const courseDialogVisible = ref(false)
const editingCourse = ref(null)
const submitting = ref(false)
const courseFormRef = ref(null)
const courseForm = ref({ name: '', code: '', teacher: '', location: '', description: '' })
const courseRules = { name: [{ required: true, message: '请输入课程名称', trigger: 'blur' }] }

const locationOptions = (() => {
  const options = [];
  

  const pinAB = ['A', 'B'];
  pinAB.forEach(region => {
    const rooms = [];
    for (let floor = 1; floor <= 4; floor++) {
      for (let i = 1; i <= 14; i++) {
        rooms.push(`品${region}${floor}${i.toString().padStart(2, '0')}`);
      }
    }
    options.push({ label: `品学楼 ${region}区`, options: rooms.map(r => ({ value: r, label: r })) });
  });


  const pinC = [];
  for (let floor = 1; floor <= 4; floor++) {
    for (let i = 1; i <= 23; i++) {
      pinC.push(`品C${floor}${i.toString().padStart(2, '0')}`);
    }
  }
  options.push({ label: `品学楼 C区`, options: pinC.map(r => ({ value: r, label: r })) });


  const lirenAB = ['A', 'B'];
  lirenAB.forEach(region => {
    const rooms = [];
    for (let floor = 1; floor <= 2; floor++) {
      for (let i = 1; i <= 17; i++) {
        rooms.push(`立${region}${floor}${i.toString().padStart(2, '0')}`);
      }
    }
    options.push({ label: `立人楼 ${region}区`, options: rooms.map(r => ({ value: r, label: r })) });
  });

  return options;
})();
const loadCourses = async () => {
  loading.value = true
  try {
    courses.value = await courseApi.list()
  } finally { loading.value = false }
}
const openCourseDialog = (course = null) => {
  editingCourse.value = course
  if (course) {
    courseForm.value = { name: course.name, code: course.code || '', teacher: course.teacher || '', location: course.location || '', description: course.description || '' }
  } else {
    courseForm.value = { name: '', code: '', teacher: '', location: '', description: '' }
  }
  courseDialogVisible.value = true
}
const resetCourseForm = () => { editingCourse.value = null; courseFormRef.value?.resetFields() }
const submitCourse = async () => {
  await courseFormRef.value?.validate()
  submitting.value = true
  try {
    if (editingCourse.value) {
      await courseApi.update(editingCourse.value.id, courseForm.value)
      ElMessage.success('课程已更新')
    } else {
      await courseApi.create(courseForm.value)
      ElMessage.success('课程已创建')
    }
    courseDialogVisible.value = false
    await loadCourses()
  } finally { submitting.value = false }
}
const deleteCourse = async (id) => {
  await courseApi.delete(id)
  ElMessage.success('已删除')
  await loadCourses()
}
onMounted(loadCourses)
</script>
<style scoped>
.course-page { padding-bottom: 24px; }
.toolbar-card { margin-bottom: 16px; border-radius: 8px; }
.table-card { border-radius: 8px; }
.custom-table { width: 100%; border-radius: 6px; overflow: hidden; }
.custom-table :deep(th.el-table__cell) { background-color: #f7f9fa !important; font-weight: 600; color: #333; }
.custom-table :deep(.el-table__cell) { border-bottom-color: #f0f2f5 !important; }
</style>
