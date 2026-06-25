from django.contrib import admin
from .models import CommodityPrice


@admin.register(CommodityPrice)
class CommodityPriceAdmin(admin.ModelAdmin):
    list_display = ("asset_type", "date", "price")
    list_filter = ("asset_type",)
