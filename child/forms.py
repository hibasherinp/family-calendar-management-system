from django import forms
from django.contrib.auth.forms import UserChangeForm
from users.models import User
from .models import Photo

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = ['username', 'full_name', 'email']




class PhotoUploadForm(forms.ModelForm):
    class Meta:
        model = Photo
        fields = ['album_name', 'image', 'caption']
        widgets = {
            'album_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Album name'
            }),
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
            'caption': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Caption (optional)'
            }),
        }
