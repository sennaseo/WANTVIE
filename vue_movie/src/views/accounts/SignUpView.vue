<template>
  <div class="signup-container">
    <div class="signup-box">
      <h1 class="title">Create Account</h1>
      <form @submit.prevent="signUp" class="signup-form">
        <div class="form-group">
          <label for="username">Username</label>
          <div class="input-wrapper">
            <input 
              type="text" 
              id="username" 
              v-model.trim="username"
              placeholder="Enter your username"
              class="form-input">
          </div>
        </div>
        
        <div class="form-group">
          <label for="password1">Password</label>
          <div class="input-wrapper">
            <input 
              type="password" 
              id="password1" 
              v-model.trim="password1"
              placeholder="Enter your password"
              class="form-input">
          </div>
        </div>

        <div class="form-group">
          <label for="password2">Password Confirmation</label>
          <div class="input-wrapper">
            <input 
              type="password" 
              id="password2" 
              v-model.trim="password2"
              placeholder="Confirm your password"
              class="form-input">
          </div>
        </div>
        
        <button type="submit" class="signup-button">
          Sign Up
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { useAccountStore } from '@/stores/account';
import { ref } from 'vue';

const store = useAccountStore()

const username = ref(null)
const password1 = ref(null)
const password2 = ref(null)

const signUp = function(){
  const payload = {
    username: username.value,
    password1: password1.value,
    password2: password2.value
  }
  store.signUp(payload)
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

.input-wrapper {
  width: 100%;
  position: relative;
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
</style>