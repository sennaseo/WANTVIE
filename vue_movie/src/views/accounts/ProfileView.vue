<template>
  <main class="profile-container">
    <p v-if="error" class="loading" role="alert">{{ error }}</p>
    <p v-else-if="!profile" class="loading">불러오는 중...</p>

    <template v-else>
      <div class="profile-header">
        <div class="header-content">
          <div class="profile-image">{{ profile.username[0] }}</div>
          <div class="profile-info">
            <h1>{{ profile.username }}</h1>
            <p class="follow-info">
              <button :aria-expanded="opened === 'followers'" @click="openPeople('followers')">팔로워 {{ profile.followers_count }}</button>
              |
              <button :aria-expanded="opened === 'followings'" @click="openPeople('followings')">팔로잉 {{ profile.followings_count }}</button>
            </p>
            <p v-if="opened" class="people">
              <RouterLink v-for="person in people" :key="person.id" :to="{ name: 'ProfileView', params: { id: person.id } }">
                {{ person.username }}
              </RouterLink>
              <span v-if="!people.length">아직 없습니다.</span>
            </p>
            <button v-if="!isOwn" :class="['follow-btn', { following: profile.is_following }]" @click="toggleFollow">
              {{ profile.is_following ? '팔로잉' : '팔로우' }}
            </button>
          </div>
        </div>
      </div>

      <div class="profile-layout">
        <nav v-if="isOwn" class="side-menu">
          <div class="slider" :class="{ liked: tab === 'liked' }"></div>
          <button :class="['menu-item', { active: tab === 'profile' }]" @click="tab = 'profile'">My Profile</button>
          <button :class="['menu-item', { active: tab === 'liked' }]" @click="tab = 'liked'">Liked List</button>
        </nav>

        <div class="main-content">
          <ProfileViewLiked v-if="isOwn && tab === 'liked'" />
          <template v-else>
            <section class="playlist-section">
              <h2>{{ isOwn ? '나의 플레이 리스트' : `${profile.username} 님의 플레이 리스트` }}</h2>
              <div class="playlist-grid" :class="{ single: !isOwn }">
                <PlaylistRows :playlists="playlists" empty="만든 플레이 리스트가 없습니다." />
                <button v-if="isOwn" class="add-playlist" @click="isCreating = true">
                  <span class="add-content">
                    <span class="plus">+</span>
                    <span class="text">플레이 리스트 만들기</span>
                  </span>
                </button>
              </div>
            </section>

            <section v-if="isOwn" class="review-section">
              <h2>리뷰</h2>
              <ProfileViewReview />
            </section>
          </template>
        </div>
      </div>
      <PlaylistForm v-if="isCreating" @close="isCreating = false" @saved="openPlaylist" />
    </template>
  </main>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { api, errorMessage } from '@/api/client'
import PlaylistForm from '@/components/accounts/PlaylistForm.vue'
import PlaylistRows from '@/components/accounts/PlaylistRows.vue'
import ProfileViewLiked from '@/components/accounts/ProfileViewLiked.vue'
import ProfileViewReview from '@/components/accounts/ProfileViewReview.vue'
import { useLogin } from '@/composables/useLogin'
import { useAccountStore } from '@/stores/account'

const route = useRoute()
const router = useRouter()
const account = useAccountStore()
const { requireLogin } = useLogin()

const profile = ref(null)
const playlists = ref([])
const error = ref('')
const tab = ref('profile')
const isCreating = ref(false)
const opened = ref(null)
const people = ref([])
const isOwn = computed(() => !!profile.value && account.user?.id === profile.value.id)

async function load(id) {
  profile.value = null
  error.value = ''
  tab.value = 'profile'
  opened.value = null
  try {
    const [user, list] = await Promise.all([api.get(`users/${id}/`), api.get(`users/${id}/playlists/`)])
    if (id !== route.params.id) return
    profile.value = user.data
    playlists.value = list.data
  } catch (failure) {
    if (id === route.params.id) error.value = errorMessage(failure, '프로필을 불러오지 못했습니다.')
  }
}

async function openPeople(kind) {
  if (opened.value === kind) return (opened.value = null)
  people.value = (await api.get(`${kind}/${profile.value.id}`)).data
  opened.value = kind
}

async function toggleFollow() {
  if (!requireLogin()) return
  profile.value = (await api.post(`follow/${profile.value.id}`)).data
  opened.value = null
}

const openPlaylist = ({ id }) => router.push({ name: 'PlaylistView', params: { id } })

watch(() => route.name === 'ProfileView' && route.params.id, (id) => id && load(id), { immediate: true })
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

.loading {
  margin: 0;
  padding: 120px 20px;
  color: #888;
  text-align: center;
}

.profile-image {
  display: grid;
  place-items: center;
  color: #22c55e;
  font-size: 44px;
}

.slider.liked {
  transform: translateY(48px);
}

.side-menu {
  align-self: flex-start;
}

.main-content {
  min-width: 0;
  padding-bottom: 60px;
}

.playlist-grid.single {
  grid-template-columns: 1fr;
}

.add-playlist {
  border: 0;
  font-size: 15px;
}

.follow-info button {
  padding: 4px;
  border: 0;
  background: none;
  color: inherit;
  font-size: inherit;
  cursor: pointer;
}

.follow-info button:hover {
  color: white;
}

.people {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px 16px;
  color: #ccc;
  font-size: 14px;
}

.people a:hover {
  color: #22c55e;
}

@media (max-width: 1000px) {
  .profile-container {
    padding: 0 20px;
  }
}

@media (max-width: 768px) {
  .profile-layout {
    flex-direction: column;
    gap: 24px;
  }

  .side-menu {
    display: flex;
    width: 100%;
  }

  .slider {
    width: 50%;
  }

  .slider.liked {
    transform: translateX(100%);
  }

  .playlist-grid {
    grid-template-columns: 1fr;
  }

  .add-playlist {
    min-height: 140px;
  }
}
</style>
