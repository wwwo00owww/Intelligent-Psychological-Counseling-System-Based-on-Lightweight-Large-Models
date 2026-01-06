<template>
  <div class="profile-container">
    <el-container class="main-container">
      <!-- 侧边栏 -->
      <el-aside width="200px" class="sidebar">
        <div class="logo">
          <el-icon size="30" color="#409EFF"><User /></el-icon>
          <h2>个人中心</h2>
        </div>
        <el-menu default-active="1" class="nav-menu">
          <el-menu-item index="1" @click="activeTab = 'info'">
            <el-icon><User /></el-icon>
            <span>个人信息</span>
          </el-menu-item>
          <el-menu-item index="2" @click="activeTab = 'history'">
            <el-icon><Document /></el-icon>
            <span>咨询历史</span>
          </el-menu-item>
          <el-menu-item index="3" @click="activeTab = 'settings'">
            <el-icon><Setting /></el-icon>
            <span>系统设置</span>
          </el-menu-item>
          <el-menu-item index="4" @click="activeTab = 'privacy'">
            <el-icon><Lock /></el-icon>
            <span>隐私保护</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <!-- 主内容区 -->
      <el-main class="main-content">
        <div class="profile-header">
          <h1>个人中心</h1>
          <p class="subtitle">管理您的个人信息和设置</p>
        </div>

        <!-- 内容区域 -->
        <div class="profile-content">
          <!-- 个人信息 -->
          <div v-if="activeTab === 'info'" class="tab-content">
            <el-card class="info-card">
              <template #header>
                <div class="card-header">
                  <h3>基本信息</h3>
                </div>
              </template>
              <div class="user-info">
                <div class="avatar-section">
                  <el-avatar :size="100" :src="userInfo.avatar" />
                  <div class="avatar-actions">
                    <el-button type="primary" size="small">更换头像</el-button>
                  </div>
                </div>
                
                <el-form :model="userInfo" label-width="100px" class="info-form">
                  <el-form-item label="用户名">
                    <el-input v-model="userInfo.username" disabled />
                  </el-form-item>
                  <el-form-item label="邮箱">
                    <el-input v-model="userInfo.email" />
                  </el-form-item>
                  <el-form-item label="年龄">
                    <el-input-number v-model="userInfo.age" :min="1" :max="120" />
                  </el-form-item>
                  <el-form-item label="性别">
                    <el-radio-group v-model="userInfo.gender">
                      <el-radio label="male">男</el-radio>
                      <el-radio label="female">女</el-radio>
                      <el-radio label="other">其他</el-radio>
                      <el-radio label="prefer_not_to_say">不愿透露</el-radio>
                    </el-radio-group>
                  </el-form-item>
                  <el-form-item label="个性签名">
                    <el-input v-model="userInfo.bio" type="textarea" :rows="3" />
                  </el-form-item>
                  <el-form-item>
                    <el-button type="primary" @click="saveUserInfo">保存信息</el-button>
                    <el-button @click="resetUserInfo">重置</el-button>
                  </el-form-item>
                </el-form>
              </div>
            </el-card>
          </div>

          <!-- 咨询历史 -->
          <div v-else-if="activeTab === 'history'" class="tab-content">
            <el-card class="history-card">
              <template #header>
                <div class="card-header">
                  <h3>咨询历史记录</h3>
                  <div class="card-actions">
                    <el-button type="text" @click="exportHistory">导出记录</el-button>
                    <el-button type="text" @click="clearHistory" style="color: #f56c6c;">清空记录</el-button>
                  </div>
                </div>
              </template>
              <div class="history-list">
                <el-empty v-if="consultationHistory.length === 0" description="暂无咨询记录" />
                <div v-else>
                  <el-timeline>
                    <el-timeline-item 
                      v-for="(record, index) in consultationHistory" 
                      :key="index"
                      :timestamp="record.time"
                      placement="top"
                    >
                      <el-card>
                        <h4>{{ record.title }}</h4>
                        <p>{{ record.summary }}</p>
                        <div class="record-meta">
                          <span class="message-count">{{ record.messageCount }} 条消息</span>
                          <span class="duration">{{ record.duration }}</span>
                        </div>
                        <div class="record-actions">
                          <el-button type="text" size="small" @click="viewRecord(record)">查看详情</el-button>
                          <el-button type="text" size="small" @click="deleteRecord(record)">删除</el-button>
                        </div>
                      </el-card>
                    </el-timeline-item>
                  </el-timeline>
                </div>
              </div>
            </el-card>
          </div>

          <!-- 系统设置 -->
          <div v-else-if="activeTab === 'settings'" class="tab-content">
            <el-card class="settings-card">
              <template #header>
                <div class="card-header">
                  <h3>系统设置</h3>
                </div>
              </template>
              <div class="settings-list">
                <el-form label-width="150px">
                  <el-form-item label="消息通知">
                    <el-switch v-model="settings.notifications" />
                    <span class="setting-description">接收咨询提醒和系统通知</span>
                  </el-form-item>
                  
                  <el-form-item label="数据保存期限">
                    <el-select v-model="settings.dataRetention" style="width: 200px;">
                      <el-option label="1个月" value="30" />
                      <el-option label="3个月" value="90" />
                      <el-option label="6个月" value="180" />
                      <el-option label="永久保存" value="permanent" />
                    </el-select>
                    <span class="setting-description">设置对话记录的保存时间</span>
                  </el-form-item>
                  
                  <el-form-item label="自动清空输入框">
                    <el-switch v-model="settings.autoClearInput" />
                    <span class="setting-description">发送消息后自动清空输入框</span>
                  </el-form-item>
                  
                  <el-form-item label="显示情绪分析">
                    <el-switch v-model="settings.showEmotionAnalysis" />
                    <span class="setting-description">在侧边栏显示情绪分析</span>
                  </el-form-item>
                  
                  <el-form-item label="深色模式">
                    <el-switch v-model="settings.darkMode" @change="toggleDarkMode" />
                    <span class="setting-description">切换深色/浅色主题</span>
                  </el-form-item>
                  
                  <el-form-item>
                    <el-button type="primary" @click="saveSettings">保存设置</el-button>
                    <el-button @click="resetSettings">恢复默认</el-button>
                  </el-form-item>
                </el-form>
              </div>
            </el-card>
          </div>

          <!-- 隐私保护 -->
          <div v-else-if="activeTab === 'privacy'" class="tab-content">
            <el-card class="privacy-card">
              <template #header>
                <div class="card-header">
                  <h3>隐私保护</h3>
                </div>
              </template>
              <div class="privacy-content">
                <el-alert type="info" show-icon>
                  我们高度重视您的隐私安全，所有对话内容都经过加密处理。
                </el-alert>
                
                <div class="privacy-options">
                  <h4>数据管理</h4>
                  <div class="privacy-item">
                    <div class="privacy-info">
                      <div class="privacy-title">导出个人数据</div>
                      <div class="privacy-desc">下载您的所有对话记录和个人信息</div>
                    </div>
                    <el-button @click="exportAllData">导出数据</el-button>
                  </div>
                  
                  <div class="privacy-item">
                    <div class="privacy-info">
                      <div class="privacy-title">删除账户</div>
                      <div class="privacy-desc">永久删除账户和所有相关数据</div>
                    </div>
                    <el-button type="danger" @click="deleteAccount">删除账户</el-button>
                  </div>
                </div>
                
                <div class="privacy-tips">
                  <h4>隐私提示</h4>
                  <ul>
                    <li>所有对话内容都进行端到端加密</li>
                    <li>我们不会分享您的个人信息给第三方</li>
                    <li>您可以随时导出或删除您的数据</li>
                    <li>紧急情况下，我们可能会提供转介服务</li>
                  </ul>
                </div>
              </div>
            </el-card>
          </div>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { User, Document, Setting, Lock } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

