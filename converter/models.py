# converter/models.py

from django.db import models
from django.contrib.auth.models import User

class ExchangeRateCache(models.Model):
    base_currency = models.CharField(max_length=3, default='USD')
    target_currency = models.CharField(max_length=3)
    rate = models.DecimalField(max_digits=20, decimal_places=10)
    last_updated = models.DateTimeField()

    class Meta:
        unique_together = ('base_currency', 'target_currency')
        verbose_name_plural = "Exchange Rate Cache Entries"

    def __str__(self):
        return f"{self.base_currency} -> {self.target_currency}: {self.rate}"

class ConversionHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='conversions')
    from_currency = models.CharField(max_length=3)
    to_currency = models.CharField(max_length=3)
    amount = models.DecimalField(max_digits=20, decimal_places=6)
    converted_amount = models.DecimalField(max_digits=20, decimal_places=6)
    rate = models.DecimalField(max_digits=20, decimal_places=10)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Conversion Histories"
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.amount} {self.from_currency} -> {self.converted_amount} {self.to_currency} at {self.timestamp}"
