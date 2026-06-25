from django.urls import path
from . import views

app_name = 'finlife'
urlpatterns = [
    path('api/save-deposit-products/', views.save_deposit_products, name='save_deposit_products'),
    path('api/deposit-products/', views.deposit_products, name='deposit_products'),
    path('api/deposit-product-options/<str:fin_prdt_cd>/', views.deposit_product_options, name='deposit_product_options'),
    path('api/top-rate/', views.top_rate, name='top_rate'),

    path('api/save-saving-products/', views.save_saving_products, name='save_saving_products'),
    path('api/saving-products/', views.saving_products, name='saving_products'),
    path('api/top-saving-rate/', views.top_saving_rate, name='top_saving_rate'),

    # --- F1303-2 목록 조회 (필터/검색/정렬) + 상세 라우팅 ---
    path('api/products/deposit/', views.DepositProductListView.as_view(), name='deposit_product_list'),
    path('api/products/deposit/<str:fin_prdt_cd>/', views.DepositProductDetailView.as_view(), name='deposit_product_detail'),
    path('api/products/saving/', views.SavingProductListView.as_view(), name='saving_product_list'),
    path('api/products/saving/<str:fin_prdt_cd>/', views.SavingProductDetailView.as_view(), name='saving_product_detail'),

    # --- F1303-3 가입(구독) 처리 (로그인 사용자 전용) ---
    path('api/subscriptions/deposit/', views.DepositSubscriptionListCreateView.as_view(), name='deposit_subscription'),
    path('api/subscriptions/deposit/<int:pk>/', views.DepositSubscriptionDeleteView.as_view(), name='deposit_subscription_delete'),
    path('api/subscriptions/saving/', views.SavingSubscriptionListCreateView.as_view(), name='saving_subscription'),
    path('api/subscriptions/saving/<int:pk>/', views.SavingSubscriptionDeleteView.as_view(), name='saving_subscription_delete'),
]
