<template>
  <div v-if="hasError" class="error-message">
    {{ errorMessage }}
  </div>
  <div class="slider-container">
    <TransitionGroup name="carousel">
      <div
        v-for="(item, index) in visibleSlides"
        :key="item.id"
        :class="['slide', `slide-${index + 1}`]"
      >
        <MovieViewCircleItem v-if="index === 2" class="z-10"/>
        <div class="circular-slide" @click="navigateToList(item.type)">
          <img 
            :src="item.posterUrl" 
            :alt="item.title"
            @error="handleImageError"
          >
          <div class="wave-overlay"></div>
          <div class="content">
            <button class="play-btn"><span class="play-icon"></span></button>
            <div class="date">{{ item.subtitle }}</div>
            <h2 class="title">{{ item.title }}</h2>
            <p class="description">{{ item.description }}</p>
            <p class="movie-count" v-if="item.count">
              {{ item.count }}편의 영화
            </p>
          </div>
        </div>
      </div>
    </TransitionGroup>
  </div>
  <div class="controls">
    <p @click="prevSlide" class="control-btn">⟵</p>
    <button @click="prevSlide" class="control-btn">PREV</button>
    <p class="control-text">Scroll to see more</p>
    <button @click="nextSlide" class="control-btn">NEXT</button>
    <p @click="nextSlide" class="control-btn">⟶</p>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useMovieStore } from '@/stores/movie'
import MovieViewCircleItem from './MovieViewCircleItem.vue'

const router = useRouter()
const movieStore = useMovieStore()
const defaultPosterUrl = '/api/placeholder/500/750'

// 현재 활성 슬라이드 인덱스를 추적하는 ref
const currentIndex = ref(0)

// 기본 슬라이드 데이터
const slides = computed(() => [
  {
    id: 1,
    type: 'recommend',
    title: '맞춤 추천 플레이리스트',
    subtitle: movieStore.isAuthenticated
      ? `${movieStore.randomPlaylistData.playlist_creator || '시스템'}의 추천`
      : '로그인이 필요한 서비스입니다',
    description: movieStore.isAuthenticated
      ? movieStore.randomPlaylistData.playlist_title || '추천 플레이리스트'
      : '로그인 후 맞춤 추천을 확인하세요',
    count: movieStore.randomPlaylistData.movies?.length || 0,
    posterUrl: movieStore.randomPlaylistData.movies?.[0]?.poster_url || defaultPosterUrl
  },
  {
    id: 2,
    type: 'weather',
    title: '날씨별 추천',
    subtitle: `현재 날씨: ${movieStore.weatherData.condition || '로딩중'}`,
    description: movieStore.weatherData.message || '오늘 날씨에 어울리는 영화',
    count: movieStore.weatherData.movies?.length || 0,
    posterUrl: movieStore.weatherData.movies?.[0]?.poster_url || defaultPosterUrl
  },
  {
    id: 3,
    type: 'new',
    title: '신작 영화',
    subtitle: '최신 개봉작',
    description: '새롭게 개봉한 영화와 개봉 예정작',
    count: movieStore.newMovies?.length || 0,
    posterUrl: movieStore.newMovies?.[0]?.poster || defaultPosterUrl
  },
  {
    id: 4,
    type: 'actor',
    title: '배우 특집',
    subtitle: movieStore.randomActorData?.actor?.name || '배우 특집',
    description: '배우의 다양한 출연작을 만나보세요',
    count: movieStore.randomActorData?.total_movies || 0,
    posterUrl: movieStore.randomActorData?.movies?.[0]?.poster_url || defaultPosterUrl
  },
  {
    id: 5,
    type: 'genre',
    title: '장르별 추천',
    subtitle: movieStore.randomGenreData?.genre?.name ? 
      `${movieStore.randomGenreData.genre.name} 장르` : '장르 특선',
    description: '선택된 장르의 인기 영화들',
    count: movieStore.randomGenreData?.total_movies || 0,
    posterUrl: movieStore.randomGenreData?.movies?.[0]?.poster_url || defaultPosterUrl
  }
].map(slide => ({
  ...slide,
  posterUrl: slide.posterUrl || defaultPosterUrl
})))

