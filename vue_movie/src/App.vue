<template>
  <header>
    <div class="player-container">
      <nav class="main-nav">
        <RouterLink class="nav-link" :to="{name: 'MainView'}">Home</RouterLink> |
        <RouterLink class="nav-link" :to="{name: 'LogInView'}">Login</RouterLink> |
        <RouterLink class="nav-link" :to="{name: 'SignUpView'}">Signup</RouterLink> |
        <RouterLink class="nav-link" :to="{name: 'ProfileView'}">Profile</RouterLink> |
        <a href="#" class="nav-link nav-tickets">My tickets</a>
      </nav>
      <div class="logo">MOVIS</div>
      <RouterView />
    </div>
  </header>
</template>
<script setup>
import { RouterLink, RouterView } from 'vue-router'


</script>

<style scoped>
.player-container {
  position: relative;
  width: 100%;
  height: 100vh;
  /* background: #f5f5f5; */
  overflow: hidden;
}
.logo {
  position: absolute;
  top: 20px;
  left: 20px;
  font-weight: bold;
  font-size: 24px;
}
.main-nav {
  position: absolute;
  top: 20px;
  right: 20px;
  display: flex;
  gap: 30px;
  align-items: center;
}

.nav-link {
  color: #333;
  text-decoration: none;
  font-size: 14px;
}
.nav-tickets {
  padding: 8px 20px;
  border: 1px solid #333;
  border-radius: 20px;
}
</style>
