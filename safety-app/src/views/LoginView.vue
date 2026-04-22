<template>
  <div class="login-page">
    <div class="login-bg">
      <div class="login-header">
        <div class="logo-area">
          <div class="logo-icon">&#128737;</div>
          <h1 class="app-name">安全管理巡查诊治系统</h1>
          <p class="app-desc">Safety Inspection & Diagnosis System</p>
        </div>
      </div>

      <div class="login-form">
        <div class="form-card">
          <h2 class="form-title">账号登录</h2>

          <div class="input-group">
            <div class="input-icon">&#128241;</div>
            <input
              v-model="phone"
              type="tel"
              placeholder="请输入手机号"
              maxlength="11"
              class="form-input"
            />
          </div>

          <div class="input-group">
            <div class="input-icon">&#128274;</div>
            <input
              v-model="password"
              :type="showPassword ? 'text' : 'password'"
              placeholder="请输入密码"
              class="form-input"
              @keyup.enter="handleLogin"
            />
            <div class="toggle-pwd" @click="showPassword = !showPassword">
              {{ showPassword ? '&#128065;' : '&#128064;' }}
            </div>
          </div>

          <button class="btn btn-primary login-btn" @click="handleLogin" :disabled="loading">
            {{ loading ? '登录中...' : '登 录' }}
          </button>

          <div class="login-footer">
            <span class="forgot-pwd">忘记密码？</span>
            <span class="register">联系管理员</span>
          </div>
        </div>
      </div>

      <div class="login-bottom">
        <p>安全巡查，守护生命</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

const phone = ref('13800138000')
const password = ref('123456')
const showPassword = ref(false)
const loading = ref(false)

async function handleLogin() {
  if (!phone.value || phone.value.length !== 11) {
    ElMessage.warning('请输入正确的手机号')
    return
  }
  if (!password.value) {
    ElMessage.warning('请输入密码')
    return
  }

  loading.value = true
  try {
    await userStore.login(phone.value, password.value)
    ElMessage.success('登录成功')
    router.replace('/')
  } catch (e: any) {
    ElMessage.error(e.message || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped lang="scss">
.login-page {
  width: 100%;
  height: 100vh;
  max-width: 430px;
  margin: 0 auto;
  overflow: hidden;

  @media (min-width: 431px) {
    border-radius: 40px;
    height: 932px;
    margin-top: 20px;
    border: 8px solid #1a1a1a;
  }
}

.login-bg {
  width: 100%;
  height: 100%;
  background: linear-gradient(180deg, #0D2B45 0%, #1F4E79 40%, #2A6496 100%);
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 0 24px;
  position: relative;
}

.login-header {
  padding-top: 80px;
  text-align: center;

  .logo-area {
    .logo-icon {
      font-size: 64px;
      margin-bottom: 16px;
      filter: drop-shadow(0 4px 8px rgba(0,0,0,0.3));
    }

    .app-name {
      font-size: 24px;
      font-weight: 700;
      color: #fff;
      letter-spacing: 2px;
      margin-bottom: 8px;
    }

    .app-desc {
      font-size: 13px;
      color: rgba(255, 255, 255, 0.7);
      letter-spacing: 1px;
    }
  }
}

.login-form {
  width: 100%;
  margin-top: 50px;

  .form-card {
    background: #fff;
    border-radius: 20px;
    padding: 32px 24px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);

    .form-title {
      font-size: 20px;
      font-weight: 600;
      color: var(--text-primary);
      margin-bottom: 28px;
      text-align: center;
    }
  }
}

.input-group {
  display: flex;
  align-items: center;
  border: 1.5px solid #E8E8E8;
  border-radius: 12px;
  padding: 0 14px;
  height: 50px;
  margin-bottom: 16px;
  transition: border-color 0.2s;

  &:focus-within {
    border-color: var(--primary);
  }

  .input-icon {
    font-size: 18px;
    margin-right: 10px;
    flex-shrink: 0;
  }

  .form-input {
    flex: 1;
    border: none;
    outline: none;
    font-size: 15px;
    color: var(--text-primary);
    background: transparent;

    &::placeholder {
      color: #C0C4CC;
    }
  }

  .toggle-pwd {
    font-size: 18px;
    cursor: pointer;
    padding: 4px;
    opacity: 0.6;

    &:active {
      opacity: 1;
    }
  }
}

.login-btn {
  margin-top: 8px;
  height: 50px;
  font-size: 17px;
  font-weight: 600;
  letter-spacing: 4px;
}

.login-footer {
  display: flex;
  justify-content: space-between;
  margin-top: 20px;

  span {
    font-size: 13px;
    color: var(--text-hint);
    cursor: pointer;

    &:active {
      color: var(--primary);
    }
  }
}

.login-bottom {
  position: absolute;
  bottom: 40px;
  text-align: center;

  p {
    font-size: 13px;
    color: rgba(255, 255, 255, 0.5);
    letter-spacing: 2px;
  }
}
</style>
