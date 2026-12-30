export function formatDate(value) {
  if (!value) return ''
  return new Date(value).toLocaleDateString('ko-KR', { year: 'numeric', month: 'long', day: 'numeric' })
}

export function formatDateTime(value) {
  return new Date(value).toLocaleString('ko-KR', { dateStyle: 'long', timeStyle: 'short' })
}

export function timeAgo(value) {
  const minutes = Math.floor((Date.now() - new Date(value)) / 60_000)
  if (minutes < 1) return '방금 전'
  if (minutes < 60) return `${minutes}분 전`
  if (minutes < 1440) return `${Math.floor(minutes / 60)}시간 전`
  return formatDate(value)
}
