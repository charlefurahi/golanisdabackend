from django.db import models


class SecurityEvent(models.Model):
    ip = models.CharField(max_length=64, db_index=True)
    kind = models.CharField(max_length=40)
    detail = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.kind} {self.ip}'
