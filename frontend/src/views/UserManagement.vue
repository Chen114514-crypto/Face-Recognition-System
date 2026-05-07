<template>
  <div class="user-page">
    <el-card class="toolbar-card" shadow="hover">
      <el-row :gutter="16" align="middle">
        <el-col :xs="24" :sm="8" :md="6" class="mb-xs-12">
          <el-input v-model="searchKeyword" placeholder="搜索姓名/学号" clearable @change="loadUsers">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
        </el-col>
        <el-col :xs="12" :sm="8" :md="4" class="mb-xs-12">
          <el-select v-model="filterDept" placeholder="选择院系" clearable @change="loadUsers">
            <el-option v-for="d in departments" :key="d" :label="d" :value="d" />
          </el-select>
        </el-col>
        <el-col :xs="12" :sm="8" :md="4" class="mb-xs-12">
          <el-select v-model="filterHasFace" placeholder="人脸状态" clearable @change="loadUsers">
            <el-option label="已注册人脸" :value="true" />
            <el-option label="未注册人脸" :value="false" />
          </el-select>
        </el-col>
        <el-col :xs="24" :sm="24" :md="10" style="text-align:right" class="mb-xs-12">
          <el-button type="primary" @click="openCreateDialog">
            <el-icon><Plus /></el-icon> 新增用户
          </el-button>
          <el-button type="primary" plain @click="loadUsers">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
        </el-col>
      </el-row>
    </el-card>

    <el-card shadow="hover" class="table-card">
      <el-table :data="users" v-loading="loading" stripe class="custom-table">
        <el-table-column label="头像" width="70" align="center">
          <template #default="{ row }">
            <el-avatar
              v-if="row.has_face"
              :src="facePhotoUrl(row.id)"
              :size="40"
              @error="() => true"
            >{{ row.name?.charAt(0) }}</el-avatar>
            <el-avatar v-else :size="40" :style="{ background: '#ccc' }">
              {{ row.name?.charAt(0) }}
            </el-avatar>
          </template>
        </el-table-column>
        <el-table-column prop="student_id" label="学号/工号" min-width="160" show-overflow-tooltip />
        <el-table-column prop="name" label="姓名" min-width="110" />
        <el-table-column prop="department" label="院系" min-width="140" show-overflow-tooltip />
        <el-table-column prop="class_name" label="班级" min-width="140" show-overflow-tooltip />
        <el-table-column prop="phone" label="电话" min-width="130" show-overflow-tooltip />
        <el-table-column label="性别" min-width="90" align="center">
          <template #default="{ row }">
            <el-tag size="small" effect="plain" round :type="row.gender === 'male' ? 'primary' : 'danger'">
              {{ row.gender === 'male' ? '男' : row.gender === 'female' ? '女' : '其他' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="人脸" min-width="130" align="center">
          <template #default="{ row }">
            <el-tag size="small" effect="light" :type="row.has_face ? 'success' : 'info'" round>
              <span style="display: flex; align-items: center; height: 100%; white-space: nowrap;">
                <el-icon style="margin-right: 4px;" v-if="row.has_face"><CircleCheck /></el-icon>
                <el-icon style="margin-right: 4px;" v-else><Warning /></el-icon>
                <span>{{ row.has_face ? '已注册' : '未注册' }}</span>
              </span>
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" min-width="120" align="center">
          <template #default="{ row }">
            <div style="display:flex;align-items:center;justify-content:center;gap:6px;white-space:nowrap;height:100%;">
              <span :style="{ display: 'inline-block', width: '6px', height: '6px', borderRadius: '50%', backgroundColor: row.is_active ? '#67c23a' : '#909399' }"></span>
              <span :style="{ color: row.is_active ? '#67c23a' : '#909399', fontSize: '13px' }">
                {{ row.is_active ? '启用' : '停用' }}
              </span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="操作" min-width="300" align="center" fixed="right">
          <template #default="{ row }">
            <div style="display: flex; justify-content: center; align-items: center; gap: 8px; flex-wrap: nowrap; white-space: nowrap;">
              <el-button size="small" type="primary" plain round @click="openRegisterFace(row)">
                <span style="display: flex; align-items: center; height: 100%;">
                  <el-icon style="margin-right: 4px;"><Camera /></el-icon>
                  <span>注册</span>
                </span>
              </el-button>
              <el-button size="small" plain round @click="openEditDialog(row)">
                <span style="display: flex; align-items: center; height: 100%;">
                  <el-icon style="margin-right: 4px;"><Edit /></el-icon>
                  <span>编辑</span>
                </span>
              </el-button>
              <el-popconfirm
                :title="`确认删除 ${row.name}？`"
                @confirm="deleteUser(row.id)"
              >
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
      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next"
          @change="loadUsers"
        />
      </div>
    </el-card>
    <el-dialog
      v-model="dialogVisible"
      :title="editingUser ? '编辑用户' : '新增用户'"
      width="500px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
        <el-form-item label="学号/工号" prop="student_id">
          <el-input v-model="form.student_id" :disabled="!!editingUser" />
        </el-form-item>
        <el-form-item label="姓名" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="性别">
          <el-radio-group v-model="form.gender">
            <el-radio value="male">男</el-radio>
            <el-radio value="female">女</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="院系">
          <el-input v-model="form.department" />
        </el-form-item>
        <el-form-item label="班级">
          <el-input v-model="form.class_name" />
        </el-form-item>
        <el-form-item label="电话">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role" style="width:100%">
            <el-option label="学生" value="student" />
            <el-option label="教师" value="teacher" />
            <el-option label="管理员" value="admin" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitUser" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
    <el-dialog v-model="faceDialogVisible" :title="`注册人脸 - ${faceUser?.name}`" width="600px">
      <div class="face-register">
        <el-tabs v-model="faceTab">
          <el-tab-pane label="摄像头拍摄" name="camera">
            <div class="camera-box">
              <video ref="faceVideoRef" autoplay muted playsinline style="width:100%;border-radius:8px;transform:scaleX(-1)" />
              <canvas ref="faceCanvasRef" style="display:none" width="640" height="480" />
            </div>
            <div style="text-align:center;margin-top:12px;display:flex;justify-content:center;gap:12px">
              <el-button v-if="!faceCameraRunning" type="primary" @click="startFaceCamera">开启摄像头</el-button>
              <el-button v-if="faceCameraRunning" @click="captureFacePhoto">拍照</el-button>
              <el-button v-if="faceCameraRunning" type="danger" plain @click="stopFaceCamera">关闭</el-button>
            </div>
          </el-tab-pane>
          <el-tab-pane label="上传照片" name="upload">
            <el-upload
              action="#"
              :auto-upload="false"
              :on-change="handlePhotoUpload"
              accept="image/*"
              list-type="picture-card"
              :limit="1"
            >
              <el-icon><Plus /></el-icon>
            </el-upload>
            <p style="color:#999;font-size:12px;margin-top:8px">请上传正面清晰的人脸照片</p>
          </el-tab-pane>
        </el-tabs>
        <div v-if="capturedImage" class="face-preview">
          <img :src="capturedImage" alt="预览" style="max-width:200px;border-radius:8px;border:2px solid #1890ff" />
          <p style="color:#52c41a;margin-top:8px">照片已准备好，点击「注册」提交</p>
        </div>
      </div>
      <template #footer>
        <el-button @click="closeFaceDialog">取消</el-button>
        <el-button type="primary" :disabled="!capturedImage" @click="submitFaceRegister" :loading="faceSubmitting">
          注册人脸
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>
<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { userApi, faceApi } from '../api'
const users = ref([])
const total = ref(0)
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const searchKeyword = ref('')
const filterDept = ref('')
const filterHasFace = ref(null)
const departments = ref(['计算机科学与工程学院', '医学院', '外国语学院', '经济与管理学院'])
const dialogVisible = ref(false)
const editingUser = ref(null)
const submitting = ref(false)
const formRef = ref(null)
const form = ref({
  student_id: '',
  name: '',
  gender: 'male',
  department: '',
  class_name: '',
  phone: '',
  role: 'student',
})
const rules = {
  student_id: [{ required: true, message: '请输入学号/工号', trigger: 'blur' }],
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
}
const faceDialogVisible = ref(false)
const faceUser = ref(null)
const faceTab = ref('camera')
const capturedImage = ref('')
const faceSubmitting = ref(false)
const faceVideoRef = ref(null)
const faceCanvasRef = ref(null)
const faceCameraRunning = ref(false)
let faceStream = null
const facePhotoUrl = (id) => faceApi.getPhoto(id)
const loadUsers = async () => {
  loading.value = true
  try {
    const res = await userApi.list({
      page: currentPage.value,
      page_size: pageSize.value,
      keyword: searchKeyword.value || undefined,
      department: filterDept.value || undefined,
      has_face: filterHasFace.value !== null ? filterHasFace.value : undefined,
    })
    users.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}
const openCreateDialog = () => {
  editingUser.value = null
  form.value = { student_id: '', name: '', gender: 'male', department: '', class_name: '', phone: '', role: 'student' }
  dialogVisible.value = true
}
const openEditDialog = (user) => {
  editingUser.value = user
  form.value = { ...user }
  dialogVisible.value = true
}
const submitUser = async () => {
  await formRef.value?.validate()
  submitting.value = true
  try {
    if (editingUser.value) {
      await userApi.update(editingUser.value.id, form.value)
      ElMessage.success('更新成功')
    } else {
      await userApi.create(form.value)
      ElMessage.success('用户创建成功')
    }
    dialogVisible.value = false
    loadUsers()
  } finally {
    submitting.value = false
  }
}
const deleteUser = async (id) => {
  await userApi.delete(id)
  ElMessage.success('删除成功')
  loadUsers()
}
const openRegisterFace = (user) => {
  faceUser.value = user
  capturedImage.value = ''
  faceTab.value = 'camera'
  faceDialogVisible.value = true
}
const startFaceCamera = async () => {
  try {
    faceStream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } })
    faceVideoRef.value.srcObject = faceStream
    faceCameraRunning.value = true
  } catch (e) {
    ElMessage.error('无法访问摄像头')
  }
}
const stopFaceCamera = () => {
  faceStream?.getTracks().forEach(t => t.stop())
  faceStream = null
  faceCameraRunning.value = false
}
const captureFacePhoto = () => {
  const canvas = faceCanvasRef.value
  const ctx = canvas.getContext('2d')
  ctx.drawImage(faceVideoRef.value, 0, 0, canvas.width, canvas.height)
  capturedImage.value = canvas.toDataURL('image/jpeg', 0.9)
  ElMessage.success('拍照成功')
}
const handlePhotoUpload = (file) => {
  const reader = new FileReader()
  reader.onload = (e) => { capturedImage.value = e.target.result }
  reader.readAsDataURL(file.raw)
}
const submitFaceRegister = async () => {
  if (!capturedImage.value) return
  faceSubmitting.value = true
  try {
    await faceApi.register({
      user_id: faceUser.value.id,
      image_base64: capturedImage.value,
    })
    ElMessage.success(`${faceUser.value.name} 的人脸注册成功！`)
    closeFaceDialog()
    loadUsers()
  } finally {
    faceSubmitting.value = false
  }
}
const closeFaceDialog = () => {
  stopFaceCamera()
  faceDialogVisible.value = false
  capturedImage.value = ''
}
onMounted(loadUsers)
</script>
<style scoped>
.user-page { padding-bottom: 24px; }
.toolbar-card { margin-bottom: 16px; border-radius: 8px; }
.table-card { border-radius: 8px; }
.custom-table { width: 100%; border-radius: 6px; overflow: hidden; }
.custom-table :deep(th.el-table__cell) { background-color: #f7f9fa !important; font-weight: 600; color: #333; }
.custom-table :deep(.el-table__cell) { border-bottom-color: #f0f2f5 !important; }
.pagination { display: flex; justify-content: flex-end; margin-top: 16px; }
.camera-box { background: #000; border-radius: 8px; overflow: hidden; position: relative; display: flex; align-items: center; justify-content: center; min-height: 240px; }
.face-preview { text-align: center; margin-top: 16px; }
</style>
