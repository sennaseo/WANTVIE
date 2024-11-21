<template>
  <div class="position-relative">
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
  <RouterView />
</div>
</template>
<script setup>
import { RouterLink, RouterView } from 'vue-router'


</script>

<style scoped>
.position-relative{
  position: relative;
  height: 100%;
}
header{
  background: #0e0e0e;
  width: 100%;
  height: 8vh;
  display: flex;
  justify-content: center;
  align-items: center;
  position: sticky;
  top: 0;
  z-index: 2000;
}
.logo {
  position: absolute;
  top: -25px;
  font-weight: bold;
  font-size: 30px;
  text-decoration: none;
  padding: 20px;
  margin: 20px;
  color: white
}

.main-nav {
  width: 90%;
  position: absolute;
  display: flex;
  gap: 70px;
  align-items: center;
  justify-content: flex-start;
  margin: 30px;
}

.nav-link {
  color: #ffffff;
  text-decoration: none;
  text-decoration-line: none;
  font-size: 14px;
}
.nav-btn {
  position: absolute;
  top: 15px;
  right: 40px;
  padding: 10px 30px;
  border: 1px solid #c7c7c7;
  color: #f5f5f5;
  border-radius: 20px;
  text-decoration: none;
  font-size: 15px;
  font-weight: bold;
}

.nav-btn:hover{
  background-color: #c7c7c7;
}
</style>
