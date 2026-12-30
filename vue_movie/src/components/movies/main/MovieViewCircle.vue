<template>
  <div class="slider-container">
    <TransitionGroup name="carousel">
      <div v-for="(item, index) in visibleSlides" :key="item.id" :class="['slide', `slide-${index + 1}`]">
        <MovieViewCircleItem v-if="index === CENTER" />
        <div
          class="circular-slide"
          role="button"
          :tabindex="index === CENTER ? 0 : -1"
          :aria-label="`${item.title} 보기`"
          @click="select(item, index)"
          @keydown.enter="select(item, index)"
        >
          <img v-if="item.poster" :src="item.poster" alt="">
          <div class="wave-overlay"></div>
          <div class="content">
            <div class="date">{{ item.subtitle }}</div>
            <h2 class="title">{{ item.title }}</h2>
            <p class="description">{{ item.description }}</p>
            <p v-if="item.count" class="movie-count">{{ item.count }}편의 영화</p>
          </div>
        </div>
      </div>
    </TransitionGroup>
  </div>
  <div class="controls">
    <button class="control-btn arrow" aria-label="이전" @click="move(-1)">⟵</button>
    <button class="control-btn" @click="move(-1)">PREV</button>
    <p class="control-text">Scroll to see more</p>
    <button class="control-btn" @click="move(1)">NEXT</button>
    <button class="control-btn arrow" aria-label="다음" @click="move(1)">⟶</button>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'

import { useLogin } from '@/composables/useLogin'
import { useAccountStore } from '@/stores/account'
import { useCatalogStore, WEATHERS } from '@/stores/catalog'
import MovieViewCircleItem from './MovieViewCircleItem.vue'

const CENTER = 2

const router = useRouter()
const account = useAccountStore()
const catalog = useCatalogStore()
const { requireLogin } = useLogin()

const weather = catalog.load('daily_weather_movies/')
const newMovies = catalog.load('new_movies/')
const actor = catalog.load('random_actor_movies/')
const genre = catalog.load('random_genre_movies/')
const recommend = ref(null)

watch(
  () => account.isLogin,
  (isLogin) => (recommend.value = isLogin ? catalog.load('recommend/', { force: true }) : null),
  { immediate: true },
)

const toSlide = (list) => ({ poster: list?.movies[0]?.poster, count: list?.movies.length })

const slides = computed(() => [
  {
    id: 'recommend',
    title: '맞춤 추천 플레이리스트',
    subtitle: account.isLogin
      ? `${recommend.value?.data?.playlist_creator ?? 'WANTVIE'}의 추천`
      : '로그인이 필요한 서비스입니다',
    description: account.isLogin
      ? recommend.value?.data?.playlist_title ?? '추천 플레이리스트'
      : '로그인 후 맞춤 추천을 확인하세요',
    ...toSlide(recommend.value),
  },
  {
    id: 'weather',
    title: '날씨별 추천',
    subtitle: weather.data
      ? `현재 날씨: ${WEATHERS[weather.data.weather.condition]} ${weather.data.weather.temperature}`
      : '현재 날씨 확인 중',
    description: weather.data?.message ?? '오늘 날씨에 어울리는 영화',
    ...toSlide(weather),
  },
  {
    id: 'new',
    title: '신작 영화',
    subtitle: '최신 개봉작',
    description: '최근 개봉한 영화를 만나보세요',
    ...toSlide(newMovies),
  },
  {
    id: 'actor',
    title: '배우 특집',
    subtitle: actor.data?.actor.name ?? '배우 특집',
    description: '배우의 다양한 출연작을 만나보세요',
    ...toSlide(actor),
  },
  {
    id: 'genre',
    title: '장르별 추천',
    subtitle: genre.data ? `${genre.data.genre.name} 장르` : '장르 특선',
    description: '선택된 장르의 인기 영화들',
    ...toSlide(genre),
  },
])

const currentIndex = ref(0)
const visibleSlides = computed(() =>
  slides.value.map((_, i) => slides.value[(currentIndex.value + i) % slides.value.length]),
)

function move(step) {
  const { length } = slides.value
  currentIndex.value = (currentIndex.value + step + length) % length
}

