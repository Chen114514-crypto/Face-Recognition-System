<template>
  <div class="auth-page">
    <div class="auth-box">
      <div class="auth-header">
        <el-icon size="48" color="#1890ff"><Camera /></el-icon>
        <h2>人脸识别签到系统</h2>
        <p class="auth-subtitle">管理员登录</p>
      </div>
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top" @submit.prevent>
        <el-form-item prop="identifier">
          <el-input
            v-model="form.identifier"
            placeholder="手机号 或 用户名"
            size="large"
            prefix-icon="User"
            autocomplete="username"
            maxlength="50"
          />
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="密码"
            size="large"
            prefix-icon="Lock"
            show-password
            autocomplete="current-password"
            @keyup.enter="handleLogin"
          />
        </el-form-item>
        <el-form-item prop="captcha_code">
          <div class="captcha-row">
            <el-input
              v-model="form.captcha_code"
              placeholder="验证码（不区分大小写）"
              size="large"
              style="flex:1"
              @keyup.enter="handleLogin"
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
          type="primary"
          size="large"
          style="width:100%;margin-top:4px"
          :loading="loading"
          @click="handleLogin"
        >
          登 录
        </el-button>
      </el-form>
      <div class="auth-footer">
        还没有账号？
        <el-link type="primary" @click="$router.push('/register')">立即注册</el-link>
      </div>
      <el-divider>默认账号</el-divider>
      <p class="hint-text">默认管理员：<code>admin</code> / <code>admin123</code></p>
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
  } catch (e) {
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
  background: linear-gradient(135deg, #001529 0%, #003366 50%, #1890ff22 100%);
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
  margin-bottom: 32px;
}
.auth-header h2 {
  font-size: 22px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 12px 0 4px;
}
.auth-subtitle {
  color: #999;
  font-size: 14px;
}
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
  transition: opacity 0.2s;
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
.hint-text {
  text-align: center;
  color: #999;
  font-size: 12px;
}
.hint-text code {
  background: #f5f5f5;
  padding: 1px 6px;
  border-radius: 4px;
  color: #1890ff;
}
</style>
