from rest_framework import serializers
from .models import Habit


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = '__all__'
        read_only_fields = ['owner', 'created_at', 'updated_at']


class HabitCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = '__all__'
        read_only_fields = ['owner', 'created_at', 'updated_at']


class HabitPublicSerializer(serializers.ModelSerializer):
    owner_username = serializers.CharField(source='owner.username', read_only=True)

    class Meta:
        model = Habit
        fields = [
            'id', 'place', 'action', 'time', 'period',
            'is_pleasant', 'duration', 'owner_username', 'created_at'
        ]