// 옆 원은 가운데로 옮기고, 가운데 원은 해당 목록으로 이동한다.
function select(item, index) {
  if (index !== CENTER) return move(index - CENTER)
  if (item.id === 'recommend') {
    const id = recommend.value?.data?.playlist_id
    if (requireLogin() && id) router.push({ name: 'PlaylistView', params: { id } })
    return
  }
  document
    .getElementById(`section-${item.id}`)
    ?.scrollIntoView({ behavior: 'smooth', block: 'center', inline: 'center' })
}
</script>

<style scoped>
/* 기존 스타일 유지 */
.slider-container {
  position: relative;
  width: 100%;
  height: 70vh;
  display: flex;
  justify-content: center;
  align-items: center;
  margin-top: 50px;
}

.slide {
  position: absolute;
  width: min(80vh, 50vw); /* 뷰포트 높이의 80% 또는 너비의 50% 중 작은 값 */
  height: min(80vh, 50vw);
  transition: all 1.2s cubic-bezier(0.4, 0, 0.2, 1);
}

.circular-slide {
  position: relative;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  overflow: hidden;
  background-color: #0e0e0e;;
}

.circular-slide img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  transition: all 1.2s cubic-bezier(0.4, 0, 0.2, 1);
  transform-origin: center center;
}

.wave-overlay {
  position: absolute;
  top: -10px;
  left: -10px;
  right: -10px;
  bottom: -10px;
  border: 1px solid rgba(255, 107, 0, 0.2);
  border-radius: 50%;
}

.wave-overlay::before {
  content: '';
  position: absolute;
  top: -10px;
  left: -10px;
  right: -10px;
  bottom: -10px;
  border: 1px solid rgba(255, 107, 0, 0.1);
  border-radius: 50%;
}

