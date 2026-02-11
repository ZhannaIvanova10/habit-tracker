from rest_framework import serializers


def validate_habit_time(value):
    """Валидатор времени выполнения привычки"""
    if value > 120:
        raise serializers.ValidationError(
            'Время выполнения привычки не должно превышать 120 секунд'
        )
    return value


def validate_period(value):
    """Валидатор периодичности"""
    if value < 1 or value > 7:
        raise serializers.ValidationError(
            'Привычку нельзя выполнять реже 1 раза в 7 дней'
        )
    return value
