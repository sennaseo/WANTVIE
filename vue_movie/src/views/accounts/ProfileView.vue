<template>
  <div class="profile-container">
    <!-- 프로필 헤더 -->
    <div class="profile-header">
      <div class="profile-info">
        <h1 class="username">김싸피</h1>
        <div class="stats">
          <span>팔로워: 0 | 팔로잉: 0</span>
        </div>
        <div class="badge">프로그래머</div>
      </div>
      <button class="edit-profile">프로필 수정</button>
    </div>
 
    <div class="profile-layout">
      <!-- 사이드 네비게이션 -->
      <div class="side-nav">
        <div class="slider" :style="sliderStyle"></div>
        <button 
          :class="['nav-btn', { active: activeTab === 'profile' }]"
          @click="activeTab = 'profile'"
        >
          My Profile
        </button>
        <button 
          :class="['nav-btn', { active: activeTab === 'liked' }]"
          @click="activeTab = 'liked'"
        >
          Liked List
        </button>
      </div>
 
    <!-- 메인 콘텐츠 영역 -->
    <div class="main-content">
      <!-- My Profile 탭 -->
      <div v-if="activeTab === 'profile'">
        <h2>나의 플레이 리스트</h2>
        
        <!-- 플레이리스트 영역 -->
        <div class="playlists-container">
          <!-- 플레이리스트 목록 -->
          <div class="playlist-list">
            <div v-for="playlist in myPlaylists" 
                :key="playlist.id" 
                class="playlist-item"
            >
              <div class="playlist-thumbnail"></div>
              <div class="playlist-info">
                <h3>{{ playlist.title }}</h3>
                <p class="playlist-count">좋아요 {{ playlist.likes }}개</p>
              </div>
              <div class="playlist-date">{{ playlist.date }}</div>
              <button class="more-btn">⋮</button>
            </div>
          </div>

          <!-- 플레이리스트 만들기 버튼 -->
          <div class="create-playlist-box" @click="openCreatePlaylist">
            <div class="create-content">
              <div class="plus-icon">+</div>
              <span>플레이 리스트 만들기</span>
            </div>
          </div>
        </div>
 
        <!-- 댓글 섹션 -->
        <h2 class="reviews-title">내가 쓴 리뷰</h2>
        <ProfileViewReview />
      </div>
      <ProfileViewLiked 
      v-else-if="activeTab === 'liked'" 
      />

    </div>
    </div>
  </div>
 </template>
 
 <script setup>
 import ProfileViewLiked from '@/components/accounts/ProfileViewLiked.vue';
import ProfileViewReview from '@/components/accounts/ProfileViewReview.vue';
import { ref, computed } from 'vue'
 
 const activeTab = ref('profile')

 // 슬라이더 위치 계산
const sliderStyle = computed(() => ({
  transform: `translateY(${activeTab.value === 'profile' ? '0' : '48px'})`
}));
 
 const myPlaylists = ref([
  {
    id: 1,
    title: '30분 이내의 짧은 영화 플레이 리스트',
    likes: 5,
    date: '2024.05.06'
  },
  {
    id: 2,
    title: '쓸쓸 생각나는 플레이 리스트',
    likes: 5,
    date: '2024.05.06'
  },
  {
    id: 3,
    title: '맑고맑은 플레이 리스트',
    likes: 5,
    date: '2024.05.06'
  },
  {
    id: 4,
    title: '행복하고 자유로운 플레이 리스트',
    likes: 5,
    date: '2024.05.06'
  }
 ])
 
 const openCreatePlaylist = () => {
  // 플레이리스트 생성 모달 열기 로직
  console.log('Open create playlist modal')
 }


 </script>
 
 <style scoped>
 .profile-container{
  background-color: #0f0f0f;  /* 더 어두운 블랙 */
  color: white;
  padding: 0;
  min-height: 100vh;
 }

.playlists-container {
  display: grid;
  grid-template-columns: 3fr 1fr; /* 플레이리스트:만들기 버튼 = 3:1 비율 */
  gap: 20px;
  margin-bottom: 40px;
}

.create-playlist-box {
  background: #1a1a1a;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  height: 100%;
  min-height: 200px;
  transition: all 0.3s ease;
}

.create-playlist-box:hover {
  background: #333;
}

.create-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
  color: #666;
}

.create-playlist-box:hover .create-content {
  color: white;
}

.plus-icon {
  font-size: 48px;
  width: 60px;
  height: 60px;
  border: 2px solid;
  color: #888;
  border-color: #333;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.create-playlist-box:hover .plus-icon {
  border-color: white;
}

.create-content span {
  font-size: 16px;
  text-align: center;
}

.profile-header {
  display: flex;
  align-items: center;
  padding-bottom: 60px;
  background-color: #181818;
}

