<template>
  <main class="signup-page">
    <section class="signup-card">
      <div class="signup-header">
        <img :src="chatbotLogo" alt="똑닥" class="brand-logo" />
        <h1>똑닥</h1>
        <p>내 손 안의 금융 코치</p>
      </div>

      <form class="signup-form" @submit.prevent="handleSignup">
        <div class="profile-upload">
          <div class="profile-preview">
            <img v-if="profileImagePreview" :src="profileImagePreview" alt="프로필 미리보기" />
            <span v-else>{{ nickname.charAt(0) || email.charAt(0) || 'U' }}</span>
          </div>
          <label class="upload-button">
            프로필 이미지 선택
            <input type="file" accept="image/*" @change="handleProfileImageChange" />
          </label>
        </div>

        <div class="form-grid">
          <label class="field">
            <span>이메일</span>
            <input v-model.trim="email" type="email" autocomplete="email" placeholder="example@email.com" required />
          </label>

          <label class="field">
            <span>Password</span>
            <input v-model="password" type="password" autocomplete="new-password" placeholder="비밀번호" required />
          </label>

          <label class="field">
            <span>이름</span>
            <input v-model.trim="nickname" type="text" placeholder="이름을 입력하세요" required />
          </label>

          <label class="field">
            <span>나이</span>
            <input v-model.number="age" type="number" min="0" placeholder="55" required />
          </label>
        </div>

        <div class="section-block">
          <p class="section-label">투자 경험</p>
          <div class="choice-grid three">
            <button
              v-for="exp in investmentExperienceOptions"
              :key="exp"
              type="button"
              class="choice-button"
              :class="{ selected: investmentExperience === exp }"
              @click="investmentExperience = exp"
            >
              {{ exp }}
            </button>
          </div>
        </div>

        <div class="section-block">
          <p class="section-label">관심 금융 분야 <span>(다중 선택)</span></p>
          <div class="choice-grid">
            <label
              v-for="opt in interestOptions"
              :key="opt"
              class="choice-button"
              :class="{ selected: selectedInterests.includes(opt) }"
            >
              <input v-model="selectedInterests" type="checkbox" :value="opt" />
              <span>{{ opt }}</span>
            </label>
          </div>
        </div>

        <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>

        <button type="submit" class="signup-button" :disabled="loading">
          {{ loading ? '처리 중...' : '계정 만들기' }}
        </button>
      </form>

      <div class="login-link">
        <span>이미 회원이신가요?</span>
        <router-link to="/login">로그인</router-link>
      </div>
    </section>
  </main>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'
import { useAuthStore } from '@/stores/auth'
import chatbotLogo from '@/assets/chatbot-logo.png'

const email = ref('')
const password = ref('')
const nickname = ref('')
const age = ref<number | null>(null)
const investmentExperience = ref('초보')
const selectedInterests = ref<string[]>([])
const profileImage = ref<File | null>(null)
const profileImagePreview = ref('')
const loading = ref(false)
const errorMessage = ref('')

const router = useRouter()
const authStore = useAuthStore()

const investmentExperienceOptions = ['초보', '중수', '고수']
const interestOptions = ['일반', '증권', '채권', '예금/적금', '보험', '부동산']

const handleProfileImageChange = (event: Event) => {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  profileImage.value = file || null
  profileImagePreview.value = file ? URL.createObjectURL(file) : ''
}

