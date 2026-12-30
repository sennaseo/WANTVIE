<template>
  <p v-if="list.error" class="state" role="alert">
    {{ list.error }}
    <button @click="$emit('retry')">다시 시도</button>
  </p>
  <p v-else-if="!list.movies.length" class="state">
    {{ list.isLoading ? '불러오는 중...' : '표시할 영화가 없습니다.' }}
  </p>
</template>

<script setup>
defineProps({ list: { type: Object, required: true } })
defineEmits(['retry'])
</script>

<style scoped>
.state {
  padding: 40px 20px;
  color: #999;
  text-align: center;
}

button {
  margin-left: 8px;
  padding: 6px 14px;
  border: 1px solid #555;
  border-radius: 20px;
  background: none;
  color: white;
  cursor: pointer;
}
</style>
