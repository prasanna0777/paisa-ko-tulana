# api/models.py

from django.db import models

class APIRequestLog(models.Model):
    endpoint = models.CharField(max_length=255)
    status_code = models.IntegerField()
    response_time = models.FloatField(help_text="Response time in seconds")
    timestamp = models.DateTimeField(auto_now_add=True)
    success = models.BooleanField(default=True)
    error_message = models.TextField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "API Request Logs"
        ordering = ['-timestamp']

    def __str__(self):
        status = "Success" if self.success else "Failed"
        return f"{self.timestamp} - {self.endpoint} ({status_code_str})".replace('status_code_str', str(self.status_code))
