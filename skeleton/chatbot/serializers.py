from rest_framework import serializers


class ChatRequestSerializer(serializers.Serializer):
    session_id = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    message = serializers.CharField(allow_blank=False)
    user_context = serializers.DictField(required=False, default=dict)
