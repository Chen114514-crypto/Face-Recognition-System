<template>
  <div class="auth-page">
    <div class="auth-box">
      <div class="auth-header">
        <el-icon size="48" color="#52c41a"><UserFilled /></el-icon>
        <h2>人脸识别签到系统</h2>
        <p class="auth-subtitle">注册管理员账号</p>
      </div>
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top" @submit.prevent>
        <el-form-item prop="phone">
          <el-input
            v-model="form.phone"
            placeholder="手机号（11位，用于登录）"
            size="large"
            prefix-icon="Phone"
            maxlength="11"
            autocomplete="tel"
          />
        </el-form-item>
        <el-form-item prop="name">
          <el-input
            v-model="form.name"
            placeholder="真实姓名（显示用）"
            size="large"
            prefix-icon="Avatar"
          />
        </el-form-item>
        <el-form-item prop="username">
          <el-input
            v-model="form.username"
            placeholder="用户名（选填，默认用手机号）"
            size="large"
            prefix-icon="User"
            autocomplete="username"
          />
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="密码（至少6位）"
            size="large"
            prefix-icon="Lock"
            show-password
            autocomplete="new-password"
          />
        </el-form-item>
        <el-form-item prop="confirm_password">
          <el-input
            v-model="form.confirm_password"
            type="password"
            placeholder="再次输入密码"
            size="large"
            prefix-icon="Lock"
            show-password
            autocomplete="new-password"
            @keyup.enter="handleRegister"
          />
        </el-form-item>
        <el-form-item prop="captcha_code">
          <div class="captcha-row">
            <el-input
              v-model="form.captcha_code"
              placeholder="验证码（不区分大小写）"
              size="large"
              style="flex:1"
              @keyup.enter="handleRegister"
            />
            <img
              v-if="captchaImage"
              :src="captchaImage"
              class="captcha-img"
              title="点击刷新验证码"
              @click="loadCaptcha"
            />
            <div v-else class="captcha-loading" @click="loadCaptcha">加载中...</div>
          </div>
        </el-form-item>
        <el-button
          type="success"
          size="large"
          style="width:100%;margin-top:4px"
          :loading="loading"
          @click="handleRegister"
        >
          注 册
        </el-button>
      </el-form>
      <div class="auth-footer">
        已有账号？
        <el-link type="primary" @click="$router.push('/login')">返回登录</el-link>
      </div>
    </div>
  </div>
</template>
<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { authApi } from '../api'
const router = useRouter()
const formRef = ref(null)
const loading = ref(false)
const captchaImage = ref('')
const captchaKey = ref('')
const form = ref({
  phone: '',
  name: '',
  username: '',
  password: '',
  confirm_password: '',
  captcha_code: '',
})
const validateConfirmPwd = (rule, value, callback) => {
  if (value !== form.value.password) callback(new Error('两次输入的密码不一致'))
  else callback()
}
const validatePhone = (rule, value, callback) => {
  if (!value) { callback(new Error('请输入手机号')); return }
  if (!/^1[3-9]\d{9}$/.test(value)) { callback(new Error('请输入有效的11位手机号')); return }
  callback()
}
const rules = {
  phone: [{ required: true, validator: validatePhone, trigger: 'blur' }],
  name: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }],
  username: [
    { pattern: /^[a-zA-Z0-9_]{0,20}$/, message: '用户名最多20位字母/数字/下划线', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' },
  ],
  confirm_password: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validateConfirmPwd, trigger: 'blur' },
  ],
  captcha_code: [{ required: true, message: '请输入验证码', trigger: 'blur' }],
}
const loadCaptcha = async () => {
  captchaImage.value = ''
  form.value.captcha_code = ''
  try {
    const res = await authApi.captcha()
    captchaKey.value = res.captcha_key
    captchaImage.value = res.captcha_image
  } catch (e) {
    ElMessage.error('验证码加载失败')
  }
}
const handleRegister = async () => {
  await formRef.value?.validate()
  loading.value = true
  try {
    await authApi.register({
      phone: form.value.phone,
      name: form.value.name,
      username: form.value.username || form.value.phone,
      password: form.value.password,
      captcha_key: captchaKey.value,
      captcha_code: form.value.captcha_code,
    })
    ElMessage.success('注册成功！请登录')
    router.push('/login')
  } catch (e) {
    await loadCaptcha()
  } finally {
    loading.value = false
  }
}
onMounted(loadCaptcha)
</script>
<style scoped>
.auth-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #001529 0%, #003366 50%, #52c41a22 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}
.auth-box {
  width: 420px;
  max-width: 90%;
  background: #fff;
  border-radius: 16px;
  padding: 40px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  box-sizing: border-box;
}
@media (max-width: 480px) {
  .auth-box {
    padding: 30px 20px;
  }
}
.auth-header {
  text-align: center;
  margin-bottom: 28px;
}
.auth-header h2 {
  font-size: 22px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 12px 0 4px;
}
.auth-subtitle { color: #999; font-size: 14px; }
.captcha-row {
  display: flex;
  gap: 10px;
  width: 100%;
  align-items: center;
}
.captcha-img {
  height: 44px;
  border-radius: 6px;
  cursor: pointer;
  border: 1px solid #d9d9d9;
  flex-shrink: 0;
}
.captcha-img:hover { opacity: 0.8; }
.captcha-loading {
  height: 44px;
  width: 150px;
  background: #f5f5f5;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #999;
  cursor: pointer;
  flex-shrink: 0;
}
.auth-footer {
  text-align: center;
  margin-top: 20px;
  font-size: 14px;
  color: #666;
}
</style>
