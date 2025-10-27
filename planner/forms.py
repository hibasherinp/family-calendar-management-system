# users/forms.py
from django import forms
from users.models import User

class PlannerProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username", "full_name", "email"]  # safe editable fields
