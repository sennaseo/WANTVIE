<template>
  <div>
    <h1>LogIn Page</h1>
    <form @submit.prevent="logIn">
      <div>
        <label for="username">username : </label>
        <input type="text" id="username" v-model.trim="username"><br>
      </div>
      
      <div>
        <label for="password">password : </label>
        <input type="password" id="password" v-model.trim="password"><br>
      </div>

      <input type="submit" value="logIn">
    </form>
  </div>
</template>

<script setup>
import { useAccountStore } from '@/stores/account';
import { ref, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router'
const store = useAccountStore()
const router = useRouter()
const route = useRoute()
const username = ref(null)
const password = ref(null)

const logIn = function(){
  const payload = {
    username: username.value,
    password: password.value
  }
  store.logIn(payload)
}

// 이미 로그인된 사용자는 리다이렉트
onMounted(() => {
  const token = localStorage.getItem('token')
  if (token) {
    const redirectPath = route.query.redirect || '/'
    router.push(redirectPath)
  }
})

const handleLoginSuccess = () => {
  const redirectPath = route.query.redirect || '/'
  router.push(redirectPath)
}
</script>

<style scoped>

</style>