.profile-info{
  margin: 30px 30px 30px 200px;
}

.username {
  font-size: 28px;
  margin-bottom: 10px;
}

.stats {
  color: #888;
  font-size: 14px;
  margin-bottom: 8px;
}

.badge {
  display: inline-block;
  background: #222;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 12px;
  color: #888;
}

.edit-profile {
  background: none;
  border: none;
  color: #666;
  cursor: pointer;
}

.profile-layout {
  display: flex;
  gap: 40px;
}

.side-nav {
  width: 180px;
  height: 100vh;
  display: flex;
  flex-direction: column;
  gap: 20px;
  background-color: #1a1a1a;
  align-items: center;
  font-weight: bold;
  padding: 0;
  position: relative; /* 슬라이더를 위한 position 설정 */
}

.slider {
  position: absolute;
  top: 0; /* 패딩만큼 조정 */
  left: 0;
  width: 100%;
  height: 50px; /* 버튼 높이와 동일하게 */
  background-color: #0f0f0f;
  transition: transform 0.3s ease;
  z-index: 0;
}

/* 슬라이더 배경 */
.side-nav::before {
  content: '';
  position: absolute;
  width: 100%;
  height: 40px; /* 버튼 높이에 맞춤 */
  transition: transform 0.3s ease;
  z-index: 0;
  /* active 상태에 따라 위치 이동 */
  transform: translateY(var(--slider-position, 0));
}

/* profile이 active일 때 */
.nav-btn[data-tab="profile"].active ~ .side-nav::before {
  --slider-position: 0;
}

/* liked가 active일 때 */
.nav-btn[data-tab="liked"].active ~ .side-nav::before {
  --slider-position: 40px; /* 버튼 높이만큼 이동 */
}

.nav-btn {
  width: 100%;
  background: none;
  border: none;
  font-size: 15px;
  color: #888;
  padding: 8px 0;
  text-align: left;
  cursor: pointer;
  position: relative; /* z-index를 위한 position 설정 */
  z-index: 1; /* 슬라이더 위에 표시되도록 */
  transition: color 0.3s ease;
}

.nav-btn.active {
  color: white;
}

/* 호버 효과 */
.nav-btn:hover:not(.active) {
  color: #fff;
}

.main-content {
  flex: 1;
}

h2 {
  font-size: 20px;
  margin-bottom: 20px;
}

.playlist-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}


/* 플레이리스트 아이템 스타일 수정 */
.playlist-item {
  background: #1a1a1a;  /* 더 어두운 배경 */
  padding: 15px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  gap: 15px;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.playlist-item:hover {
  background: #222;
}

.playlist-thumbnail {
  width: 50px;
  height: 50px;
  background: #333;
  border-radius: 4px;
}

.playlist-info {
  flex: 1;
}

.playlist-info h3 {
  font-size: 15px;
  color: #fff;
  margin-bottom: 4px;
}

.playlist-count {
  font-size: 13px;
  color: #888;
}

.playlist-date {
  color: #888;
  font-size: 13px;
  margin-left: auto;
  margin-right: 15px;
}

.more-btn {
  background: none;
  border: none;
  color: #666;
  font-size: 20px;
  cursor: pointer;
}

/* 리뷰 섹션 */
.reviews-title {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 0;
  color: #fff;
  position: sticky;
  top: 0;
  padding: 0;
  z-index: 1;
}
.reviews-section {
  margin-top: 10px;
  border-top: 1px solid #222;
  padding-top: 40px;
}
.reviews-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.review-item {
  background: #1a1a1a;
  padding: 20px;
  border-radius: 4px;
  margin-bottom: 15px;
}

.review-content {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.review-thumbnail {
  width: 100px;
  height: 100px;
  background: #333;
  border-radius: 4px;
  margin-bottom: 10px;
}

.review-text {
  font-size: 15px;
  color: white;
  margin: 15px 0;
}

.review-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.review-date {
  color: #888;
  font-size: 13px;
}

/* 버튼 스타일 */
.more-btn {
  color: #888;
  font-size: 20px;
  padding: 0 10px;
}

.view-btn {
  background: #1a1a1a;
  border: 1px solid #333;
  color: #888;
  padding: 6px 16px;
  border-radius: 20px;
  font-size: 13px;
  cursor: pointer;
}

 .content-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
 }
 
 .create-playlist-btn {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #666;
  cursor: pointer;
  font-size: 14px;
 }
 
 .create-playlist-btn:hover {
  color: white;
 }
 
 .create-playlist-btn:hover .plus-icon {
  border-color: white;
 }

 .liked-list h2 {
  margin-bottom: 30px;
  font-size: 24px;
}


 </style>