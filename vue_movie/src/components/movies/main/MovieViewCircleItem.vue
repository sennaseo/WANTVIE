<template>
    <div class="equalizer-outer">
      <div class="equalizer-container">
        <div v-for="n in 120" 
             :key="n"
             class="equalizer-bar"
             :style="{
               transform: `rotate(${n * 3}deg)`,
               height: heights[n-1] + '%',
               opacity: getOpacity(n)
             }">
        </div>
      </div>
    </div>
  </template>
  
  <script setup>
  import { ref, onMounted, onUnmounted } from 'vue'
  
  const heights = ref(Array(120).fill(20))
  
  const getOpacity = (index) => {
    const angle = index * 3
    return angle > 180 ? 0.3 + (0.7 * ((360 - angle) / 180)) : 0.3 + (0.7 * (angle / 180))
  }
  
  let animationId = null
  
  const updateHeights = () => {
 heights.value = heights.value.map((_, i) => {
   const prev = i === 0 ? heights.value.length - 1 : i - 1
   const next = i === heights.value.length - 1 ? 0 : i + 1
   
   const avg = (heights.value[prev] + heights.value[next]) / 2
   const random = Math.random() * 6 - 3
   
   return Math.max(30, Math.min(60, avg + random)) // 높이 범위를 30~60%로 조정
 })
 
 animationId = requestAnimationFrame(updateHeights)
}
  
  onMounted(() => {
    updateHeights()
  })
  
  onUnmounted(() => {
    if (animationId) {
      cancelAnimationFrame(animationId)
    }
  })
  </script>
  
  <style scoped>
  .equalizer-outer {
    position: absolute;
    width: 200%;
    height: 200%;
    top: -50%;
    left: -50%;
    pointer-events: none;
    z-index: -1; /* 변경 */
    opacity: 1; /* 추가 */
  }
  
  .equalizer-container {
    position: relative;
    width: 100%;
    height: 100%;
    transform-origin: center center;
  }
  
  .equalizer-bar {
    position: absolute;
    left: 50%;
    bottom: 50%;
    width: 1px;
    background: linear-gradient(to top, 
      white 0%,
      rgba(255, 255, 255, 0.5) 50%,
      transparent 100%
    );
    transform-origin: bottom;
    transition: height 0.2s ease;
    transform: scale(1); 
  }
  </style>