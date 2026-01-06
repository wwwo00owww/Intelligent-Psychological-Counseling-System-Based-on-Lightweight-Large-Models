<template>
  <div class="assessment-container">
    <el-container class="main-container">
      <!-- 侧边栏 -->
      <el-aside width="200px" class="sidebar">
        <div class="logo">
          <el-icon size="30" color="#E6A23C"><Document /></el-icon>
          <h2>心理测评</h2>
        </div>
        <el-menu default-active="1" class="nav-menu">
          <el-menu-item index="1" @click="activeTest = 'depression'">
            <el-icon><Sunny /></el-icon>
            <span>抑郁自评</span>
          </el-menu-item>
          <el-menu-item index="2" @click="activeTest = 'anxiety'">
            <el-icon><WindPower /></el-icon>
            <span>焦虑自评</span>
          </el-menu-item>
          <el-menu-item index="3" @click="activeTest = 'stress'">
            <el-icon><HotWater /></el-icon>
            <span>压力测试</span>
          </el-menu-item>
          <el-menu-item index="4" @click="activeTest = 'sleep'">
            <el-icon><Moon /></el-icon>
            <span>睡眠质量</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <!-- 主内容区 -->
      <el-main class="main-content">
        <div class="assessment-header">
          <h1>心理测评中心</h1>
          <p class="subtitle">通过科学量表评估您的心理健康状况</p>
        </div>

        <!-- 测评内容 -->
        <div class="test-content">
          <div v-if="!currentTest">
            <el-empty description="请从左侧选择测评类型" />
          </div>

          <div v-else>
            <!-- 抑郁自评量表 (PHQ-9) -->
            <div v-if="activeTest === 'depression'" class="test-section">
              <h2>抑郁自评量表 (PHQ-9)</h2>
              <p class="test-description">请根据过去两周的情况，回答以下问题：</p>
              
              <el-form :model="phqForm" label-width="120px">
                <div v-for="(question, index) in phqQuestions" :key="index" class="question-item">
                  <el-form-item :label="`${index + 1}. ${question.text}`">
                    <el-radio-group v-model="phqForm[`q${index + 1}`]">
                      <el-radio :label="0">完全不会</el-radio>
                      <el-radio :label="1">几天</el-radio>
                      <el-radio :label="2">一半以上天数</el-radio>
                      <el-radio :label="3">几乎每天</el-radio>
                    </el-radio-group>
                  </el-form-item>
                </div>
                
                <el-form-item>
                  <el-button type="primary" @click="submitPHQ">提交测评</el-button>
                  <el-button @click="resetForm">重置</el-button>
                </el-form-item>
              </el-form>
            </div>

            <!-- 其他测评类型可以类似添加 -->
            <div v-else class="test-placeholder">
              <el-alert type="info" show-icon>
                {{ testTitles[activeTest] }} 功能开发中
              </el-alert>
              <el-button type="primary" @click="$router.push('/chat')" style="margin-top: 20px;">
                返回心理咨询
              </el-button>
            </div>
          </div>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { Document, Sunny, WindPower, HotWater, Moon } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

// 当前活跃的测试
const activeTest = ref<string>('')

// 测评标题映射
const testTitles: Record<string, string> = {
  depression: '抑郁自评量表 (PHQ-9)',
  anxiety: '焦虑自评量表 (GAD-7)',
  stress: '压力测试量表 (PSS)',
  sleep: '睡眠质量指数 (PSQI)'
}

// PHQ-9问题列表
const phqQuestions = ref([
  { text: '做事时提不起劲或没有兴趣' },
  { text: '感到心情低落、沮丧或绝望' },
  { text: '入睡困难、睡不安稳或睡眠过多' },
  { text: '感觉疲倦或没有活力' },
  { text: '食欲不振或吃太多' },
  { text: '觉得自己很糟或觉得自己很失败，或让自己或家人失望' },
  { text: '对事物专注有困难，例如阅读报纸或看电视时' },
  { text: '动作或说话速度缓慢到别人已经觉察？或正好相反，烦躁或坐立不安、动来动去的情况更胜于平常' },
  { text: '有不如死掉或用某种方式伤害自己的念头' }
])

// PHQ-9表单数据
const phqForm = ref<Record<string, number>>({
  q1: 0, q2: 0, q3: 0, q4: 0, q5: 0,
  q6: 0, q7: 0, q8: 0, q9: 0
})

// 计算当前测试标题
const currentTest = computed(() => {
  return activeTest.value ? testTitles[activeTest.value] : ''
})

// 提交PHQ-9测评
const submitPHQ = () => {
  const totalScore = Object.values(phqForm.value).reduce((a, b) => a + b, 0)
  
  let severity = ''
  let suggestion = ''
  
  if (totalScore <= 4) {
    severity = '无抑郁症状'
    suggestion = '您的情绪状态良好，继续保持健康的生活方式'
  } else if (totalScore <= 9) {
    severity = '轻度抑郁'
    suggestion = '建议进行自我调节，适当运动，保持社交活动'
  } else if (totalScore <= 14) {
    severity = '中度抑郁'
    suggestion = '建议寻求心理咨询，可以考虑与专业人士交流'
  } else if (totalScore <= 19) {
    severity = '中重度抑郁'
    suggestion = '建议尽快寻求专业心理咨询或精神科医生帮助'
  } else {
    severity = '重度抑郁'
    suggestion = '请立即寻求专业帮助，必要时联系心理援助热线'
  }
  
  ElMessage.success({
    message: `测评完成！总分：${totalScore}，评估：${severity}`,
    duration: 5000
  })
  
  // 这里可以添加将结果保存到后端的逻辑
  console.log('PHQ-9结果:', { totalScore, severity, suggestion })
}

// 重置表单
const resetForm = () => {
  Object.keys(phqForm.value).forEach(key => {
    phqForm.value[key] = 0
  })
}
</script>

<style scoped lang="scss">
.assessment-container {
  height: 100vh;
  background: linear-gradient(135deg, #fff8f0 0%, #fff0e6 100%);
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
      color: #E6A23C;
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

.assessment-header {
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

.test-content {
  max-width: 800px;
  margin: 0 auto;
  background: white;
  padding: 30px;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.test-section {
  h2 {
    color: #E6A23C;
    margin-bottom: 10px;
  }
  
  .test-description {
    color: #606266;
    margin-bottom: 30px;
    font-size: 14px;
  }
}

.question-item {
  margin-bottom: 25px;
  padding-bottom: 20px;
  border-bottom: 1px solid #f2f6fc;
  
  &:last-child {
    border-bottom: none;
  }
}

.test-placeholder {
  text-align: center;
  padding: 40px 0;
}
</style>