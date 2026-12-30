<template>
  <main class="login-container">
    <div class="login-box">
      <h1 class="title">Welcome Back!</h1>
      <form class="login-form" @submit.prevent="submit(() => store.logIn(form))">
        <div class="form-group">
          <label for="username">Username</label>
          <input id="username" v-model.trim="form.username" required autocomplete="username" placeholder="Enter your username" class="form-input">
        </div>
        <div class="form-group">
          <label for="password">Password</label>
          <input id="password" v-model="form.password" type="password" required autocomplete="current-password" placeholder="Enter your password" class="form-input">
        </div>
        <p v-if="error" class="error" role="alert">{{ error }}</p>

        <button class="login-button" :disabled="isLoading">Log In</button>
      </form>
      <button class="guest-button" :disabled="isLoading" @click="submit(store.logInAsGuest)">가입 없이 둘러보기</button>
      <RouterLink class="link" :to="{ name: 'SignUpView', query: $route.query }">회원가입</RouterLink>
    </div>
  </main>
</template>

<script setup>
import { reactive, ref } from 'vue'

import { errorMessage } from '@/api/client'
import { useLogin } from '@/composables/useLogin'
import { useAccountStore } from '@/stores/account'

const store = useAccountStore()
const { goBack } = useLogin()
const form = reactive({ username: '', password: '' })
const isLoading = ref(false)
const error = ref('')

async function submit(logIn) {
  isLoading.value = true
  error.value = ''
  try {
    await logIn()
    await goBack()
  } catch (failure) {
    error.value = errorMessage(failure, '로그인하지 못했습니다.')
  } finally {
    isLoading.value = false
  }
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0a0c12 0%, #060810 100%);
  padding: 20px;
}

.login-box {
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

.login-form {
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

.login-button {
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

.login-button:hover {
  background: linear-gradient(135deg, #047857 0%, #16a34a 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(34, 197, 94, 0.2);
}

.login-button:active {
  transform: translateY(1px);
}

@media (max-width: 640px) {
  .login-box {
    padding: 2rem;
  }
  
  .title {
    font-size: 1.5rem;
    margin-bottom: 2rem;
  }

  .login-form {
    gap: 1.5rem;
  }

  .form-input {
    height: 44px;
  }

  .login-button {
    height: 44px;
  }
}

.error {
  margin: 0;
  color: #ff7b7b;
  font-size: 0.875rem;
}

.login-box {
  box-sizing: border-box;
}

.guest-button {
  width: 100%;
  height: 48px;
  margin-top: 12px;
  border: 1px solid #2d3748;
  border-radius: 0.5rem;
  background: none;
  color: #e2e8f0;
  font-size: 1rem;
  cursor: pointer;
}

.guest-button:hover {
  border-color: #22c55e;
}

.login-button:disabled,
.guest-button:disabled {
  opacity: 0.6;
  cursor: wait;
}

.link {
  display: block;
  margin-top: 24px;
  color: #a0aec0;
  font-size: 0.875rem;
  text-align: center;
}

.link:hover {
  color: #22c55e;
}
</style>
