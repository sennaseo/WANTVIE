<template>
  <main class="signup-container">
    <div class="signup-box">
      <h1 class="title">Create Account</h1>
      <form class="signup-form" @submit.prevent="submit">
        <div v-for="field in FIELDS" :key="field.name" class="form-group">
          <label :for="field.name">{{ field.label }}</label>
          <input
            :id="field.name"
            v-model.trim="form[field.name]"
            :type="field.type"
            :placeholder="field.placeholder"
            :autocomplete="field.autocomplete"
            :aria-invalid="!!errors[field.name]"
            required
            class="form-input"
          >
          <p v-for="message in errors[field.name]" :key="message" class="error" role="alert">{{ message }}</p>
        </div>
        <p v-if="error" class="error" role="alert">{{ error }}</p>

        <button class="signup-button" :disabled="isLoading">Sign Up</button>
      </form>
    </div>
  </main>
</template>

<script setup>
import { reactive, ref } from 'vue'

import { errorMessage } from '@/api/client'
import { useLogin } from '@/composables/useLogin'
import { useAccountStore } from '@/stores/account'

const FIELDS = [
  { name: 'username', label: 'Username', type: 'text', placeholder: 'Enter your username', autocomplete: 'username' },
  { name: 'password1', label: 'Password', type: 'password', placeholder: 'Enter your password', autocomplete: 'new-password' },
  { name: 'password2', label: 'Password Confirmation', type: 'password', placeholder: 'Confirm your password', autocomplete: 'new-password' },
]

const store = useAccountStore()
const { goBack } = useLogin()
const form = reactive({ username: '', password1: '', password2: '' })
const isLoading = ref(false)
const errors = ref({})
const error = ref('')

async function submit() {
  isLoading.value = true
  errors.value = {}
  error.value = ''
  try {
    await store.signUp(form)
    await goBack()
  } catch (failure) {
    const { status, data } = failure.response ?? {}
    const isFieldError = status === 400 && FIELDS.some(({ name }) => data[name])
    if (isFieldError) errors.value = data
    else error.value = errorMessage(failure, '가입하지 못했습니다.')
  } finally {
    isLoading.value = false
  }
}
</script>

<style scoped>
.signup-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0a0c12 0%, #060810 100%);
  padding: 20px;
}

.signup-box {
  background: #141518;
  padding: 3rem;
  border-radius: 15px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.5);
  width: 100%;
  max-width: 420px;
  border: 1px solid #1f2128;
}

.title {
  color: #e2e8f0;
  font-size: 1.875rem;
  font-weight: 700;
  text-align: center;
  margin-bottom: 2.5rem;
}

.signup-form {
  display: flex;
  flex-direction: column;
  gap: 2rem;
  width: 100%;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  width: 100%;
}

.form-group label {
  color: #a0aec0;
  font-size: 0.875rem;
  font-weight: 500;
  padding-left: 0.25rem;
}

.form-input {
  width: 100%;
  height: 48px;
  padding: 0 1.25rem;
  border: 1px solid #2d3748;
  border-radius: 0.5rem;
  font-size: 1rem;
  transition: all 0.3s ease;
  background-color: #1a1c23;
  color: #e2e8f0;
  box-sizing: border-box;
}

.form-input::placeholder {
  color: #718096;
}

.form-input:focus {
  outline: none;
  border-color: #22c55e;
  box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.1);
}

.signup-button {
  width: 100%;
  background: linear-gradient(135deg, #059669 0%, #22c55e 100%);
  color: white;
  height: 48px;
  margin-top: 0.5rem;
  border: none;
  border-radius: 0.5rem;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.signup-button:hover {
  background: linear-gradient(135deg, #047857 0%, #16a34a 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(34, 197, 94, 0.2);
}

.signup-button:active {
  transform: translateY(1px);
}

@media (max-width: 640px) {
  .signup-box {
    padding: 2rem;
  }
  
  .title {
    font-size: 1.5rem;
    margin-bottom: 2rem;
  }

  .signup-form {
    gap: 1.5rem;
  }

  .form-input {
    height: 44px;
  }

  .signup-button {
    height: 44px;
  }
}

.error {
  margin: 0;
  color: #ff7b7b;
  font-size: 0.875rem;
}

.signup-box {
  box-sizing: border-box;
}

.signup-button:disabled {
  opacity: 0.6;
  cursor: wait;
}
</style>
