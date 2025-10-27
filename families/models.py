from django.db import models
from django.conf import settings

class Family(models.Model):
    name = models.CharField(max_length=150)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    approved = models.BooleanField(default=False) 
    
    def __str__(self):
        return self.name  # ✅ For approve action

class FamilyMembership(models.Model):
    family = models.ForeignKey(Family, on_delete=models.CASCADE ,related_name="membership")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,related_name="family_membership")
    role = models.CharField(max_length=50, default='member')
    is_active = models.BooleanField(default=True)
    joined_at = models.DateTimeField(auto_now_add=True)  # missing field
    is_approved = models.BooleanField(default=False)
    is_blocked = models.BooleanField(default=False)
    role_in_family = models.CharField(max_length=50)

    def __str__(self):
        return  self.family.name

    @property
    def role_in_family(self):
        return self.role  

