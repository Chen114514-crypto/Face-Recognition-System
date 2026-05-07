<template>
  <div class="login-container">
    <div class="bg-shape-1"></div>
    <div class="bg-shape-2"></div>
    
    <el-card class="login-card" shadow="hover">
      <div class="login-header">
        <el-icon class="logo-icon" color="#409eff"><Camera /></el-icon>
        <h2 class="title">人脸识别签到系统</h2>
        <p class="subtitle">系统管理员登录</p>
      </div>

      <el-form ref="formRef" :model="form" :rules="rules" size="large" @submit.prevent>
        <el-form-item prop="identifier">
          <el-input
            v-model="form.identifier"
            placeholder="手机号 或 用户名"
            prefix-icon="User"
            autocomplete="username"
            maxlength="50"
            class="dark-input"
          />
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="密码"
            prefix-icon="Lock"
            show-password
            autocomplete="current-password"
            @keyup.enter="handleLogin"
            class="dark-input"
          />
        </el-form-item>
        <el-form-item prop="captcha_code">
          <div class="captcha-row">
            <el-input
              v-model="form.captcha_code"
              placeholder="验证码"
              prefix-icon="Key"
              class="captcha-input dark-input"
              @keyup.enter="handleLogin"
            />
            <div class="captcha-img-wrapper" @click="loadCaptcha" title="点击刷新">
              <img v-if="captchaImage" :src="captchaImage" class="captcha-img" />
              <div v-else class="captcha-loading">
                <el-icon class="is-loading"><Loading /></el-icon>
              </div>
            </div>
          </div>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" class="login-btn" :loading="loading" @click="handleLogin">
            登 录
          </el-button>
        </el-form-item>
      </el-form>

      <div class="login-footer">
        <span class="register-link" @click="$router.push('/register')">注册账号</span>
        <el-divider direction="vertical" class="dark-divider" />
        <span class="default-account">默认账号: admin / admin123</span>
      </div>
    </el-card>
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
const form = ref({ identifier: '', password: '', captcha_code: '' })

const rules = {
  identifier: [{ required: true, message: '请输入手机号或用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  captcha_code: [{ required: true, message: '请输入验证码', trigger: 'blur' }],
}

const loadCaptcha = async () => {
  captchaImage.value = ''
  form.value.captcha_code = ''
  try {
    const res = await authApi.captcha()
    captchaKey.value = res.captcha_key
    captchaImage.value = res.captcha_image
  } catch {
    ElMessage.error('验证码加载失败，请刷新页面')
  }
}

const handleLogin = async () => {
  await formRef.value?.validate()
  loading.value = true
  try {
    const res = await authApi.login({
      identifier: form.value.identifier,
      password: form.value.password,
      captcha_key: captchaKey.value,
      captcha_code: form.value.captcha_code,
    })
    localStorage.setItem('token', res.token)
    localStorage.setItem('user', JSON.stringify({ name: res.name, username: res.username, is_super_admin: res.is_super_admin }))
    ElMessage.success(`欢迎回来，${res.name}！`)
    router.push('/')
  } catch {
    await loadCaptcha()
  } finally {
    loading.value = false
  }
}

onMounted(loadCaptcha)
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #0d0e15;
  background-image: 
    radial-gradient(circle at 15% 50%, #171824, transparent 50%),
    radial-gradient(circle at 85% 30%, #12141f, transparent 50%);
  position: relative;
  overflow: hidden;
}

/* 丰富的背景悬浮元素 */
.bg-shape-1 {
  position: absolute;
  top: -10%;
  right: -5%;
  width: 40vw;
  height: 40vw;
  background: radial-gradient(circle, rgba(64,158,255,0.1) 0%, rgba(0,0,0,0) 60%);
  border-radius: 50%;
  animation: float 15s ease-in-out infinite;
  pointer-events: none;
}

.bg-shape-2 {
  position: absolute;
  bottom: -15%;
  left: -10%;
  width: 50vw;
  height: 50vw;
  background: radial-gradient(circle, rgba(138,43,226,0.08) 0%, rgba(0,0,0,0) 60%);
  border-radius: 50%;
  animation: float 20s ease-in-out infinite reverse;
  pointer-events: none;
}

@keyframes float {
  0% { transform: translateY(0) scale(1); }
  50% { transform: translateY(-40px) scale(1.05); }
  100% { transform: translateY(0) scale(1); }
}

/* 毛玻璃质感卡片 */
:deep(.login-card) {
  width: 420px;
  max-width: 90%;
  border-radius: 16px;
  background: rgba(25, 26, 35, 0.65) !important;
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.05) !important;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.4);
  z-index: 10;
  padding: 10px 0;
}

.login-header {
  text-align: center;
  margin-bottom: 30px;
}

.logo-icon {
  font-size: 52px;
  margin-bottom: 12px;
  filter: drop-shadow(0 0 8px rgba(64, 158, 255, 0.4));
}

.title {
  font-size: 24px;
  font-weight: 600;
  color: #ffffff;
  margin: 0 0 8px 0;
  letter-spacing: 1px;
}

.subtitle {
  font-size: 14px;
  color: #8b92a5;
  margin: 0;
}

/* 覆盖 Element Plus 默认 Input 样式以适配暗黑模式 */
:deep(.dark-input .el-input__wrapper) {
  background-color: rgba(0, 0, 0, 0.25) !important;
  box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.08) inset !important;
}
:deep(.dark-input .el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1px #409eff inset !important;
  background-color: rgba(0, 0, 0, 0.4) !important;
}
:deep(.dark-input .el-input__inner) {
  color: #e5eaf3 !important;
}
:deep(.dark-input .el-input__inner::placeholder) {
  color: #6a7185 !important;
}
:deep(.dark-input .el-icon) {
  color: #6a7185;
}

.captcha-row {
  display: flex;
  width: 100%;
  gap: 12px;
}

.captcha-input {
  flex: 1;
}

.captcha-img-wrapper {
  width: 120px;
  height: 40px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.25);
  overflow: hidden;
  flex-shrink: 0;
  transition: border-color 0.3s;
}

.captcha-img-wrapper:hover {
  border-color: rgba(255, 255, 255, 0.2);
}

.captcha-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  filter: contrast(1.1) brightness(0.9); /* 让验证码在暗色下稍微清晰点 */
}

.captcha-loading {
  color: #6a7185;
  font-size: 18px;
}

.login-btn {
  width: 100%;
  font-size: 16px;
  letter-spacing: 4px;
  margin-top: 10px;
  height: 42px;
  background: linear-gradient(90deg, #2563eb, #3b82f6);
  border: none;
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
  transition: all 0.3s;
}

.login-btn:hover {
  background: linear-gradient(90deg, #1d4ed8, #2563eb);
  box-shadow: 0 4px 15px rgba(37, 99, 235, 0.4);
}

.login-footer {
  text-align: center;
  margin-top: 24px;
  font-size: 13px;
  color: #8b92a5;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
}

.dark-divider {
  border-color: rgba(255, 255, 255, 0.1);
}

.register-link {
  color: #409eff;
  cursor: pointer;
  transition: color 0.3s;
}

.register-link:hover {
  color: #79bbff;
  text-decoration: underline;
}

.default-account {
  color: #6a7185;
}
</style>
