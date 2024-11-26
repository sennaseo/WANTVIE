<template>
  <div v-if="loading" class="profile-container">
    <div class="loading">Loading...</div>
  </div>
  
  <div v-else class="profile-container">
    <div class="profile-header">
      <div class="header-content">
        <div class="profile-image"></div>
        <div class="profile-info">
          <h1>{{ profileData?.username || '사용자' }}</h1>
          <!-- 본인 프로필이 아닐 때만 팔로워/팔로잉 정보와 토글 버튼 표시 -->
          <p class="follow-info">
            팔로워: {{ followData.followersCount }} | 팔로잉: {{ followData.followingsCount }}
          </p>
          <template v-if="!isOwnProfile">
            <button
              v-if="store.isLogin"
              @click="handleFollowToggle"
              :class="['follow-btn', { 'following': followData.isFollowing }]"
            >
              {{ followData.isFollowing ? '팔로잉' : '팔로우' }}
            </button>
          </template>
          <button 
            v-if="isOwnProfile"
            class="edit-btn"
          >
            프로필 수정 ✎
          </button>
        </div>
      </div>
    </div>

    <div class="profile-layout">
      <nav class="side-menu">
        <div class="slider" :style="sliderStyle"></div>
        <button 
          :class="['menu-item', { active: activeTab === 'profile' }]" 
          @click="activeTab = 'profile'"
        >
          My Profile
        </button>
        <button 
          :class="['menu-item', { active: activeTab === 'liked' }]" 
          @click="activeTab = 'liked'"
        >
          Liked List
        </button>
      </nav>

      <main class="main-content">
        <template v-if="activeTab === 'profile'">
          <section class="playlist-section">
            <h2 v-if="!isOwnProfile">{{profileData?.username}} 님의 플레이 리스트</h2>
            <h2 v-else> 나의 플레이 리스트</h2>
            
            <div class="playlist-grid">
              <div class="playlist-list">
                <div 
                  v-for="playlist in playlists" 
                  :key="playlist.id" 
                  class="playlist-item"
                >
                  <div class="thumbnail"></div>
                  <div class="info">
                    <h3>{{ playlist.title }}</h3>
                    <p>좋아요 {{ playlist.likes }}개</p>
                  </div>
                  <span class="date">{{ playlist.date }}</span>
                </div>
              </div>

              <div v-if="isOwnProfile" class="add-playlist">
                <div class="add-content">
                  <span class="plus">+</span>
                  <span class="text">플레이 리스트 만들기</span>
                </div>
              </div>
            </div>
          </section>

          <section class="review-section">
            <h2 v-if="isOwnProfile">리뷰</h2>
            <ProfileViewReview v-if="isOwnProfile" />
          </section>
        </template>
        <ProfileViewLiked v-else />
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAccountStore } from '@/stores/account';
import ProfileViewLiked from '@/components/accounts/ProfileViewLiked.vue';
import ProfileViewReview from '@/components/accounts/ProfileViewReview.vue';

const router = useRouter();
const route = useRoute();
const store = useAccountStore();
const activeTab = ref('profile');
const loading = ref(true);
const profileData = ref(null);

const playlists = ref([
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
]);

// route.params.id가 없을 경우 currentUser.id를 사용
const currentProfileId = computed(() => {
  return route.params.id || store.currentUser?.id?.toString();
});

// 본인 프로필 여부 확인
const isOwnProfile = computed(() => {
  if (!store.currentUser || !currentProfileId.value) return false;
  return String(store.currentUser.id) === String(currentProfileId.value);
});

const followData = computed(() => store.followData);

const sliderStyle = computed(() => ({
  transform: `translateY(${activeTab.value === 'profile' ? '0' : '48px'})`
}));

