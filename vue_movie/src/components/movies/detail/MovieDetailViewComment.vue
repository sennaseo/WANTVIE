<template>
  <div class="comment-section">
    <!-- 댓글 토글 버튼 -->
    <button class="comment-toggle" @click="isExpanded = !isExpanded">
      댓글 {{ sortedComments.length }}개
      <span class="toggle-icon" :class="{ 'rotated': isExpanded }">▼</span>
    </button>

    <!-- 댓글 컨테이너 -->
    <div v-show="isExpanded" class="comment-container">
      <!-- 댓글 입력 폼 -->
      <div v-if="accountStore.isLogin" class="comment-form">
        <input 
          type="text" 
          v-model="newComment"
          placeholder="댓글을 입력하세요"
          class="comment-input"
          @keyup.enter="submitComment"
        >
        <button 
          @click="submitComment"
          class="comment-submit-btn"
          :disabled="!newComment.trim()"
        >
          댓글 작성
        </button>
      </div>

      <!-- 댓글 목록 -->
      <div class="comments-list" v-if="sortedComments.length > 0">
        <div 
          v-for="comment in sortedComments" 
          :key="comment.id"
          class="comment-item"
        >
          <div class="comment-content">
            <div class="comment-user-info">
              <span class="username">{{ comment.username }}</span>
              <p v-if="!isEditing(comment.id)" class="comment-text">{{ comment.content }}</p>
              <div v-else class="comment-edit-form">
                <input 
                  type="text"
                  v-model="editingContent"
                  class="comment-input"
                  @keyup.enter="handleUpdateComment(comment.id)"
                >
                <div class="edit-actions">
                  <button 
                    @click="handleUpdateComment(comment.id)"
                    class="action-btn confirm-btn"
                  >
                    확인
                  </button>
                  <button 
                    @click="cancelEditing"
                    class="action-btn cancel-btn"
                  >
                    취소
                  </button>
                </div>
              </div>
              <span class="comment-date">{{ formatDate(comment.created_at) }}</span>
            </div>
            <!-- 수정/삭제 버튼 -->
            <div v-if="accountStore.currentUser?.pk === comment.user" class="comment-actions">
              <button 
                v-if="!isEditing(comment.id)"
                @click="startEditing(comment)"
                class="action-btn"
              >
                수정
              </button>
              <button 
                v-if="!isEditing(comment.id)"
                @click="handleDeleteComment(comment.id)"
                class="action-btn"
              >
                삭제
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 댓글이 없는 경우 -->
      <div v-else class="no-comments">
        첫 댓글을 작성해보세요.
      </div>
    </div>
  </div>
</template>


<script setup>
import { ref, computed } from 'vue'
import { useReviewStore } from '@/stores/review'
import { useAccountStore } from '@/stores/account'

const props = defineProps({
  reviewId: {
    type: [Number, String],
    required: true
  }
})

const emit = defineEmits(['comment-added'])
const store = useReviewStore()
const accountStore = useAccountStore()
const newComment = ref('')
const editingCommentId = ref(null)
const editingContent = ref('')
const isExpanded = ref(false)

// 댓글 목록
const comments = computed(() => {
  const reviewComments = store.getReviewComments(Number(props.reviewId))
  console.log('Comments for review:', reviewComments)
  return Array.isArray(reviewComments) ? reviewComments : []
})

// 정렬된 댓글 (최신순)
const sortedComments = computed(() => {
  return [...comments.value].sort((a, b) => 
    new Date(b.created_at) - new Date(a.created_at)
  )
})

// 날짜 포맷팅
const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  const now = new Date()
  const diffMinutes = Math.floor((now - date) / (1000 * 60))

  if (diffMinutes < 1) return '방금 전'
  if (diffMinutes < 60) return `${diffMinutes}분 전`
  if (diffMinutes < 1440) return `${Math.floor(diffMinutes / 60)}시간 전`

  return new Date(dateString).toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

// 댓글 작성 권한 확인
const canEdit = (comment) => {
  const currentUserId = accountStore.currentUser?.pk
  console.log('Checking edit permission:', {
    commentUserId: comment.user,
    currentUserId,
    userPk: accountStore.currentUser?.pk
  })
  return currentUserId && comment.user === currentUserId
}
// 댓글 작성
const submitComment = async () => {
  if (!newComment.value.trim() || !accountStore.isLogin) return
  
  try {
    await store.createComment(props.reviewId, newComment.value)
    newComment.value = ''
    emit('comment-added')
  } catch (error) {
    console.error('댓글 작성 실패:', error)
  }
}

// 수정 모드 시작
const startEditing = (comment) => {
  if (!canEdit(comment)) return
  editingCommentId.value = comment.id
  editingContent.value = comment.content
}

// 수정 모드 확인
const isEditing = (commentId) => {
  return editingCommentId.value === commentId
}

// 수정 취소
const cancelEditing = () => {
  editingCommentId.value = null
  editingContent.value = ''
}

// 댓글 수정
const handleUpdateComment = async (commentId) => {
  if (!editingContent.value.trim() || !accountStore.isLogin) return
  
  try {
    await store.updateComment(commentId, editingContent.value)
    cancelEditing()
    emit('comment-added')
  } catch (error) {
    console.error('댓글 수정 실패:', error)
  }
}

// 댓글 삭제
const handleDeleteComment = async (commentId) => {
  const comment = comments.value.find(c => c.id === commentId)
  if (!comment || !canEdit(comment)) return
  
  if (!confirm('정말 삭제하시겠습니까?')) return
  
  try {
    await store.deleteComment(commentId)
    emit('comment-added')
  } catch (error) {
    console.error('댓글 삭제 실패:', error)
  }
}

</script>

<style scoped>
.comment-section {
  margin-top: 12px;
  padding: 0 16px;
}

.comment-form {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.comment-input {
  flex: 1;
  background: #262626;
  border: none;
  border-radius: 4px;
  padding: 8px 12px;
  color: #fff;
  font-size: 14px;
}

.comment-submit-btn {
  background: #333;
  color: white;
  border: none;
  border-radius: 4px;
  padding: 8px 16px;
  cursor: pointer;
  transition: background-color 0.2s;
  font-size: 13px;
}

.comment-submit-btn:hover:not(:disabled) {
  background: #444;
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.comment-item {
  background: #1a1a1a;
  border-radius: 4px;
  padding: 12px;
}

.comment-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.comment-user-info {
  flex: 1;
}

.username {
  font-size: 12px;
  color: #888;
  font-weight: 500;
}

.comment-text {
  margin: 4px 0;
  color: #ccc;
  font-size: 14px;
}

.comment-date {
  font-size: 11px;
  color: #666;
}

.action-btn {
  background: none;
  border: none;
  color: #666;
  font-size: 12px;
  cursor: pointer;
  padding: 4px 8px;
}

.action-btn:hover {
  color: #999;
}

.no-comments {
  text-align: center;
  color: #666;
  padding: 16px;
  font-size: 14px;
}

/* 토글 버튼 스타일 */
.comment-toggle {
  display: flex;
  align-items: center;
  gap: 4px;
  background: none;
  border: none;
  color: #666;
  font-size: 13px;
  cursor: pointer;
  padding: 4px 8px;
  transition: color 0.2s;
}

.comment-toggle:hover {
  color: #999;
}

.toggle-icon {
  display: inline-block;
  transition: transform 0.3s ease;
  font-size: 10px;
}

.toggle-icon.rotated {
  transform: rotate(180deg);
}

/* 댓글 컨테이너 */
.comment-container {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #333;
}
</style>