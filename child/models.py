from django.db import models
from django.contrib.auth.models import User
from django.conf import settings
from families.models import Family

class Photo(models.Model):
    uploader = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="photos")
    family = models.ForeignKey(Family, on_delete=models.CASCADE, null=True, blank=True)
    album_name = models.CharField(max_length=100, blank=True, null=True)
    image = models.ImageField(upload_to='family_gallery/')
    caption = models.CharField(max_length=255, blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.caption or f"Photo {self.id}"
