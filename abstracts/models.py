from django.db import models


class Traceable(models.Model):
    created_at = models.DateTimeField("Ceeado en", auto_now=False, auto_now_add=True)
    updated_at = models.DateTimeField(
        "Actualizado en", auto_now=True, auto_now_add=False
    )

    class Meta:
        abstract = True
