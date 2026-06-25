<template>
  <main class="edit-page">
    <section class="edit-card">
      <div class="edit-header">
        <img :src="chatbotLogo" alt="똑닥" class="brand-logo" />
        <h1>회원 정보 수정</h1>
        <p>내 금융 코칭에 사용할 정보를 다시 설정하세요.</p>
      </div>

      <div v-if="loading" class="py-20 text-center text-gray-400 font-black">회원 정보를 불러오고 있습니다.</div>

      <form v-else class="edit-form" @submit.prevent="saveProfile">
        <div class="profile-upload">
          <div class="profile-preview">
            <img v-if="profileImagePreview" :src="profileImagePreview" alt="프로필 미리보기" />
            <span v-else>{{ profileForm.nickname.charAt(0) || profileForm.username.charAt(0) || 'U' }}</span>
          </div>
          <label class="upload-button">
            프로필 이미지 변경
            <input type="file" accept="image/*" @change="handleProfileImageChange" />
          </label>
        </div>

        <div class="form-grid">
          <label class="field">
            <span>ID</span>
            <input :value="profileForm.username" type="text" disabled />
          </label>

          <label class="field">
            <span>Nickname</span>
            <input v-model.trim="profileForm.nickname" type="text" required />
          </label>

          <label class="field">
            <span>나이</span>
            <input v-model.number="profileForm.age" type="number" min="0" />
          </label>

          <label class="field">
            <span>새 비밀번호</span>
            <input v-model="profileForm.password" type="password" autocomplete="new-password" placeholder="변경할 때만 입력" />
          </label>

          <label class="field">
            <span>새 비밀번호 확인</span>
            <input v-model="profileForm.passwordConfirm" type="password" autocomplete="new-password" placeholder="새 비밀번호를 다시 입력" />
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
              :class="{ selected: profileForm.investment_experience === exp }"
              @click="profileForm.investment_experience = exp"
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

        <div class="action-row">
          <button type="button" class="secondary-button" @click="goBack">취소</button>
          <button type="submit" class="save-button" :disabled="saving">
            {{ saving ? '저장 중...' : '저장하기' }}
          </button>
        </div>
      </form>
    </section>
  </main>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/api'
import { useAuthStore } from '@/stores/auth'
import chatbotLogo from '@/assets/chatbot-logo.png'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const loading = ref(true)
const saving = ref(false)
const errorMessage = ref('')
const selectedInterests = ref<string[]>([])
const profileImage = ref<File | null>(null)
const profileImagePreview = ref('')
const profileForm = ref({
  username: '',
  nickname: '',
  age: null as number | null,
  investment_experience: '초보',
  password: '',
  passwordConfirm: '',
})

const investmentExperienceOptions = ['초보', '중수', '고수']
const interestOptions = ['일반', '증권', '채권', '예금/적금', '보험', '부동산']

const getMediaUrl = (url: string) => {
  if (!url) return ''
  if (url.startsWith('http')) return url
  if (url.startsWith('profile/')) return `/media/${url}`
  return url.startsWith('/') ? url : `/${url}`
}

const handleProfileImageChange = (event: Event) => {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  profileImage.value = file || null
  profileImagePreview.value = file ? URL.createObjectURL(file) : profileImagePreview.value
}

const fetchProfile = async () => {
  loading.value = true
  try {
    const username = route.params.username as string
    const response = await api.get(`/accounts/api/profile/${username}/`)
    const person = response.data
    profileForm.value = {
      username: person.username || '',
      nickname: person.nickname || '',
      age: person.age ?? null,
      investment_experience: person.investment_experience || '초보',
      password: '',
      passwordConfirm: '',
    }
    profileImagePreview.value = person.profile_image ? getMediaUrl(person.profile_image) : ''
    selectedInterests.value = (person.interest_stocks || '')
      .split(',')
      .map((item: string) => item.trim())
      .filter(Boolean)
  } catch (error) {
    console.error('Profile edit fetch failed', error)
    errorMessage.value = '회원 정보를 불러오지 못했습니다.'
  } finally {
    loading.value = false
  }
}

