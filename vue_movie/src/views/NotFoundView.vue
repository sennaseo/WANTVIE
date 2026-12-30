<template>
  <main>
    <h1>페이지를 찾을 수 없습니다</h1>
    <RouterLink :to="{ name: 'MainView' }">메인으로</RouterLink>
  </main>
</template>

<style scoped>
main {
  display: grid;
  place-content: center;
  min-height: 80vh;
  text-align: center;
}

a {
  text-decoration: underline;
}
</style>
