# accounts/models.py

from django.db import models
from django.contrib.auth.models import User

class FavoritePair(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    from_currency = models.CharField(max_length=3)
    to_currency = models.CharField(max_length=3)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'from_currency', 'to_currency')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.from_currency} -> {self.to_currency}"
