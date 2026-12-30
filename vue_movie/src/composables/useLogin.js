import { useRoute, useRouter } from 'vue-router'

import { useAccountStore } from '@/stores/account'

/** 로그인이 필요한 동작 앞에서 부른다. 로그인하면 보던 화면으로 돌아온다. */
export function useLogin() {
  const account = useAccountStore()
  const router = useRouter()
  const route = useRoute()

  function requireLogin() {
    if (account.isLogin) return true
    router.push({ name: 'LogInView', query: { redirect: route.fullPath } })
    return false
  }

  function goBack() {
    const { redirect } = route.query
    return router.replace(typeof redirect === 'string' ? redirect : '/')
  }

  return { requireLogin, goBack }
}
