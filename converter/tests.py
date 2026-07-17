# converter/tests.py

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from decimal import Decimal
from django.utils import timezone
from datetime import timedelta

from converter.models import ExchangeRateCache, ConversionHistory
from accounts.models import FavoritePair
from utils.currency_data import get_currency_info
from utils.rates_fetcher import get_exchange_rate, generate_random_walk

class CurrencyConverterTestCase(TestCase):
    def setUp(self):
        # Create standard test rates
        # 1 USD = 1.0 USD
        # 1 USD = 0.90 EUR
        # 1 USD = 133.0 NPR
        now = timezone.now()
        ExchangeRateCache.objects.create(base_currency='USD', target_currency='USD', rate=Decimal('1.0'), last_updated=now)
        ExchangeRateCache.objects.create(base_currency='USD', target_currency='EUR', rate=Decimal('0.90'), last_updated=now)
        ExchangeRateCache.objects.create(base_currency='USD', target_currency='NPR', rate=Decimal('133.0'), last_updated=now)
        
        # Test User
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client = Client()

    def test_currency_metadata_retrieval(self):
        """Tests that currency metadata is retrieved correctly with fallback."""
        usd_info = get_currency_info('USD')
        self.assertEqual(usd_info['name'], 'US Dollar')
        self.assertEqual(usd_info['symbol'], '$')
        
        fallback_info = get_currency_info('XYZ')
        self.assertEqual(fallback_info['flag'], '🌐')
        self.assertEqual(fallback_info['symbol'], 'XYZ')

    def test_exchange_rate_calculation(self):
        """Tests that the cross rate calculations are mathematically correct."""
        # 1 EUR in NPR should be 133.0 / 0.90
        rate, _ = get_exchange_rate('EUR', 'NPR')
        expected_rate = Decimal('133.0') / Decimal('0.90')
        self.assertAlmostEqual(float(rate), float(expected_rate), places=5)
        
        # USD to USD should be 1.0
        usd_rate, _ = get_exchange_rate('USD', 'USD')
        self.assertEqual(usd_rate, Decimal('1.0'))

    def test_random_walk_generator(self):
        """Tests that historical random walks generate correct counts and values."""
        walk = generate_random_walk(1.5, 30)
        self.assertEqual(len(walk), 30)
        # Ensure rates are floating points and not empty or zero
        for date_str, val in walk.items():
            self.assertGreater(val, 0)
            self.assertTrue(isinstance(val, float))

    def test_conversion_endpoint(self):
        """Tests POST /api/convert/ with valid, negative, and invalid values."""
        url = reverse('api_convert_currency')
        
        # Valid conversion
        response = self.client.post(url, {'from_currency': 'USD', 'to_currency': 'EUR', 'amount': '100'}, content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['converted_amount'], 90.0)
        self.assertEqual(data['rate'], 0.90)
        
        # Invalid amount
        response_neg = self.client.post(url, {'from_currency': 'USD', 'to_currency': 'EUR', 'amount': '-50'}, content_type='application/json')
        self.assertEqual(response_neg.status_code, 400)
        
        # Missing fields
        response_miss = self.client.post(url, {'from_currency': 'USD', 'amount': '100'}, content_type='application/json')
        self.assertEqual(response_miss.status_code, 400)

    def test_popular_rates_endpoint(self):
        """Tests GET /api/rates/popular/."""
        url = reverse('api_popular_rates')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertGreater(len(data), 0)
        # Check first item contains basic exchange rate fields
        self.assertIn('from_currency', data[0])
        self.assertIn('to_currency', data[0])
        self.assertIn('rate', data[0])