const handleSignup = async () => {
  loading.value = true
  errorMessage.value = ''
  try {
    const formData = new FormData()
    formData.append('email', email.value)
    formData.append('password', password.value)
    formData.append('nickname', nickname.value)
    if (age.value !== null) formData.append('age', String(age.value))
    formData.append('investment_experience', investmentExperience.value)
    formData.append('interest_stocks', selectedInterests.value.join(','))
    if (profileImage.value) formData.append('profile_image', profileImage.value)

    const response = await api.post('/accounts/api/signup/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    authStore.user = response.data
    authStore.isAuthenticated = true
    // 가입 직후 레벨 진단 테스트로 이동
    router.push('/level-test')
  } catch (error: any) {
    errorMessage.value = '회원가입에 실패했습니다. 입력값을 다시 확인해주세요.'
    console.error('Signup failed', error.response?.data || error)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.signup-page {
  display: grid;
  place-items: center;
  padding: 36px 16px;
}

.signup-card {
  width: min(100%, 680px);
  padding: 34px;
  border: 1px solid #edf0f4;
  border-radius: 8px;
  background: #ffffff;
  box-shadow: 0 24px 70px rgba(31, 41, 55, 0.12);
}

.signup-header {
  margin-bottom: 30px;
  text-align: center;
}

.brand-logo {
  display: block;
  width: 108px;
  height: auto;
  margin: 0 auto 14px;
  object-fit: contain;
}

.signup-header h1 {
  margin: 0;
  color: #7f77dd;
  font-size: 30px;
  font-weight: 900;
  letter-spacing: 0;
}

.signup-header p {
  margin: 8px 0 0;
  color: #7f77dd;
  font-size: 14px;
  font-weight: 900;
}

.signup-form {
  display: grid;
  gap: 24px;
}

.profile-upload {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 18px;
  border: 1px solid #edf0f4;
  border-radius: 8px;
  background: #fbfcfe;
}

.profile-preview {
  display: grid;
  place-items: center;
  width: 76px;
  height: 76px;
  overflow: hidden;
  border-radius: 999px;
  background: #f0efff;
  color: #7f77dd;
  font-size: 28px;
  font-weight: 900;
}

.profile-preview img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.upload-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 42px;
  padding: 0 16px;
  border-radius: 8px;
  background: #7f77dd;
  color: #ffffff;
  cursor: pointer;
  font-size: 14px;
  font-weight: 900;
  white-space: nowrap;
}

.upload-button input {
  display: none;
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}

@media (min-width: 640px) {
  .form-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

.field {
  display: grid;
  gap: 8px;
}

.field span,
.section-label {
  color: #9ca3af;
  font-size: 12px;
  font-weight: 900;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.section-label {
  margin: 0 0 10px;
}

.section-label span {
  color: #c0c6d2;
  font-weight: 800;
}

.field input {
  width: 100%;
  height: 50px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 0 15px;
  color: #111827;
  background: #fbfcfe;
  font-size: 15px;
  font-weight: 800;
  outline: none;
  transition: border-color 160ms ease, box-shadow 160ms ease, background 160ms ease;
}

.field input:focus {
  border-color: #7f77dd;
  background: #ffffff;
  box-shadow: 0 0 0 4px rgba(127, 119, 221, 0.12);
}

.choice-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.choice-grid.three {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

@media (min-width: 640px) {
  .choice-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

.choice-button {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 56px;
  padding: 0 12px;
  border: 2px solid #eef0f4;
  border-radius: 8px;
  background: #fbfcfe;
  color: #64748b;
  cursor: pointer;
  font-size: 15px;
  font-weight: 900;
  line-height: 1.2;
  text-align: center;
  transition: border-color 160ms ease, background 160ms ease, color 160ms ease, transform 160ms ease;
}

.choice-button:hover {
  border-color: #d8dcef;
  transform: translateY(-1px);
}

.choice-button.selected {
  border-color: #7f77dd;
  background: #f0efff;
  color: #6d64d5;
}

.choice-button input {
  display: none;
}

.choice-button span {
  display: block;
  width: 100%;
  overflow-wrap: anywhere;
}

.error-message {
  margin: -4px 0 0;
  color: #dc2626;
  font-size: 13px;
  font-weight: 800;
}

.signup-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 52px;
  border-radius: 8px;
  background: #7f77dd;
  color: #ffffff;
  font-size: 15px;
  font-weight: 900;
  box-shadow: 0 16px 30px rgba(127, 119, 221, 0.24);
  transition: transform 160ms ease, background 160ms ease, opacity 160ms ease;
}

.signup-button:hover:not(:disabled) {
  transform: translateY(-1px);
  background: #6d64d5;
}

.signup-button:disabled {
  cursor: not-allowed;
  opacity: 0.65;
}

.login-link {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
  margin-top: 28px;
  padding-top: 24px;
  border-top: 1px solid #f0f2f5;
  color: #9ca3af;
  font-size: 14px;
  font-weight: 800;
}

.login-link a {
  color: #7f77dd;
  font-weight: 900;
}
</style>
