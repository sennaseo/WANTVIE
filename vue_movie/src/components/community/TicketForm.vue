<template>
  <form class="board-form" @submit.prevent="submit">
    <label class="wide">
      분류
      <select v-model="form.category">
        <option v-for="(label, key) in CATEGORIES" :key="key" :value="key">{{ label }}</option>
      </select>
    </label>
    <label>영화 제목<input v-model.trim="form.movie_title" required maxlength="100"></label>
    <label>극장<input v-model.trim="form.theater" required maxlength="100"></label>
    <label class="wide">상영 일시<input v-model="form.showing_at" type="datetime-local" required></label>
    <label>좌석<input v-model.trim="form.seats" required maxlength="50" placeholder="A1, A2"></label>
    <label>가격(원)<input v-model.number="form.price" type="number" min="0" max="1000000" required></label>
    <label class="wide">내용<textarea v-model.trim="form.content" required maxlength="2000"></textarea></label>
    <p v-if="error" class="error wide" role="alert">{{ error }}</p>
    <button class="primary wide" :disabled="isSaving">등록</button>
  </form>
</template>

<script setup>
import { reactive, ref } from 'vue'

import { api, errorMessage } from '@/api/client'
import { CATEGORIES } from './categories'

const emit = defineEmits(['saved'])
const form = reactive({
  category: 'exchange',
  movie_title: '',
  theater: '',
  showing_at: '',
  seats: '',
  price: '',
  content: '',
})
const isSaving = ref(false)
const error = ref('')

async function submit() {
  isSaving.value = true
  error.value = ''
  try {
    await api.post('tickets/', form)
    emit('saved')
  } catch (failure) {
    error.value = errorMessage(failure, '등록하지 못했습니다.')
  } finally {
    isSaving.value = false
  }
}
</script>