.content {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  color: white;
  width: 80%;
  opacity: 0;
  transition: all 0.8s ease;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.date { font-size: 14px; margin-bottom: 10px; }
.title { font-size: 36px; font-weight: bold; margin-bottom: 10px; }
.description { font-size: 14px; margin-bottom: 20px; }

/* 슬라이드 위치 - 5개 기준 */
.slide-1 {
  transform: translateX(-200%) translateY(40%) scale(0.8) rotate(-45deg);
  opacity: 0.3;
  z-index: 1;
}
.slide-2 {
  transform: translateX(-100%) translateY(20%) scale(0.8) rotate(-25deg);
  opacity: 0.6;
  z-index: 2;
}
.slide-3 {
  transform: translateX(0) scale(1) rotate(0deg);
  opacity: 1;
  z-index: 3;
}
.slide-4 {
  transform: translateX(100%) translateY(20%) scale(0.8) rotate(25deg);
  opacity: 0.6;
  z-index: 2;
}
.slide-5 {
  transform: translateX(200%) translateY(40%) scale(0.8) rotate(45deg);
  opacity: 0.3;
  z-index: 1;
}

.slide-1 .content {
  opacity: 0;
  transform: translate(-50%, -30%); /* 약간 위로 이동된 상태 */
}
.slide-2 .content {
  opacity: 0;
  transform: translate(-50%, -40%);
}
.slide-3 .content {
  opacity: 1; /* 중앙에서만 완전히 보이게 */
  transform: translate(-50%, -50%);
}
.slide-4 .content {
  opacity: 0;
  transform: translate(-50%, -40%);
}
.slide-5 .content {
  opacity: 0;
  transform: translate(-50%, -30%);
}

.slide-1 .circular-slide img {
  transform: rotate(-45deg) scale(1.2);  /* 회전각 증가, 확대 */
}
.slide-2 .circular-slide img {
  transform: rotate(-25deg) scale(1.15); /* 약간 작은 회전, 확대 */
}
.slide-3 .circular-slide img {
  transform: rotate(0deg) scale(1.3);   /* 중앙 이미지 크게 확대 */
}
.slide-4 .circular-slide img {
  transform: rotate(25deg) scale(1.15);
}
.slide-5 .circular-slide img {
  transform: rotate(45deg) scale(1.2);
}

/* 트랜지션 */
.carousel-move {
  transition: all 1.2s cubic-bezier(0.4, 0, 0.2, 1);
}

.carousel-enter-active,
.carousel-leave-active {
  transition: none !important;
  opacity: 0 !important;
  visibility: hidden !important;
}

.carousel-enter-from{
  opacity: 0;
  visibility: hidden;
  transform: translateX(200%) scale(0.6) rotate(60deg);
}
.carousel-leave-to {
  opacity: 0;
  visibility: hidden;
  transform: translateX(-200%) scale(0.6) rotate(-60deg);
}

/* 양 끝 슬라이드가 이동할 때 숨김 처리 */
.carousel-move.slide-1,
.carousel-move.slide-5 {
  transition: none !important;
  opacity: 0 !important;
  visibility: hidden !important;
}
/* 1번과 4번이 서로 교차할 때 보이지 않도록 처리 */
.carousel-move.slide-1,
.carousel-move.slide-5 {
  transition: none !important;
  opacity: 0 !important;
  visibility: hidden !important;
}

/* 이미지 역동적인 이동을 위한 처리 */
.carousel-enter-from .circular-slide img {
  transform: rotate(-60deg) scale(1.4);
}

.carousel-leave-to .circular-slide img {
  transform: rotate(60deg) scale(1.4);
}

/* 슬라이드 이동 중의 이미지 효과 */
.carousel-move .circular-slide img {
  transition: all 0.8s cubic-bezier(0.2, 0.8, 0.2, 1); /* 다른 타이밍 함수 사용 */
}

/* content 트랜지션 효과 추가 */
.date { 
  transform: translateY(20px);
  transition: all 0.6s ease 0.3s;
  margin-top: 10px; 
}

.title {
  transform: translateY(20px);
  transition: all 0.6s ease 0.4s;
  margin-top: 10px; 
}

.description {
  transform: translateY(20px);
  transition: all 0.6s ease 0.5s;
  margin-top: 10px; 
}

/* 중앙 슬라이드의 컨텐츠 요소들 애니메이션 */
.slide-3 .content .date,
.slide-3 .content .title,
.slide-3 .content .description,
.slide-3 .content .price,
.slide-3 .content .buy-btn {
  transform: translateY(0);
  opacity: 1;
}

/* 트랜지션 중인 요소들의 컨텐츠 숨김 */
.carousel-enter-active .content,
.carousel-leave-active .content {
  opacity: 0;
  transition: none;
}

.carousel-move .content {
  transition: all 0.8s cubic-bezier(0.4, 0, 0.2, 1);
}

.controls {
  position: absolute;
  bottom: 10px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 100px;
}

.control-btn {
  background: none;
  border: none;
  color: #333;
  cursor: pointer;
  font-size: 14px;
  font-weight: bold;
  color: white;
}

.control-text{
  text-align: center;
  font-size: smaller;
  font-weight: 100;
  color: #c0c0c0;
}
/* 이미지 관련 스타일 수정 */
.circular-slide img {
  width: 100%;
  height: 100%;
  object-fit: cover; /* cover로 변경하여 포스터가 원을 꽉 채우도록 */
  transition: all 1.2s cubic-bezier(0.4, 0, 0.2, 1);
  transform-origin: center center;
}

/* 콘텐츠 오버레이 스타일 강화 */
.circular-slide::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5); /* 어두운 오버레이 추가 */
  border-radius: 50%;
  pointer-events: none;
}

.movie-count {
  margin-top: 8px;
  font-size: 14px;
  color: #ffd700;
  text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.5);
}

.content {
  z-index: 1; /* 오버레이 위에 표시 */
}

.title, .description, .date {
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
}

/* 에러 메세지를 위한 스타일 */
.error-message {
  position: fixed;
  top: 20px;
  right: 20px;
  background-color: rgba(220, 38, 38, 0.9);
  color: white;
  padding: 12px 20px;
  border-radius: 8px;
  z-index: 1000;
  animation: fadeIn 0.3s ease-in-out;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(-20px); }
  to { opacity: 1; transform: translateY(0); }
}

.circular-slide {
  cursor: pointer;
}

.circular-slide:focus-visible {
  outline: 3px solid #22c55e;
  outline-offset: 6px;
}

@media (max-width: 768px) {
  .slide {
    width: min(74vw, 60vh);
    height: min(74vw, 60vh);
  }

  .title {
    font-size: 24px;
  }

  .controls {
    gap: 24px;
    white-space: nowrap;
  }

  .control-btn.arrow {
    display: none;
  }
}
</style>
