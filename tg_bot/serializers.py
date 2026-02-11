from rest_framework import serializers


class TelegramConnectSerializer(serializers.Serializer):
    chat_id = serializers.CharField(max_length=100)
    username = serializers.CharField(max_length=100, required=False, allow_blank=True)
