from django.db import models


class Agency(models.Model):
    name       = models.CharField(max_length=255)
    siret      = models.CharField(max_length=14, unique=True)
    address    = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'cabinet'

    def __str__(self):
        return self.name

