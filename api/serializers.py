# api/serializers.py

from rest_framework import serializers
from django.contrib.auth.models import User
from converter.models import ConversionHistory, ExchangeRateCache
from accounts.models import FavoritePair
from api.models import APIRequestLog
from utils.currency_data import get_currency_info

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

class ExchangeRateCacheSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExchangeRateCache
        fields = '__all__'

class ConversionHistorySerializer(serializers.ModelSerializer):
    from_currency_info = serializers.SerializerMethodField()
    to_currency_info = serializers.SerializerMethodField()
    user_details = UserSerializer(source='user', read_only=True)

    class Meta:
        model = ConversionHistory
        fields = [
            'id', 'user', 'user_details', 'from_currency', 'to_currency',
            'amount', 'converted_amount', 'rate', 'timestamp',
            'from_currency_info', 'to_currency_info'
        ]
        read_only_fields = ['converted_amount', 'rate', 'timestamp']

    def get_from_currency_info(self, obj):
        return get_currency_info(obj.from_currency)

    def get_to_currency_info(self, obj):
        return get_currency_info(obj.to_currency)

class FavoritePairSerializer(serializers.ModelSerializer):
    from_currency_info = serializers.SerializerMethodField()
    to_currency_info = serializers.SerializerMethodField()

    class Meta:
        model = FavoritePair
        fields = ['id', 'user', 'from_currency', 'to_currency', 'created_at', 'from_currency_info', 'to_currency_info']
        read_only_fields = ['user', 'created_at']

    def get_from_currency_info(self, obj):
        return get_currency_info(obj.from_currency)

    def get_to_currency_info(self, obj):
        return get_currency_info(obj.to_currency)

    def validate(self, attrs):
        from_curr = attrs.get('from_currency', '').upper()
        to_curr = attrs.get('to_currency', '').upper()
        
        if from_curr == to_curr:
            raise serializers.ValidationError("From and To currencies cannot be the same.")
            
        return attrs

class APIRequestLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = APIRequestLog
        fields = '__all__'
