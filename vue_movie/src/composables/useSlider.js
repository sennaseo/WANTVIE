import { ref } from 'vue'

/** 좌우 버튼으로 움직이는 가로 목록. 터치와 키보드로도 넘길 수 있다. */
export function useSlider() {
  const slider = ref(null)
  const slide = (direction) => {
    const { clientWidth } = slider.value
    slider.value.scrollBy({ left: direction * Math.max(320, clientWidth * 0.8) })
  }
  return { slider, slide }
}
