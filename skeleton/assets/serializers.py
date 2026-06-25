from rest_framework import serializers

from .models import Asset, AssetSnapshotLog


class AssetSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    asset_type_display = serializers.CharField(source='get_asset_type_display', read_only=True)

    class Meta:
        model = Asset
        fields = [
            'id', 'category', 'category_display', 'asset_type', 'asset_type_display', 'group', 'institution',
            'item_name', 'amount', 'quantity', 'current_price', 'memo', 'snapshot_date', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'snapshot_date', 'created_at', 'updated_at']


class OCRPreviewItemSerializer(serializers.Serializer):
    category = serializers.ChoiceField(choices=Asset.Category.choices)
    asset_type = serializers.ChoiceField(choices=Asset.AssetType.choices, default=Asset.AssetType.OTHER)
    group = serializers.CharField(allow_blank=True, required=False, default='')
    institution = serializers.CharField(allow_blank=True, required=False, default='')
    item_name = serializers.CharField(max_length=200)
    amount = serializers.IntegerField()
    quantity = serializers.DecimalField(max_digits=24, decimal_places=8, required=False, allow_null=True, default=None)
    current_price = serializers.DecimalField(max_digits=18, decimal_places=2, required=False, allow_null=True, default=None)


class OCRConfirmSerializer(serializers.Serializer):
    upload_id = serializers.CharField()
    items = OCRPreviewItemSerializer(many=True)


class AssetSnapshotLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssetSnapshotLog
        fields = ['id', 'captured_at', 'total_amount', 'category_totals', 'source_image']
