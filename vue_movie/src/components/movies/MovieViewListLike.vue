<template>
  <div class="container">
    <div class="playlist-container">
      <div class="header">
        <h2 class="main-title">인기곡</h2>
        <div class="header-buttons">
          <button class="more-button">더보기</button>
        </div>
      </div>

      <div class="chart-container">
        <button 
          class="nav-button prev" 
          @click="handlePrev" 
          v-show="currentPage > 0 && !showAllSections"
        >
          <span>❮</span>
        </button>
        
        <div class="chart-slider" ref="sliderRef">
          <div 
            class="chart-wrapper"
            :class="{ 'show-all': showAllSections }"
            :style="showAllSections ? {} : { transform: `translateX(-${currentPage * 100}%)` }"
          >
            <template v-for="(page, pageIndex) in paginatedSections" :key="pageIndex">
              <div class="chart-page">
                <div class="chart-sections">
                  <div 
                    v-for="section in page" 
                    :key="section.id"
                    class="chart-section"
                  >
                    <div 
                      v-for="item in section.items" 
                      :key="item.rank" 
                      class="chart-item"
                      @click="goToPlaylist(item.type)"
                    >
                      <span class="rank" :class="{ 'up': item.trending === 'up', 'down': item.trending === 'down' }">
                        {{ item.rank }}
                      </span>
                      <div class="thumbnail">
                        <img 
                          :src="item.image" 
                          :alt="item.title"
                          @error="handleImageError"
                          loading="lazy"
                          class="thumbnail-img"
                        >
                      </div>
                      <div class="song-info">
                        <h3>{{ item.title }}</h3>
                        <p>{{ item.artist }}</p>
                      </div>
                      <div class="trend-indicator" :class="item.trending">
                        {{ getTrendIcon(item.trending) }}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </template>
          </div>
        </div>

        <button 
          class="nav-button next" 
          @click="handleNext" 
          v-show="currentPage < totalPages - 1 && !showAllSections"
        >
          <span>❯</span>
        </button>
      </div>
    </div>
  </div>
</template>


<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const currentPage = ref(0)
const sliderRef = ref(null)

const getInitialScreenSize = () => {
  if (typeof window === 'undefined') return 1200
  return window.innerWidth
}

const screenWidth = ref(getInitialScreenSize())

const showAllSections = computed(() => {
  return screenWidth.value >= 2400
})

// 페이지당 섹션 수 결정
const sectionsPerPage = computed(() => {
  if (screenWidth.value >= 2400) return 4
  if (screenWidth.value >= 1200) return 3
  if (screenWidth.value >= 768) return 2
  return 1
})

const chartSections = [
  {
    id: 1,
    items: [
      { rank: 1, title: "Si Antes Te Hubiera Conocido", artist: "KAROL G", trending: "up", type: "pop", image: "@/assets/cat.png" },
      { rank: 2, title: "Hoy", artist: "Valentino Merlo 맺 The La Planta", trending: "down", type: "pop", image: "@/assets/cat.png" },
      { rank: 3, title: "Pa´ Que Te Acuerdes | CROSSOVER #8", artist: "Big One, Tiago PZK", trending: "neutral", type: "pop", image: "@/assets/cat.png" },
      { rank: 4, title: "Perdonarte, ¿Para Qué?", artist: "Los Angeles Azules", trending: "neutral", type: "pop", image: "@/assets/cat.png" },
      { rank: 5, title: "SINVERGÜENZA - con Angela Torres", artist: "Emanero, Karina", trending: "up", type: "pop", image: "@/assets/cat.png" }
    ]
  },
  {
    id: 2,
    items: [
      { rank: 6, title: "Cuando Te Vi | CROSSOVER #5", artist: "Big One, Maria Becer", trending: "down", type: "pop", image: "@/assets/cat.png" },
      { rank: 7, title: "Alegria", artist: "Tiago PZK, Anitta 맺 Emilia", trending: "up", type: "pop", image: "@/assets/cat.png" },
      { rank: 8, title: "Despójate Vol.2", artist: "Callejero Fino, Hernan y La", trending: "up", type: "pop", image: "@/assets/cat.png" },
      { rank: 9, title: "No Podrás (En Vivo)", artist: "Eugenia Quevedo", trending: "up", type: "pop", image: "@/assets/cat.png" },
      { rank: 10, title: "Si Un Día Estás Sola | CROSSOVER #7", artist: "Big One, Emanero 맺 V", trending: "neutral", type: "pop", image: "@/assets/cat0.png" }
    ]
  },
  {
    id: 3,
    items: [
      { rank: 11, title: "Mil Preguntas", artist: "Q'Lokura 맺 Luck Ra", trending: "up", type: "pop", image: "@/assets/cat.png" },
      { rank: 12, title: "Nueva Era", artist: "DUK! 맺 Myke Towers", trending: "down", type: "pop", image: "@/assets/cat.png" },
      { rank: 13, title: "Un Finde | CROSSOVER #2", artist: "Big One, FMK, Ke Personajes", trending: "up", type: "pop", image: "@/assets/cat.png" },
      { rank: 14, title: "Mentiras | CROSSOVER #4", artist: "Big One, Ulises Bueno", trending: "neutral", type: "pop", image: "@/assets/cat.png" },
      { rank: 15, title: "Que Me Falte Todo", artist: "Luck Ra, Abel Pintos", trending: "down", type: "pop", image: "@/assets/cat.png" }
    ]
  },
  {
    id: 4,
    items: [
      { rank: 16, title: "Buscando Amor | CROSSOVER #6", artist: "Big One, Pablo Lescano", trending: "up", type: "pop", image: "@/assets/cat.png" },
      { rank: 17, title: "En La Intimidad | CROSSOVER #3", artist: "Big One, Rusherking", trending: "neutral", type: "pop", image: "@/assets/cat.png" },
      { rank: 18, title: "Lo Que Hay Que Hay", artist: "La Kelly 맺 DJ Tao", trending: "down", type: "pop", image: "@/assets/cat.png" },
      { rank: 19, title: "Dale Que Ya Fue", artist: "La Kelly", trending: "up", type: "pop", image: "@/assets/cat9.png" },
      { rank: 20, title: "M.A. | Remix", artist: "BM, Callejero Fino", trending: "neutral", type: "pop", image: "@/assets/cat.png" }
    ]
  }
]


// 페이지네이션된 섹션 데이터 수정

const paginatedSections = computed(() => {
  if (showAllSections.value) return [chartSections]
  
  const pages = []
  const itemsPerPage = sectionsPerPage.value
  
  for (let i = 0; i < chartSections.length; i += itemsPerPage) {
    const page = chartSections.slice(i, Math.min(i + itemsPerPage, chartSections.length))
    pages.push(page)
  }
  
  return pages
})

// 총 페이지 수
const totalPages = computed(() => paginatedSections.value.length)

const handleResize = () => {
  const newWidth = window.innerWidth
  if (newWidth !== screenWidth.value) {
    screenWidth.value = newWidth
    if (currentPage.value >= totalPages.value) {
      currentPage.value = Math.max(0, totalPages.value - 1)
    }
  }
}


onMounted(() => {
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})

const handleNext = () => {
  if (currentPage.value < totalPages.value - 1) {
    currentPage.value++
  }
}

const handlePrev = () => {
  if (currentPage.value > 0) {
    currentPage.value--
  }
}

const getTrendIcon = (trend) => {
  switch(trend) {
    case 'up':
      return '▲'
    case 'down':
      return '▼'
    default:
      return '•'
  }
}

const goToPlaylist = (type) => {
  router.push(`/playlist/${type}`)
}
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
</style>