const saveProfile = async () => {
  errorMessage.value = ''

  if (profileForm.value.password || profileForm.value.passwordConfirm) {
    if (profileForm.value.password.length < 8) {
      errorMessage.value = '비밀번호는 8자 이상 입력해주세요.'
      return
    }
    if (profileForm.value.password !== profileForm.value.passwordConfirm) {
      errorMessage.value = '새 비밀번호와 확인 값이 다릅니다.'
      return
    }
  }

  saving.value = true
  try {
    const formData = new FormData()
    formData.append('nickname', profileForm.value.nickname)
    if (profileForm.value.age !== null) formData.append('age', String(profileForm.value.age))
    formData.append('investment_experience', profileForm.value.investment_experience)
    formData.append('interest_stocks', selectedInterests.value.join(','))
    if (profileForm.value.password) formData.append('password', profileForm.value.password)
    if (profileImage.value) formData.append('profile_image', profileImage.value)

    const response = await api.put('/accounts/api/user/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    authStore.user = { ...authStore.user, ...response.data }
    router.push({ name: 'profile', params: { username: profileForm.value.username } })
  } catch (error) {
    console.error('Profile save failed', error)
    errorMessage.value = '회원 정보 저장에 실패했습니다.'
  } finally {
    saving.value = false
  }
}

const goBack = () => {
  router.push({ name: 'profile', params: { username: route.params.username } })
}

onMounted(fetchProfile)
</script>

<style scoped>
.edit-page {
  display: grid;
  place-items: center;
  padding: 36px 16px;
}

.edit-card {
  width: min(100%, 680px);
  padding: 34px;
  border: 1px solid #edf0f4;
  border-radius: 8px;
  background: #ffffff;
  box-shadow: 0 24px 70px rgba(31, 41, 55, 0.12);
}

.edit-header {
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

.edit-header h1 {
  margin: 0;
  color: #7f77dd;
  font-size: 30px;
  font-weight: 900;
}

.edit-header p {
  margin: 8px 0 0;
  color: #6b7280;
  font-size: 14px;
  font-weight: 800;
}

.edit-form {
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

.field input,
.field select {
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

.field input:disabled {
  color: #9ca3af;
  background: #f3f4f6;
}

.field input:focus,
.field select:focus {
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

.action-row {
  display: grid;
  grid-template-columns: 1fr 1.5fr;
  gap: 12px;
}

.secondary-button,
.save-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 52px;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 900;
  transition: transform 160ms ease, background 160ms ease, opacity 160ms ease;
}

.secondary-button {
  background: #f3f4f6;
  color: #6b7280;
}

.save-button {
  background: #7f77dd;
  color: #ffffff;
  box-shadow: 0 16px 30px rgba(127, 119, 221, 0.24);
}

.secondary-button:hover,
.save-button:hover:not(:disabled) {
  transform: translateY(-1px);
}

.save-button:hover:not(:disabled) {
  background: #6d64d5;
}

.save-button:disabled {
  cursor: not-allowed;
  opacity: 0.65;
}

/* ── Dark mode ── */
.dark .edit-card {
  background: #1e2536;
  border-color: #374151;
  box-shadow: 0 24px 70px rgba(0, 0, 0, 0.4);
}

.dark .edit-header h1 {
  color: #a89ff0;
}

.dark .edit-header p {
  color: #9ca3af;
}

.dark .profile-upload {
  background: #161b26;
  border-color: #374151;
}

.dark .field span,
.dark .section-label {
  color: #d1d5db;
}

.dark .section-label span {
  color: #6b7280;
}

.dark .field input,
.dark .field select {
  background: #161b26;
  border-color: #4b5563;
  color: #f3f4f6;
}

.dark .field input:disabled {
  background: #1f2937;
  color: #6b7280;
}

.dark .field input:focus,
.dark .field select:focus {
  background: #1a2035;
  border-color: #7f77dd;
  box-shadow: 0 0 0 4px rgba(127, 119, 221, 0.2);
}

.dark .choice-button {
  background: #161b26;
  border-color: #374151;
  color: #9ca3af;
}

.dark .choice-button:hover {
  border-color: #4b5563;
}

.dark .choice-button.selected {
  background: #2a2550;
  border-color: #7f77dd;
  color: #a89ff0;
}

.dark .secondary-button {
  background: #1f2937;
  color: #9ca3af;
}

.dark .secondary-button:hover {
  background: #273244;
}

.dark .py-20 {
  color: #6b7280;
}
</style>
