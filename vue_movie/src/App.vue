
<template>
  <header>
      <nav>
        <RouterLink :to="{name: 'MainView'}">Home</RouterLink> |
        <RouterLink :to="{name: 'LogInView'}">Login</RouterLink> |
        <RouterLink :to="{name: 'SignUpView'}">Signup</RouterLink> |
        <RouterLink :to="{name: 'ProfileView'}">Profile</RouterLink> |
      </nav>
  </header>

  <RouterView />
</template>
<script setup>
import { RouterLink, RouterView } from 'vue-router'


</script>

<style scoped>

</style>
