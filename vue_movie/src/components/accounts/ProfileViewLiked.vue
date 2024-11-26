<template>
  <h2>좋아요 한 플레이 리스트</h2>
  <div class="playlists-container">
    <div v-if="isLoading" class="loading">
      로딩 중...
    </div>
    <div v-else-if="error" class="error">
      {{ error }}
    </div>
    <div v-else-if="likedPlaylists.length === 0" class="empty">
      좋아요한 플레이리스트가 없습니다.
    </div>
    <div v-else class="playlist-list">
      <div v-for="playlist in likedPlaylists" 
          :key="playlist.id" 
          class="playlist-item"
          @click="navigateToPlaylist(playlist.id)"
      >
        <div class="playlist-thumbnail"></div>
        <div class="playlist-info">
          <h3>{{ playlist.title }}</h3>
          <p class="playlist-count">좋아요 {{ playlist.like_count }}개</p>
        </div>
        <div class="playlist-date">{{ formatDate(playlist.created_at) }}</div>
        <button 
          class="more-btn"
          @click.stop="handleMoreClick(playlist)"
        >⋮</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useMovieStore } from '@/stores/movie';
import { useRouter } from 'vue-router';

const movieStore = useMovieStore();
const router = useRouter();
const likedPlaylists = ref([]);
const isLoading = ref(false);
const error = ref(null);

// 날짜 포맷팅 함수
const formatDate = (dateString) => {
  const date = new Date(dateString);
  return date.toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  });
};

// 플레이리스트 상세 페이지로 이동
const navigateToPlaylist = (playlistId) => {
  router.push(`/playlists/${playlistId}`);
};

// 더보기 버튼 클릭 핸들러
const handleMoreClick = (playlist) => {
  console.log('More options for playlist:', playlist.title);
};

// 좋아요한 플레이리스트 데이터 가져오기
const fetchLikedPlaylists = async () => {
  isLoading.value = true;
  error.value = null;
  
  try {
    const response = await fetch(
      `${movieStore.API_URL}/api/v1/playlists/liked/`,
      {
        headers: {
          'Authorization': `Token ${localStorage.getItem('token')}`
        }
      }
    );
    
    if (!response.ok) {
      throw new Error('데이터를 불러오는데 실패했습니다.');
    }
    
    const data = await response.json();
    likedPlaylists.value = data.playlists;
  } catch (err) {
    console.error('Failed to fetch liked playlists:', err);
    error.value = err.message;
  } finally {
    isLoading.value = false;
  }
};

onMounted(() => {
  fetchLikedPlaylists();
});
</script>

<style scoped>
.loading,
.error,
.empty {
  text-align: center;
  padding: 20px;
  color: #888;
}

.error {
  color: #ff4444;
}

.playlist-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.playlist-item {
  background: #1a1a1a;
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
  overflow: hidden;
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
  padding: 4px 8px;
  transition: color 0.3s ease;
}

.more-btn:hover {
  color: #fff;
}
</style>