// 현재 보이는 슬라이드 계산
// 현재 보이는 슬라이드 계산
const visibleSlides = computed(() => {
  const totalSlides = slides.value.length
  const result = []
  
  // prevSlide를 위한 오프셋 계산
  const offset = 2 // 중앙 슬라이드 기준으로 양쪽에 2개씩
  
  for (let i = -offset; i <= offset; i++) {
    const index = ((currentIndex.value + i + totalSlides) % totalSlides)
    result.push(slides.value[index])
  }
  
  return result
})

// 에러 상태
const hasError = computed(() => movieStore.error !== null)
const errorMessage = computed(() => movieStore.error || '데이터를 불러오는데 실패했습니다.')

// 슬라이드 제어 함수
const nextSlide = () => {
  currentIndex.value = (currentIndex.value + 1) % slides.value.length
}

const prevSlide = () => {
  currentIndex.value = (currentIndex.value - 1 + slides.value.length) % slides.value.length
}

// 이미지 에러 처리
const handleImageError = (event) => {
  event.target.src = defaultPosterUrl
}

// 네비게이션 함수
const navigateToList = (type) => {
  if (type === 'recommend' && !movieStore.isAuthenticated) {
    router.push({
      name: 'login',
      query: { redirect: '/recommendations' }
    })
    return
  }
  
  switch (type) {
    case 'recommend':
      router.push('/recommendations')
      break
    case 'weather':
      router.push('/weather-recommendations')
      break
    case 'new':
      router.push('/new-releases')
      break
    case 'actor':
      router.push('/actor-spotlight')
      break
    case 'genre':
      router.push('/genre-recommendations')
      break
  }
}

// 데이터 로딩
onMounted(async () => {
  const loadData = async (fetchFn, errorMsg) => {
    try {
      await fetchFn()
    } catch (error) {
      console.error(errorMsg, error)
    }
  }

  const requests = [
    loadData(movieStore.fetchTodayWeatherMovies, '날씨 영화 로딩 실패'),
    loadData(movieStore.fetchNewMovies, '신작 영화 로딩 실패'),
    loadData(movieStore.fetchRandomActorMovies, '배우 영화 로딩 실패'),
    loadData(movieStore.fetchRandomGenreMovies, '장르 영화 로딩 실패')
  ]

  if (movieStore.isAuthenticated) {
    requests.push(loadData(
      movieStore.fetchRandomRecommendations, 
      '추천 영화 로딩 실패'
    ))
  }

  await Promise.allSettled(requests)
})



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
  border: 4px solid rgb(134, 134, 134);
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
.buy-btn {
  padding: 10px 30px;
  background: white;
  border: none;
  border-radius: 20px;
  cursor: pointer;
}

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

.carousel-enter-active{
  transition: all 1.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
  position: absolute;
}

.carousel-leave-active {
  transition: all 1.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
  position: absolute;
}

.carousel-enter-from{
  opacity: 0;
  visibility: hidden;
  transform: translateX(250%) translateY(40%) scale(0.6) rotate(60deg);
}
.carousel-leave-to {
  opacity: 0;
  visibility: hidden;
  transform: translateX(-250%) translateY(40%) scale(0.6) rotate(-60deg);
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
.play-btn {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: rgb(226, 226, 226);
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.6s ease 0.3s;
  z-index: 10;
}

.play-icon {
  width: 0;
  height: 0;
  border-style: solid;
  border-width: 8px 0 8px 12px;
  border-color: transparent transparent transparent #ffffff;
  margin-left: 3px;
}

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

.price {
  transform: translateY(20px);
  transition: all 0.6s ease 0.6s;
  margin-top: 10px; 
}

.buy-btn {
  transform: translateY(20px);
  opacity: 0;
  transition: all 0.6s ease 0.7s;
  margin-top: 10px; 
}

.music-bar{
  position: absolute;
  z-index: -100;
  width: 100vw;
  opacity: 80%;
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
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  opacity: 0;
  transition: all 0.8s cubic-bezier(0.4, 0, 0.2, 1);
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
</style>