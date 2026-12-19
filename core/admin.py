from django.contrib import admin
from .models import Comment, Follow, Like, Post, Profile

for m in (Profile, Follow, Post, Comment, Like):
    admin.site.register(m)
