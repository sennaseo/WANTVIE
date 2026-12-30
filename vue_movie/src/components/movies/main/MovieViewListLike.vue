<template>
  <section class="container">
    <div class="playlist-container">
      <div class="header">
        <h2 class="main-title">평점 순 영화</h2>
        <button v-if="pages.length > 1 || showAll" class="more-button" @click="showAll = !showAll">
          {{ showAll ? '접기' : '더보기' }}
        </button>
      </div>

      <ListState :list="list" @retry="catalog.load(URL)" />
      <div class="chart-container">
        <button v-if="page > 0" class="nav-button prev" aria-label="이전" @click="page--">
          <span>❮</span>
        </button>

        <div class="chart-slider">
          <div class="chart-wrapper" :style="{ transform: `translateX(-${page * 100}%)` }">
            <div v-for="(sections, index) in pages" :key="index" class="chart-page" :inert="index !== page">
              <div class="chart-sections">
                <div v-for="section in sections" :key="section[0].id" class="chart-section">
                  <RouterLink
                    v-for="movie in section"
                    :key="movie.id"
                    class="chart-item"
                    :to="{ name: 'MovieDetail', params: { id: movie.id } }"
                  >
                    <span class="rank">{{ movie.rank }}</span>
                    <div class="thumbnail">
                      <img :src="movie.poster" alt="" loading="lazy" class="thumbnail-img">
                    </div>
                    <div class="song-info">
                      <h3>{{ movie.title }}</h3>
                      <p>{{ movie.release_date.slice(0, 4) }} • ⭐ {{ movie.vote_average }}</p>
                    </div>
                  </RouterLink>
                </div>
              </div>
            </div>
          </div>
        </div>

        <button v-if="page < pages.length - 1" class="nav-button next" aria-label="다음" @click="page++">
          <span>❯</span>
        </button>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'

import ListState from '@/components/ListState.vue'
import { useCatalogStore } from '@/stores/catalog'

const URL = 'top_rated_movies/'
const ROWS = 5

const catalog = useCatalogStore()
const list = catalog.load(URL)
const page = ref(0)
const showAll = ref(false)
const width = ref(window.innerWidth)

const chunk = (items, size) =>
  Array.from({ length: Math.ceil(items.length / size) }, (_, i) => items.slice(i * size, (i + 1) * size))

const columns = computed(() => {
  if (width.value >= 2400) return 4
  if (width.value >= 1200) return 3
  return width.value >= 768 ? 2 : 1
})
const pages = computed(() => {
  const sections = chunk(list.movies, ROWS)
  return showAll.value ? [sections] : chunk(sections, columns.value)
})
watch(pages, () => (page.value = Math.max(0, Math.min(page.value, pages.value.length - 1))))

const onResize = () => (width.value = window.innerWidth)
onMounted(() => window.addEventListener('resize', onResize))
onUnmounted(() => window.removeEventListener('resize', onResize))
</script>

<style scoped>
.container {
  background: #000;
  color: white;
  padding: 20px 0; /* 좌우 패딩 제거 */
  width: 100%;
}

.playlist-container {
  width: 100%;
  max-width: 100%;
  margin: 0 auto;
  padding: 0 40px 0 20px; /* 왼쪽 패딩은 고정, 오른쪽은 네비게이션 버튼 공간 확보 */
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
}

.header {
  padding-right: 20px; /* 헤더 오른쪽 여백 조정 */
}

.chart-container {
  position: relative;
  width: 100%;
  overflow: hidden;
}

.chart-slider {
  position: relative;
  overflow: hidden;
  margin-right: 40px; /* 오른쪽 네비게이션 버튼 공간 */
  margin-left: 0;
  width: auto; /* 자동 너비 설정 */
}

.chart-wrapper {
  display: flex;
  transition: transform 0.3s ease;
  width: 100%;
  transform-origin: left center; /* 변환 기준점을 왼쪽으로 설정 */
}

.chart-page {
  flex: 0 0 100%;
  width: 100%;
}

.chart-sections {
  display: grid;
  gap: 20px;
  width: 100%;
  min-width: 0;
  margin-left: 0; /* 왼쪽 마진 제거 */
}

/* 반응형 그리드 설정 - 최소 너비 지정 */
@media (max-width: 767px) {
  .chart-sections {
    grid-template-columns: repeat(1, minmax(300px, 1fr));
  }
  .playlist-container {
    padding: 0 40px 0 10px;
  }
}

