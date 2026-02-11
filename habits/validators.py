from rest_framework import serializers

def validate_habit_time(value):
    if value > 120:
        raise serializers.ValidationError('Время выполнения не должно превышать 120 секунд')
    return value

def validate_period(value):
    if value < 1 or value > 7:
        raise serializers.ValidationError('Периодичность должна быть от 1 до 7 дней')
    return value
