from django.urls import path
from . import views

app_name = 'buddy'

urlpatterns = [
    # Template-based routes
    path('', views.index, name='index'),
    path('adopt/', views.adopt, name='adopt'),
    path('talk/<str:mode>/', views.talk, name='talk'),
    path('interact/<str:action>/', views.interact, name='interact'),
    path('shop/', views.shop, name='shop'),
    path('buy/<str:item_id>/', views.buy_item, name='buy_item'),
    path('equip/<str:item_id>/', views.equip_item, name='equip_item'),
    path('buy-background/<str:background_id>/', views.buy_background, name='buy_background'),
    path('equip-background/<str:background_id>/', views.equip_background, name='equip_background'),

    # API routes for Vue.js
    path('api/status/', views.api_pet_status, name='api_pet_status'),
    path('api/adopt/', views.api_pet_adopt, name='api_pet_adopt'),
    path('api/news/', views.api_finance_news, name='api_finance_news'),
    path('api/talk/<str:mode>/', views.api_pet_talk, name='api_pet_talk'),
    path('api/interact/<str:action>/', views.api_pet_interact, name='api_pet_interact'),
    path('api/reward/', views.api_pet_reward, name='api_pet_reward'),
    path('api/shop/', views.api_pet_shop, name='api_pet_shop'),
    path('api/buy/<str:item_id>/', views.api_pet_buy, name='api_pet_buy'),
    path('api/equip/<str:item_id>/', views.api_pet_equip, name='api_pet_equip'),
    path('api/buy-background/<str:background_id>/', views.api_pet_buy_background, name='api_pet_buy_background'),
    path('api/equip-background/<str:background_id>/', views.api_pet_equip_background, name='api_pet_equip_background'),
    path('api/command/', views.api_pet_command, name='api_pet_command'),
]
