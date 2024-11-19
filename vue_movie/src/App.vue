<template>
  <header>
    <RouterLink class="logo" :to="{name: 'MainView'}">MOVIS</RouterLink> 
    <nav class="nav-link main-nav">
      <a href="#" class="nav-link">Cinema Info</a>
      <a href="#" class="nav-link">Ticket Info</a>
      <!-- <RouterLink class="nav-link" :to="{name: 'LogInView'}">Login</RouterLink> 
      <RouterLink class="nav-link" :to="{name: 'SignUpView'}">Signup</RouterLink> -->
    </nav>
    <RouterLink class="nav-btn" :to="{name: 'ProfileView'}">Profile</RouterLink>
    </header>
    <div class="player-container">
      <RouterView />
    </div>
</template>
<script setup>
import { RouterLink, RouterView } from 'vue-router'


</script>

<style scoped>
header{
  background: #f5f5f5;
  width: 100%;
  height: 10vh;
  display: flex;
  justify-content: center;
}
.player-container {
  position: relative;
  width: 100%;
  height: 90vh;
  background: #f5f5f5;
  overflow: hidden;
}
.logo {
  position: absolute;
  top: 20px;
  left: 20px;
  font-weight: bold;
  font-size: 24px;
  text-decoration: none;
}
.main-nav {
  width: 100%;
  position: absolute;
  display: flex;
  gap: 70px;
  align-items: center;
  justify-content: center;
  margin: 30px;
}

.nav-link {
  color: #333;
  text-decoration: none;
  text-decoration-line: none;
  font-size: 14px;
}
.nav-btn {
  position: absolute;
  top: 20px;
  right: 20px;
  padding: 8px 20px;
  border: 1px solid #333;
  background-color: #333;
  color: #f5f5f5;
  border-radius: 20px;
  text-decoration: none;
  font-size: 14px;
}
</style>