@media (min-width: 768px) and (max-width: 1199px) {
  .chart-sections {
    grid-template-columns: repeat(2, minmax(300px, 1fr));
  }
}

@media (min-width: 1200px) and (max-width: 2399px) {
  .chart-sections {
    grid-template-columns: repeat(3, minmax(300px, 1fr));
  }
}

@media (min-width: 2400px) {
  .chart-sections {
    grid-template-columns: repeat(4, minmax(300px, 1fr));
  }
  .chart-slider {
    margin-right: 0;
  }
  .playlist-container {
    padding: 0 20px; /* 2400px 이상에서는 네비게이션 버튼이 없으므로 패딩 통일 */
  }
}

.chart-item {
  display: flex;
  align-items: center;
  padding: 12px;
  margin-bottom: 8px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.3s ease;
  height: 56px;
  gap: 12px;
  min-width: 0; /* 아이템 최소 너비 설정 */
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.nav-button {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  background: rgba(255, 255, 255, 0.1);
  border: none;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  color: white;
  cursor: pointer;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-button.prev {
  left: -20px;
}

.nav-button.next {
  right: 0;
}

.trend-indicator.up {
  color: #4ade80;
}

.trend-indicator.down {
  color: #f87171;
}

.trend-indicator.neutral {
  color: #9ca3af;
}

.song-info h3 {
  margin: 0;
  font-size: 14px;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.9);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  letter-spacing: -0.3px; /* 글자 간격 미세 조정 */
}

.song-info p {
  margin: 4px 0 0;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.6);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  letter-spacing: -0.2px; /* 글자 간격 미세 조정 */
}

/* 특수 문자 렌더링 개선을 위한 스타일 */
.trend-indicator {
  font-family: sans-serif; /* 특수 문자를 위한 폰트 지정 */
  line-height: 1;
}

.thumbnail {
  flex: 0 0 40px;
  height: 40px;
  width: 40px; /* 명시적 너비 지정 */
  border-radius: 4px;
  overflow: hidden;
  background: #2a2a2a; /* 이미지 로딩 전 배경색 */
  position: relative; /* 포지셔닝 컨텍스트 설정 */
}

.thumbnail-img {
  width: 100%;
  height: 100%;
  object-fit: cover; /* 이미지 비율 유지 */
  object-position: center; /* 이미지 중앙 정렬 */
  backface-visibility: hidden; /* 이미지 렌더링 품질 향상 */
  transform: translateZ(0); /* 하드웨어 가속 활성화 */
  background-color: #2a2a2a; /* 이미지 로딩 전 배경색 */
}

/* 이미지 로딩 중 스켈레톤 효과 */
@keyframes shimmer {
  0% {
    background-position: -468px 0;
  }
  100% {
    background-position: 468px 0;
  }
}

.thumbnail::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    to right,
    #2a2a2a 8%,
    #3a3a3a 18%,
    #2a2a2a 33%
  );
  background-size: 800px 100%;
  animation: shimmer 1.5s infinite linear;
  opacity: 0;
  transition: opacity 0.2s;
}

.thumbnail:not(:has(img[complete])) {
  background-color: #2a2a2a;
}

.thumbnail:not(:has(img[complete]))::before {
  opacity: 1;
}

/* 고해상도 디스플레이 대응 */
@media (-webkit-min-device-pixel-ratio: 2), (min-resolution: 192dpi) {
  .thumbnail-img {
    image-rendering: -webkit-optimize-contrast;
    image-rendering: crisp-edges;
  }
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.more-button {
  padding: 6px 16px;
  border: 1px solid #555;
  border-radius: 20px;
  background: none;
  color: #ddd;
  cursor: pointer;
}

.rank {
  flex: 0 0 24px;
  text-align: center;
}

.song-info {
  min-width: 0;
}

.nav-button.prev {
  left: 0;
}

@media (max-width: 767px) {
  .playlist-container {
    padding: 0 16px;
  }

  .header {
    padding-right: 0;
  }

  .chart-slider {
    margin-right: 0;
  }

  .chart-sections {
    grid-template-columns: minmax(0, 1fr);
  }

  .nav-button {
    background: rgba(0, 0, 0, 0.7);
  }
}
</style>
