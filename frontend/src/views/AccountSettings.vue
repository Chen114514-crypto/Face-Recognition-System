<template>
  <div class="account-settings">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card class="box-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span><el-icon><User /></el-icon> 个人资料</span>
            </div>
          </template>
          <el-form ref="profileFormRef" :model="profileForm" :rules="profileRules" label-width="80px">
            <el-form-item label="账号" prop="username">
              <el-input v-model="profileForm.username" disabled />
            </el-form-item>
            <el-form-item label="姓名" prop="name">
              <el-input v-model="profileForm.name" />
            </el-form-item>
            <el-form-item label="手机号" prop="phone">
              <el-input v-model="profileForm.phone" />
            </el-form-item>
            <el-form-item label="角色">
              <el-tag :type="profileForm.is_super_admin ? 'danger' : 'primary'">
                {{ profileForm.is_super_admin ? '超级管理员' : '普通管理员' }}
              </el-tag>
            </el-form-item>
            <el-form-item label="最近登录">
              <span style="color: #999;">{{ formatTime(profileForm.last_login) }}</span>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="updatingProfile" @click="updateProfile">保存资料</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card class="box-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span><el-icon><Lock /></el-icon> 修改密码</span>
            </div>
          </template>
          <el-form ref="passwordFormRef" :model="passwordForm" :rules="passwordRules" label-width="80px">
            <el-form-item label="原密码" prop="old_password">
              <el-input v-model="passwordForm.old_password" type="password" show-password />
            </el-form-item>
            <el-form-item label="新密码" prop="new_password">
              <el-input v-model="passwordForm.new_password" type="password" show-password />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirm_password">
              <el-input v-model="passwordForm.confirm_password" type="password" show-password />
            </el-form-item>
            <el-form-item>
              <el-button type="warning" :loading="updatingPassword" @click="updatePassword">修改密码</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { authApi } from '../api'
import dayjs from 'dayjs'
import { useRouter } from 'vue-router'

const router = useRouter()

const profileFormRef = ref(null)
const profileForm = ref({ username: '', name: '', phone: '', is_super_admin: false, last_login: null })
const updatingProfile = ref(false)
const profileRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [{ required: true, message: '请输入手机号', trigger: 'blur' }, { len: 11, message: '手机号长度应为11位', trigger: 'blur' }],
}

const passwordFormRef = ref(null)
const passwordForm = ref({ old_password: '', new_password: '', confirm_password: '' })
const updatingPassword = ref(false)
const validatePass2 = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请再次输入新密码'))
  } else if (value !== passwordForm.value.new_password) {
    callback(new Error('两次输入密码不一致!'))
  } else {
    callback()
  }
}
const passwordRules = {
  old_password: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  new_password: [{ required: true, message: '请输入新密码', trigger: 'blur' }, { min: 6, message: '新密码不能少于6位', trigger: 'blur' }],
  confirm_password: [{ required: true, validator: validatePass2, trigger: 'blur' }],
}

const formatTime = (t) => t ? dayjs(t).format('YYYY-MM-DD HH:mm:ss') : '-'

const loadProfile = async () => {
  try {
    const data = await authApi.getMe()
    profileForm.value = { ...data }
  } catch (e) {}
}

const updateProfile = async () => {
  await profileFormRef.value?.validate()
  updatingProfile.value = true
  try {
    const { message } = await authApi.updateMe({ name: profileForm.value.name, phone: profileForm.value.phone })
    ElMessage.success(message)
    const userStr = localStorage.getItem('user')
    if (userStr) {
      const userObj = JSON.parse(userStr)
      userObj.name = profileForm.value.name
      localStorage.setItem('user', JSON.stringify(userObj))
      window.dispatchEvent(new Event('storage')) // Trigger header update
    }
  } finally {
    updatingProfile.value = false
  }
}

const updatePassword = async () => {
  await passwordFormRef.value?.validate()
  updatingPassword.value = true
  try {
    const { message } = await authApi.updatePassword({ 
      old_password: passwordForm.value.old_password, 
      new_password: passwordForm.value.new_password 
    })
    ElMessage.success(message)
    passwordFormRef.value?.resetFields()
    // 退出登录
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    router.push('/login')
  } finally {
    updatingPassword.value = false
  }
}

onMounted(() => {
  loadProfile()
})
</script>

<style scoped>
.account-settings { padding-bottom: 24px; }
.box-card { border-radius: 8px; }
.card-header { display: flex; justify-content: space-between; align-items: center; font-weight: 600; }
</style>
