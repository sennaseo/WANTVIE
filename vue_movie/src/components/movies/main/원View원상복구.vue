<template>
    <div class="slider-container">
      <TransitionGroup name="carousel">
        <div
          v-for="(item, index) in slides"
          :key="item.id"
          :class="['slide', `slide-${index + 1}`]"
        >
        <MovieViewCircleItem  v-if="index === 2" class="z-10"/>
          <div class="circular-slide">
            <img :src="item.image" :alt="item.title">
            <div class="wave-overlay"></div>
            <div class="content">
              <button class="play-btn"><span class="play-icon"></span></button>
              <div class="date">{{ item.date }}</div>
              <h2 class="title">{{ item.title }}</h2>
              <p class="description">{{ item.description }}</p>
              <div class="price">{{ item.price }} kr.</div>
              <button class="buy-btn">Buy tickets</button>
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
  import { ref } from 'vue'
  import movieimg3 from '@/assets/image 33.png'
  import movieimg2 from '@/assets/image 32.png'
  import movieimg from '@/assets/image 31.png'
  import warimg2 from '@/assets/image 30.png'
  import warimg from '@/assets/war.jpg'
  import MovieViewCircleItem from './MovieViewCircleItem.vue'
  
  
  const slides = ref([
    {
      id: 1,
      image: movieimg3,
      date: '20.10.2018',
      title: '신작리스트',
      description: 'Epic journey into dark mind of trip',
      price: '1 950'
    },
    {
      id: 2,
      image: movieimg2,
      date: '22.10.2018',
      title: '배우 영화',
      description: 'Untenentiously Franz Ferdinand-styled pop',
      price: '1 850'
    },
    {
      id: 3,
      image: movieimg,
      date: '24.10.2018',
      title: 'recommend movie',
      description: 'Another amazing performance',
      price: '1 750'
    },
    {
      id: 4,
      image: warimg2,
      date: '26.10.2018',
      title: '오늘 날씨',
      description: 'Amazing performance',
      price: '1 650'
    },
    {
      id: 5,
      image: warimg,
      date: '26.10.2018',
      title: '장르 추천',
      description: 'Amazing performance',
      price: '1 650'
    },
  ])
  
  const nextSlide = () => {
    slides.value.push(slides.value.shift())
  }
  
  const prevSlide = () => {
    slides.value.unshift(slides.value.pop())
  }
  </script>
  
  <style scoped>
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
  </style>