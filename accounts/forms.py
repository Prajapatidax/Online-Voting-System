from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import User


class SignUpForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "Create a strong password"}))

    class Meta:
        model = User
        fields = ["username", "email", "password"]

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={"placeholder": "Username"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "Password"}))
