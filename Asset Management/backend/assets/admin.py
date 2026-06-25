from django.contrib import admin

from .models import Asset, AssetSnapshotLog

admin.site.register(Asset)
admin.site.register(AssetSnapshotLog)