// ============ 类型定义 ============
interface ConsultationRecord {
  id: number
  title: string
  time: string
  summary: string
  messageCount: number
  duration: string
}

interface UserInfo {
  username: string
  email: string
  age: number
  gender: string
  bio: string
  avatar: string
}

interface SystemSettings {
  notifications: boolean
  dataRetention: string
  autoClearInput: boolean
  showEmotionAnalysis: boolean
  darkMode: boolean
}
// =====================================

// 当前活跃的标签页
const activeTab = ref<string>('info')

// 用户信息
const userInfo = reactive<UserInfo>({
  username: '心灵伙伴',
  email: 'user@example.com',
  age: 25,
  gender: 'prefer_not_to_say',
  bio: '一个正在寻找内心平静的探索者',
  avatar: 'https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png'
})

// 咨询历史
const consultationHistory = ref<ConsultationRecord[]>([
  {
    id: 1,
    title: '工作压力咨询',
    time: '2024-01-15 14:30',
    summary: '讨论了工作压力管理和时间分配的技巧',
    messageCount: 24,
    duration: '45分钟'
  },
  {
    id: 2,
    title: '情绪调节对话',
    time: '2024-01-10 10:15',
    summary: '学习了情绪识别和调节的方法',
    messageCount: 18,
    duration: '30分钟'
  },
  {
    id: 3,
    title: '人际关系探讨',
    time: '2024-01-05 16:45',
    summary: '探讨了如何改善人际关系和沟通技巧',
    messageCount: 32,
    duration: '60分钟'
  }
])

// 系统设置
const settings = reactive<SystemSettings>({
  notifications: true,
  dataRetention: '90',
  autoClearInput: true,
  showEmotionAnalysis: true,
  darkMode: false
})

