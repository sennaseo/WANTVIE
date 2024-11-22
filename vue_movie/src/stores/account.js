import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import axios from 'axios'
import router from '@/router'

export const useAccountStore = defineStore('account', () => {
  const API_URL = 'http://127.0.0.1:8000'
  const token = ref(null)
  const isLogin = computed(()=>{
    if (token.value === null){
      return false
    } else {
      return true
    }
  })
  const signUp = function(payload){
    const username = payload.username
    const password1 = payload.password1
    const password2 = payload.password2

    axios({
      method: 'post',
      url: `${API_URL}/accounts/signup/`,
      data: {
        username, password1, password2
      }
    })
    .then(res => {
      console.log('회원가입이 완료되었습니다.')
      const password = password1
      logIn({username, password})
    })
    .catch(err => console.log(err))
  }

  const logIn = function(payload){
    const username =payload.username
    const password = payload.password

    axios({
      method: 'post',
      url: `${API_URL}/accounts/login/`,
      data: {
        username, password
      }
    })
    .then(res => {
      token.value = res.data.key
      router.push({name: 'MainView'})
      console.log('로그인 성공')
    })
    .catch(err => console.log(err))
  }


  const logOut = function(){
    axios({
      method: 'post',
      url: `${API_URL}/accounts/logout/`,
      headers: {
        Authorization: `Token ${token.value}`
      }
    })
    .then((res) => {
      token.value = null
      router.push({ name: 'MainView' })
      console.log('로그아웃 되었습니다.')
    })
    .catch((err) => console.log(err))
  }
  
  return { logOut, isLogin, signUp, logIn, token, API_URL }
}, {persist: true})
