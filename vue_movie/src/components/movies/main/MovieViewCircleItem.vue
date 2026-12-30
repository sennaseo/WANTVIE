<template>
  <div class="equalizer" aria-hidden="true">
    <div v-for="bar in bars" :key="bar.angle" class="bar" :style="bar.style"></div>
  </div>
</template>

<script setup>
const COUNT = 120

// 이웃한 막대가 비슷하게 움직이도록 시작 시점을 물결 모양으로 둔다.
const bars = Array.from({ length: COUNT }, (_, i) => {
  const angle = (i * 360) / COUNT
  const wave = Math.sin(i * 0.35) + Math.sin(i * 0.13)
  return {
    angle,
    style: {
      '--angle': `${angle}deg`,
      opacity: 0.3 + 0.7 * (1 - Math.abs(angle - 180) / 180),
      animationDelay: `${wave - 2}s`,
      animationDuration: `${1.4 + (i % 7) * 0.15}s`,
    },
  }
})
</script>

<style scoped>
.equalizer {
  position: absolute;
  width: 200%;
  height: 200%;
  top: -50%;
  left: -50%;
  pointer-events: none;
  z-index: -1;
}

.bar {
  position: absolute;
  left: 50%;
  bottom: 50%;
  width: 1px;
  height: 55%;
  background: linear-gradient(to top, white 0%, rgba(255, 255, 255, 0.5) 50%, transparent 100%);
  transform-origin: bottom;
  transform: rotate(var(--angle)) scaleY(0.75);
  animation: bounce 1.5s ease-in-out infinite alternate;
}

@keyframes bounce {
  from {
    transform: rotate(var(--angle)) scaleY(0.58);
  }
  to {
    transform: rotate(var(--angle)) scaleY(1);
  }
}
</style>
