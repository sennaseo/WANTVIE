<template>
  <p v-if="error" class="state" role="alert">
    {{ error }} <button @click="$emit('retry')">다시 시도</button>
  </p>
  <p v-else-if="isLoading" class="state">불러오는 중...</p>
  <p v-else-if="!posts.length" class="state">등록된 글이 없습니다.</p>
  <p v-else-if="posts.length < total" class="state"><button @click="$emit('more')">더 보기</button></p>
</template>

<script setup>
defineProps({
  posts: { type: Array, required: true },
  total: { type: Number, required: true },
  isLoading: Boolean,
  error: { type: String, default: '' },
})
defineEmits(['more', 'retry'])
</script>
