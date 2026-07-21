from django import forms
from django.contrib.auth.forms import UserChangeForm as BaseUserChangeForm
from django.contrib.auth.forms import UserCreationForm as BaseUserCreationForm
from .models import User


class UserCreationForm(BaseUserCreationForm):
    phone = forms.CharField(max_length=11)
    
    class Meta:
        model = User
        fields = BaseUserCreationForm.Meta.fields + ("phone",)

class UserChangeForm(BaseUserChangeForm):
    class Meta:
        model = User
        fields = ("username","phone","email")

