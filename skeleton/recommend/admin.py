from django.contrib import admin
from django.utils import timezone

from .models import Prescription, TokenChargeRequest


@admin.register(TokenChargeRequest)
class TokenChargeRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'requested_tokens', 'amount_won', 'status', 'created_at', 'processed_at']
    list_filter = ['status']
    actions = ['approve_requests']

    @admin.action(description='선택한 충전 신청 승인 (토큰 지급)')
    def approve_requests(self, request, queryset):
        approved = 0
        for charge_request in queryset.filter(status=TokenChargeRequest.Status.PENDING):
            user = charge_request.user
            user.tokens += charge_request.requested_tokens
            user.save(update_fields=['tokens'])
            charge_request.status = TokenChargeRequest.Status.APPROVED
            charge_request.processed_at = timezone.now()
            charge_request.save(update_fields=['status', 'processed_at'])
            approved += 1
        self.message_user(request, f'{approved}건 승인 및 토큰 지급 완료')


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'tier_at_creation', 'cost_type', 'created_at']
    list_filter = ['cost_type']
    readonly_fields = ['user', 'created_at', 'tier_at_creation', 'cost_type',
                        'recommendation_content', 'market_report_content']
