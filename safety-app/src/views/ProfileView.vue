<template>
  <div class="profile-page">
    <div class="page-content-no-tab" style="padding-top: 0;">
      <!-- User Header -->
      <div class="user-header">
        <div class="user-avatar">
          <span v-if="!userStore.userInfo?.avatar">&#128100;</span>
          <img v-else :src="userStore.userInfo.avatar" alt="avatar" />
        </div>
        <div class="user-info">
          <h3 class="user-name">{{ userStore.userName }}</h3>
          <p class="user-role">{{ userStore.userInfo?.role || '安全巡查员' }}</p>
          <p class="user-phone">{{ userStore.userInfo?.phone || '' }}</p>
        </div>
      </div>

      <!-- Stats -->
      <div class="profile-stats">
        <div class="profile-stat">
          <div class="stat-num">28</div>
          <div class="stat-label">巡查次数</div>
        </div>
        <div class="profile-stat">
          <div class="stat-num">12</div>
          <div class="stat-label">发现隐患</div>
        </div>
        <div class="profile-stat">
          <div class="stat-num">85</div>
          <div class="stat-label">平均评分</div>
        </div>
      </div>

      <!-- Menu List -->
      <div class="menu-card card">
        <div class="menu-item" @click="$router.push('/inspect')">
          <span class="menu-icon">&#128202;</span>
          <span class="menu-text">巡查统计</span>
          <span class="menu-arrow">&gt;</span>
        </div>
        <div class="menu-item" @click="$router.push('/hazard')">
          <span class="menu-icon">&#128221;</span>
          <span class="menu-text">整改记录</span>
          <span class="menu-arrow">&gt;</span>
        </div>
        <div class="menu-item">
          <span class="menu-icon">&#128276;</span>
          <span class="menu-text">消息通知</span>
          <span class="menu-badge">3</span>
          <span class="menu-arrow">&gt;</span>
        </div>
        <div class="menu-item">
          <span class="menu-icon">&#128190;</span>
          <span class="menu-text">离线数据</span>
          <span class="menu-arrow">&gt;</span>
        </div>
      </div>

      <div class="menu-card card">
        <div class="menu-item">
          <span class="menu-icon">&#9881;</span>
          <span class="menu-text">系统设置</span>
          <span class="menu-arrow">&gt;</span>
        </div>
        <div class="menu-item">
          <span class="menu-icon">&#8505;</span>
          <span class="menu-text">关于系统</span>
          <span class="menu-desc">v1.0.0</span>
          <span class="menu-arrow">&gt;</span>
        </div>
      </div>

      <!-- Logout -->
      <div class="logout-section">
        <button class="btn btn-outline logout-btn" @click="handleLogout">退出登录</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

async function handleLogout() {
  try {
    await ElMessageBox.confirm('确认退出登录？', '提示', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning',
    })
    userStore.logout()
    ElMessage.success('已退出登录')
    router.replace('/login')
  } catch {
    // cancelled
  }
}
</script>

<style scoped lang="scss">
.profile-page {
  height: 100%;
  background: var(--bg-page);
}

.user-header {
  background: linear-gradient(135deg, var(--primary), var(--primary-light));
  padding: 30px 20px 24px;
  display: flex;
  align-items: center;
  gap: 16px;

  .user-avatar {
    width: 64px;
    height: 64px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.2);
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    border: 3px solid rgba(255, 255, 255, 0.4);

    span {
      font-size: 36px;
    }

    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
  }

  .user-info {
    .user-name {
      font-size: 20px;
      font-weight: 600;
      color: #fff;
      margin-bottom: 4px;
    }

    .user-role {
      font-size: 14px;
      color: rgba(255, 255, 255, 0.8);
      margin-bottom: 2px;
    }

    .user-phone {
      font-size: 13px;
      color: rgba(255, 255, 255, 0.6);
    }
  }
}

.profile-stats {
  display: flex;
  background: #fff;
  margin: -12px 16px 0;
  border-radius: 12px;
  padding: 16px;
  box-shadow: var(--shadow);
  position: relative;
  z-index: 10;

  .profile-stat {
    flex: 1;
    text-align: center;

    .stat-num {
      font-size: 22px;
      font-weight: 700;
      color: var(--primary);
    }

    .stat-label {
      font-size: 12px;
      color: var(--text-hint);
      margin-top: 4px;
    }
  }
}

.menu-card {
  margin-top: 12px;

  .menu-item {
    display: flex;
    align-items: center;
    padding: 14px 0;
    border-bottom: 1px solid #F5F5F5;
    cursor: pointer;

    &:last-child { border-bottom: none; }

    &:active { opacity: 0.7; }

    .menu-icon {
      font-size: 20px;
      margin-right: 12px;
    }

    .menu-text {
      flex: 1;
      font-size: 15px;
      color: var(--text-primary);
    }

    .menu-desc {
      font-size: 13px;
      color: var(--text-hint);
      margin-right: 8px;
    }

    .menu-badge {
      min-width: 18px;
      height: 18px;
      background: var(--danger);
      color: #fff;
      font-size: 11px;
      border-radius: 9px;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 0 5px;
      margin-right: 8px;
    }

    .menu-arrow {
      color: #ccc;
      font-size: 16px;
    }
  }
}

.logout-section {
  padding: 24px 16px 40px;

  .logout-btn {
    color: var(--danger);
    border-color: var(--danger);
  }
}
</style>