// 保存用户信息
const saveUserInfo = (): void => {
  ElMessage.success('个人信息已保存')
}

// 重置用户信息
const resetUserInfo = (): void => {
  ElMessage.info('已重置个人信息')
}

// 导出历史记录
const exportHistory = (): void => {
  ElMessage.info('历史记录导出功能开发中')
}

// 清空历史记录
const clearHistory = async (): Promise<void> => {
  try {
    await ElMessageBox.confirm(
      '确定要清空所有咨询历史记录吗？此操作不可恢复。',
      '警告',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    consultationHistory.value = []
    ElMessage.success('历史记录已清空')
  } catch {
    // 用户取消了操作
  }
}

// 查看记录详情
const viewRecord = (record: ConsultationRecord): void => {
  ElMessage.info(`查看记录: ${record.title}`)
}

// 删除单条记录
const deleteRecord = async (record: ConsultationRecord): Promise<void> => {
  try {
    await ElMessageBox.confirm(
      `确定要删除"${record.title}"吗？`,
      '确认删除',
      {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    consultationHistory.value = consultationHistory.value.filter(r => r.id !== record.id)
    ElMessage.success('记录已删除')
  } catch {
    // 用户取消了操作
  }
}

// 保存设置
const saveSettings = (): void => {
  ElMessage.success('系统设置已保存')
}

// 重置设置
const resetSettings = (): void => {
  ElMessage.info('已恢复默认设置')
}

// 切换深色模式
const toggleDarkMode = (value: boolean): void => {
  if (value) {
    document.documentElement.setAttribute('data-theme', 'dark')
    ElMessage.success('已切换至深色模式')
  } else {
    document.documentElement.removeAttribute('data-theme')
    ElMessage.success('已切换至浅色模式')
  }
}

// 导出所有数据
const exportAllData = (): void => {
  ElMessage.info('数据导出功能开发中')
}

// 删除账户
const deleteAccount = async (): Promise<void> => {
  try {
    await ElMessageBox.confirm(
      '确定要永久删除账户吗？所有数据将被清除且无法恢复。',
      '删除账户',
      {
        confirmButtonText: '永久删除',
        cancelButtonText: '取消',
        type: 'error',
        confirmButtonClass: 'el-button--danger'
      }
    )
    ElMessage.success('账户删除请求已提交')
  } catch {
    // 用户取消了操作
  }
}
</script>

<style scoped lang="scss">
.profile-container {
  height: 100vh;
  background: linear-gradient(135deg, #f0f9ff 0%, #e6f7ff 100%);
}

.main-container {
  height: 100%;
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

.main-content {
  padding: 30px;
  overflow-y: auto;
}

.profile-header {
  text-align: center;
  margin-bottom: 30px;
  
  h1 {
    font-size: 28px;
    color: #303133;
    margin-bottom: 8px;
  }
  
  .subtitle {
    color: #909399;
    font-size: 14px;
  }
}

.profile-content {
  max-width: 900px;
  margin: 0 auto;
}

.tab-content {
  .info-card, .history-card, .settings-card, .privacy-card {
    border-radius: 12px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
    border: none;
    
    :deep(.el-card__header) {
      background: #f0f9ff;
      border-bottom: 1px solid #e4e7ed;
      padding: 16px 20px;
      
      .card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        
        h3 {
          margin: 0;
          color: #409EFF;
          font-size: 18px;
        }
        
        .card-actions {
          display: flex;
          gap: 10px;
        }
      }
    }
    
    :deep(.el-card__body) {
      padding: 20px;
    }
  }
}

.user-info {
  display: flex;
  gap: 40px;
  flex-wrap: wrap;
  
  .avatar-section {
    text-align: center;
    
    .avatar-actions {
      margin-top: 15px;
    }
  }
  
  .info-form {
    flex: 1;
    min-width: 300px;
  }
}

.history-list {
  .record-meta {
    display: flex;
    gap: 20px;
    margin-top: 10px;
    font-size: 12px;
    color: #909399;
  }
  
  .record-actions {
    margin-top: 15px;
    display: flex;
    gap: 10px;
  }
}

.settings-list {
  .setting-description {
    margin-left: 10px;
    font-size: 12px;
    color: #909399;
  }
}

.privacy-content {
  .privacy-options {
    margin: 20px 0;
    
    .privacy-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 15px 0;
      border-bottom: 1px solid #e4e7ed;
      
      &:last-child {
        border-bottom: none;
      }
      
      .privacy-info {
        .privacy-title {
          font-weight: 500;
          margin-bottom: 4px;
        }
        
        .privacy-desc {
          font-size: 12px;
          color: #909399;
        }
      }
    }
  }
  
  .privacy-tips {
    margin-top: 30px;
    
    ul {
      margin: 10px 0 0 20px;
      
      li {
        margin-bottom: 8px;
        color: #606266;
      }
    }
  }
}
</style>