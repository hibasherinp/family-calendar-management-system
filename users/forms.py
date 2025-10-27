# users/forms.py
from django import forms
from .models import User

class AdminProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username", "full_name", "email"]  # editable fields