// 프로필 데이터 로드
const loadProfileData = async () => {
  if (!currentProfileId.value) {
    loading.value = false;
    return;
  }

  loading.value = true;
  try {
    // 프로필 정보 로드
    const data = await store.getProfileInfo(currentProfileId.value);
    profileData.value = data;
    
    // 팔로워/팔로잉 정보 업데이트
    const [followersData, followingsData] = await Promise.all([
      store.getFollowers(currentProfileId.value),
      store.getFollowings(currentProfileId.value)
    ]);
    
    store.followData = {
      followersCount: followersData.length,
      followingsCount: followingsData.length,
      isFollowing: store.isLogin && followersData.some(user => 
        String(user.id) === String(store.currentUser?.id)
      )
    };
  } catch (error) {
    console.error('프로필 데이터 로드 실패:', error);
  } finally {
    loading.value = false;
  }
};

// 팔로우/언팔로우 토글 핸들러
const handleFollowToggle = async () => {
  if (!route.params.id) return;
  
  try {
    await store.toggleFollow(route.params.id);
    // 팔로우 토글 후 프로필 데이터 새로고침
    await loadProfileData();
  } catch (error) {
    console.error('팔로우 토글 실패:', error);
  }
};

// 컴포넌트 마운트 시 초기화
onMounted(async () => {
  if (store.isLogin && !store.currentUser) {
    await store.fetchCurrentUser();
  }
  await loadProfileData();
});

// 프로필 ID가 변경될 때마다 데이터 다시 로드
watch(currentProfileId, (newId) => {
  if (newId) {
    loadProfileData();
  }
});

</script>

<style scoped>
.profile-container {
  background: #0f0f0f;
  min-height: 100vh;
  color: white;
  padding: 0 20vh;
}

.profile-header {
  background: #131313;
  padding: 40px 0;
  margin-bottom: 40px;
}

.header-content {
  position: relative;
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.profile-image {
  width: 120px;
  height: 120px;
  background: #2a2a2a;
  border-radius: 60px;
  margin-bottom: 20px;
}

.profile-info {
  text-align: center;
}

.profile-info h1 {
  font-size: 28px;
  margin-bottom: 8px;
}

.follow-info {
  color: #888;
  font-size: 14px;
  margin-bottom: 8px;
}

.badge {
  background: #222;
  color: #888;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 12px;
}

.edit-btn {
  position: absolute;
  top: 0;
  right: 20px;
  background: none;
  border: none;
  color: #666;
  cursor: pointer;
  font-size: 14px;
}

.profile-layout {
  display: flex;
  gap: 40px;
}

.side-menu {
  width: 180px;
  background: #1a1a1a;
  border-radius: 8px;
  overflow: hidden;
  position: relative;
}

.slider {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 48px;
  background: #2a2a2a;
  transition: transform 0.3s ease;
  z-index: 0;
}

.menu-item {
  width: 100%;
  height: 48px;
  border: none;
  background: none;
  color: #888;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  position: relative;
  z-index: 1;
}

.menu-item.active {
  color: white;
}

.main-content {
  flex: 1;
}

h2 {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 20px;
}

.playlist-grid {
  display: grid;
  grid-template-columns: 3fr 1fr;
  gap: 20px;
  margin-bottom: 40px;
}

.playlist-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.playlist-item {
  display: flex;
  align-items: center;
  background: #1a1a1a;
  padding: 15px;
  border-radius: 8px;
}

.thumbnail {
  width: 50px;
  height: 50px;
  background: #2a2a2a;
  border-radius: 4px;
  margin-right: 15px;
}

.info {
  flex: 1;
}

.info h3 {
  font-size: 15px;
  margin-bottom: 4px;
}

.info p {
  color: #888;
  font-size: 13px;
}

.date {
  color: #888;
  font-size: 13px;
}

.add-playlist {
  background: #1a1a1a;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  min-height: 200px;
}

.add-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
  color: #666;
}

.plus {
  width: 60px;
  height: 60px;
  border: 2px solid #333;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
}

.add-playlist:hover {
  background: #222;
}

.add-playlist:hover .plus {
  border-color: #666;
  color: white;
}

.follow-btn {
  padding: 8px 24px;
  border-radius: 20px;
  border: 1px solid #666;
  background: transparent;
  color: white;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 14px;
  margin-top: 12px;
}

.follow-btn:hover {
  background: #333;
}

.follow-btn.following {
  background: #666;
  border-color: transparent;
}

.follow-btn.following:hover {
  background: #ff4444;
  border-color: #ff4444;
}
</style>