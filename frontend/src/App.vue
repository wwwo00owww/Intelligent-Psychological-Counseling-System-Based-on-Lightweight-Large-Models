<template>
  <div id="app">
    <el-container class="main-container">
      <!-- 侧边栏 -->
      <el-aside width="200px" class="sidebar">
        <div class="logo">
          <el-icon size="30" color="#409EFF"><ChatDotRound /></el-icon>
          <h2>心灵助手</h2>
        </div>
        <el-menu default-active="1" class="nav-menu">
          <el-menu-item index="1">
            <el-icon><ChatDotRound /></el-icon>
            <span>心理咨询</span>
          </el-menu-item>
          <el-menu-item index="2">
            <el-icon><Document /></el-icon>
            <span>心理测评</span>
          </el-menu-item>
          <el-menu-item index="3">
            <el-icon><Reading /></el-icon>
            <span>心理知识</span>
          </el-menu-item>
          <el-menu-item index="4">
            <el-icon><User /></el-icon>
            <span>个人中心</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <!-- 主内容区 -->
      <el-container>
        <el-header class="header">
          <div class="header-left">
            <h1>基于轻量化大模型的智能心理咨询系统</h1>
          </div>
          <div class="header-right">
            <el-button type="primary" @click="showLogin = true" v-if="!isLoggedIn">
              登录/注册
            </el-button>
            <div v-else class="user-info">
              <el-avatar :size="32" src="https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png" />
              <span class="username">用户{{ userId }}</span>
            </div>
          </div>
        </el-header>

        <el-main class="main-content">
          <router-view />
        </el-main>

        <el-footer class="footer">
          <p>© 2024 智能心理咨询系统 | 毕业设计项目 | 重要提示：本系统为AI辅助工具，不能替代专业心理咨询</p>
        </el-footer>
      </el-container>
    </el-container>

    <!-- 登录对话框 -->
    <el-dialog v-model="showLogin" title="用户登录" width="400px">
      <el-form :model="loginForm" label-width="80px">
        <el-form-item label="用户名">
          <el-input v-model="loginForm.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="loginForm.password" type="password" placeholder="请输入密码" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleLogin">登录</el-button>
          <el-button @click="showRegister = true">注册新账号</el-button>
        </el-form-item>
      </el-form>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import {
  ChatDotRound,
  Document,
  Reading,
  User
} from '@element-plus/icons-vue'

// 状态管理
const isLoggedIn = ref(false)
const userId = ref('001')
const showLogin = ref(false)
const showRegister = ref(false)

const loginForm = reactive({
  username: '',
  password: ''
})

const handleLogin = () => {
  console.log('登录信息:', loginForm)
  // TODO: 调用登录API
  isLoggedIn.value = true
  showLogin.value = false
}
</script>

<style scoped lang="scss">
.main-container {
  height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4edf5 100%);
}

.sidebar {
  background: white;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.1);
  
  .logo {
    padding: 20px;
    text-align: center;
    border-bottom: 1px solid #e4e7ed;
    
    h2 {
      margin: 10px 0 0 0;
      color: #409EFF;
    }
  }
  
  .nav-menu {
    border-right: none;
  }
}

.header {
  background: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  
  .header-left h1 {
    margin: 0;
    font-size: 20px;
    color: #303133;
  }
  
  .user-info {
    display: flex;
    align-items: center;
    gap: 10px;
    
    .username {
      font-weight: 500;
    }
  }
}

.main-content {
  padding: 20px;
  min-height: calc(100vh - 120px);
}

.footer {
  background: #f5f7fa;
  color: #909399;
  text-align: center;
  padding: 10px;
  font-size: 12px;
  border-top: 1px solid #e4e7ed;
}
</style>