"""finlife 관리자 구성.

상품 마스터에 옵션 인라인을 붙이고, 'sync-finlife/' 커스텀 URL 로
services 의 upsert 로직을 즉시 호출할 수 있게 한다. (F1303-1⑤ 갱신)
별도 change_list 템플릿 없이 동작하도록 구성했다.
"""
from django.contrib import admin, messages
from django.shortcuts import redirect
from django.urls import path

from .models import (
    DepositProducts, DepositOptions, SavingProducts, SavingOptions,
    DepositSubscription, SavingSubscription,
)
from .services import update_deposit_products, update_saving_products, FinlifeAPIError


class DepositOptionsInline(admin.TabularInline):
    model = DepositOptions
    extra = 0


class SavingOptionsInline(admin.TabularInline):
    model = SavingOptions
    extra = 0


@admin.register(DepositProducts)
class DepositProductsAdmin(admin.ModelAdmin):
    list_display = ('fin_prdt_cd', 'kor_co_nm', 'fin_prdt_nm', 'join_deny')
    search_fields = ('fin_prdt_cd', 'kor_co_nm', 'fin_prdt_nm')
    inlines = [DepositOptionsInline]

    def get_urls(self):
        custom = [
            path(
                'sync-finlife/',
                self.admin_site.admin_view(self.sync_view),
                name='finlife_depositproducts_sync',
            ),
        ]
        return custom + super().get_urls()

    def sync_view(self, request):
        try:
            stats = update_deposit_products()
            self.message_user(
                request,
                (
                    "정기예금 적재 완료 — "
                    f"신규 상품 {stats['products_created']}건 / "
                    f"신규 옵션 {stats['options_created']}건 / "
                    f"중복 제외 {stats['products_skipped'] + stats['options_skipped']}건"
                ),
                messages.SUCCESS,
            )
        except FinlifeAPIError as e:
            self.message_user(request, f"API 오류: {e}", messages.ERROR)
        except Exception as e:
            self.message_user(request, f"갱신 실패: {e}", messages.ERROR)
        return redirect('admin:finlife_depositproducts_changelist')


@admin.register(SavingProducts)
class SavingProductsAdmin(admin.ModelAdmin):
    list_display = ('fin_prdt_cd', 'kor_co_nm', 'fin_prdt_nm', 'join_deny')
    search_fields = ('fin_prdt_cd', 'kor_co_nm', 'fin_prdt_nm')
    inlines = [SavingOptionsInline]

    def get_urls(self):
        custom = [
            path(
                'sync-finlife/',
                self.admin_site.admin_view(self.sync_view),
                name='finlife_savingproducts_sync',
            ),
        ]
        return custom + super().get_urls()

    def sync_view(self, request):
        try:
            stats = update_saving_products()
            self.message_user(
                request,
                (
                    "적금 적재 완료 — "
                    f"신규 상품 {stats['products_created']}건 / "
                    f"신규 옵션 {stats['options_created']}건 / "
                    f"중복 제외 {stats['products_skipped'] + stats['options_skipped']}건"
                ),
                messages.SUCCESS,
            )
        except FinlifeAPIError as e:
            self.message_user(request, f"API 오류: {e}", messages.ERROR)
        except Exception as e:
            self.message_user(request, f"갱신 실패: {e}", messages.ERROR)
        return redirect('admin:finlife_savingproducts_changelist')


@admin.register(DepositOptions)
class DepositOptionsAdmin(admin.ModelAdmin):
    list_display = ('fin_prdt_cd', 'intr_rate_type_nm', 'save_trm', 'intr_rate', 'intr_rate2')
    search_fields = ('fin_prdt_cd',)
    list_filter = ('save_trm', 'intr_rate_type_nm')


@admin.register(SavingOptions)
class SavingOptionsAdmin(admin.ModelAdmin):
    list_display = ('fin_prdt_cd', 'intr_rate_type_nm', 'rsrv_type_nm', 'save_trm', 'intr_rate', 'intr_rate2')
    search_fields = ('fin_prdt_cd',)
    list_filter = ('save_trm', 'rsrv_type_nm', 'intr_rate_type_nm')


@admin.register(DepositSubscription)
class DepositSubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "option", "joined_at")


@admin.register(SavingSubscription)
class SavingSubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "option", "joined_at")
