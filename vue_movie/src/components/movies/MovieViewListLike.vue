<template>
  <div class="container">
      <div class="playlist-container">
    <h2 class="main-title">인기 플레이 리스트</h2>
    
    <div class="playlist-list">
      <!-- 데이트 플레이리스트 -->
      <div class="playlist-item" @click="goToPlaylist('date')">
        <div class="playlist-thumbnail"></div>
        <div class="playlist-info">
          <h2>데이트 할 때 듣기 좋은 플레이 리스트</h2>
          <p>좋아요 5개</p>
        </div>
        <button class="more-btn">•••</button>
      </div>
 
      <!-- 우울할 때 플레이리스트 -->
      <div class="playlist-item" @click="goToPlaylist('sad')">
        <div class="playlist-thumbnail"></div>
        <div class="playlist-info">
          <h2>우울할 때 듣는 플레이 리스트</h2>
          <p>좋아요 5개</p>
        </div>
        <button class="more-btn">•••</button>
      </div>
 
      <!-- 가족이랑 보기 좋은 플레이리스트 -->
      <div class="playlist-item" @click="goToPlaylist('family')">
        <div class="playlist-thumbnail"></div>
        <div class="playlist-info">
          <h2>가족이랑 보기좋은 플레이 리스트</h2>
          <p>좋아요 5개</p>
        </div>
        <button class="more-btn">•••</button>
      </div>
 
      <!-- 썸녀가 좋아하는 플레이리스트 -->
      <div class="playlist-item" @click="goToPlaylist('crush')">
        <div class="playlist-thumbnail"></div>
        <div class="playlist-info">
          <h2>썸녀가 좋아하는 플레이 리스트</h2>
          <p>좋아요 5개</p>
        </div>
        <button class="more-btn">•••</button>
      </div>
    </div>
  </div>
  </div>

 </template>
 
 <script setup>
 import { useRouter } from 'vue-router'
 
 const router = useRouter()
 
 const goToPlaylist = (type) => {
  router.push(`/playlist/${type}`)
 }
 </script>
 
 <style scoped>
 .playlist-container {
  padding: 20px;
  max-width: 800px;
  margin: 0;
 }
 
 .main-title {
  font-size: 24px;
  margin-bottom: 20px;
 }
 
 .playlist-list {
  display: flex;
  flex-direction: column;
  gap: 5px;
 }
 
 .playlist-item {
  display: flex;
  align-items: center;
  padding: 5px;
  background: rgb(53, 53, 53);
  border-radius: 8px;
  cursor: pointer;
  transition: background-color 0.3s ease;
 }
 
 .playlist-item:hover {
  background-color: #f5f5f5;
 }
 
 .playlist-thumbnail {
  width: 100px;
  height: 100px;
  background-color: #1f1f1f;
  border-radius: 4px;
  margin-right: 20px;
 }
 
 .playlist-info {
  flex-grow: 1;
 }
 
 .playlist-info h2 {
  font-size: 18px;
  margin: 0 0 5px 0;
 }
 
 .playlist-info p {
  font-size: 14px;
  color: #666;
  margin: 0;
 }
 
 .more-btn {
  background: none;
  border: none;
  font-size: 20px;
  cursor: pointer;
  padding: 0 10px;
  color: #666;
 }
 
 .more-btn:hover {
  color: #333;
 }
 </style>