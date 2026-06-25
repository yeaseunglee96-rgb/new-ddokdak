import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import AssetListView from '@/views/community/AssetListView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView
    },
    {
      path: '/community',
      name: 'community',
      component: AssetListView
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/accounts/LoginView.vue')
    },
    {
      path: '/signup',
      name: 'signup',
      component: () => import('@/views/accounts/SignupView.vue')
    },
    {
      path: '/profile/:username',
      name: 'profile',
      component: () => import('@/views/accounts/ProfileView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/profile/:username/edit',
      name: 'profile-edit',
      component: () => import('@/views/accounts/ProfileEditView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/analysis/:username',
      name: 'investment-analysis',
      component: () => import('@/views/community/InvestmentAnalysisView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/community/:assetId',
      name: 'board',
      component: () => import('@/views/community/BoardView.vue')
    },
    {
      path: '/community/:assetId/:postId',
      name: 'post-detail',
      component: () => import('@/views/community/PostDetailView.vue')
    },
    {
      path: '/etf',
      name: 'etf-index',
      component: () => import('@/views/etf/ETFIndexView.vue')
    },
    {
      path: '/etf/:ticker',
      name: 'etf-detail',
      component: () => import('@/views/etf/ETFDetailView.vue')
    },
    {
      path: '/finlife',
      name: 'financial-products',
      component: () => import('@/views/finlife/FinancialProductView.vue')
    },
    {
      path: '/commodity',
      name: 'commodity-prices',
      component: () => import('@/views/commodity/CommodityPriceView.vue')
    },
    {
      path: '/finlife/:type/:finPrdtCd',
      name: 'product-detail',
      component: () => import('@/views/finlife/ProductDetailView.vue')
    },
    {
      // 예금/적금 상품 조회의 하위 기능: 근처 은행 검색 + 경로 안내
      path: '/finlife/banks',
      name: 'bank-map',
      component: () => import('@/views/bank/BankMapView.vue')
    },
    {
      path: '/assets',
      name: 'asset-dashboard',
      component: () => import('@/views/assets/AssetDashboardView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/assets/manage',
      name: 'asset-manage',
      component: () => import('@/views/assets/AssetManageView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/assets/giants',
      name: 'asset-giants',
      component: () => import('@/views/assets/GiantsPortfolioView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/quiz',
      name: 'quiz',
      component: () => import('@/views/quiz/QuizView.vue'),
      meta: { requiresAuth: true }
    },
    {
      // 회원가입 직후 레벨 진단(18문항) → 평가 페이지
      path: '/level-test',
      name: 'level-test',
      component: () => import('@/views/accounts/DiagnosticView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/buddy',
      name: 'buddy',
      component: () => import('@/views/buddy/BuddyView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/buddy/shop',
      name: 'buddy-shop',
      component: () => import('@/views/buddy/ShopView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/buddy/news',
      name: 'buddy-news',
      component: () => import('@/views/buddy/FinanceNewsView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/graph',
      name: 'knowledge-graph',
      component: () => import('@/views/graph/NeuroMapView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/recommend',
      name: 'recommendation',
      component: () => import('@/views/recommend/RecommendationView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/search',
      name: 'video-search',
      component: () => import('@/views/video/VideoSearchView.vue')
    },
    {
      path: '/video/:id',
      name: 'video-detail',
      component: () => import('@/views/video/VideoDetailView.vue')
    },
    {
      path: '/saved',
      name: 'video-saved',
      component: () => import('@/views/video/SavedVideosView.vue')
    },
    {
      path: '/channels',
      name: 'favorite-channels',
      component: () => import('@/views/video/FavoriteChannelsView.vue')
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: () => import('@/views/NotFound.vue'),
    },
  ]
})

// 네비게이션 가드 추가
import { useAuthStore } from '@/stores/auth'

router.beforeEach(async (to, _from, next) => {
  const authStore = useAuthStore()
  
  // 최초 1회 사용자 정보 확인
  if (authStore.isAuthenticated === false && authStore.user === null) {
    await authStore.fetchUser()
  }

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    alert('이 페이지는 로그인이 필요합니다.')
    next({ name: 'login' })
  } else {
    next()
  }
})

export default router
