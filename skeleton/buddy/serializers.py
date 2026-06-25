from rest_framework import serializers
from .models import Pet

class PetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pet
        fields = [
            'id', 'name', 'pet_type', 'level', 'exp', 'affection',
            'toys_count', 'toys_earned_today', 'food_count', 'food_earned_today',
            'items', 'equipped_item', 'equipped_background'
        ]
        read_only_fields = ['level', 'exp', 'affection', 'toys_earned_today',
                            'food_count', 'food_earned_today']
