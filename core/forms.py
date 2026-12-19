from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Comment, Post, Profile


class RegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",)


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ("content",)
        widgets = {"content": forms.Textarea(attrs={
            "rows": 3, "maxlength": 280, "placeholder": "What's happening?", "data-counter": "280"})}


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("content",)
        widgets = {"content": forms.TextInput(attrs={"maxlength": 280, "placeholder": "Write a reply"})}


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("bio", "location")
        widgets = {"bio": forms.Textarea(attrs={"rows": 3, "maxlength": 160, "data-counter": "160"})}
