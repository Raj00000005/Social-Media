from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from core.models import Comment, Follow, Like, Post


class Command(BaseCommand):
    help = "Create demo users (password: demo12345), posts, follows, likes and comments."

    def handle(self, *args, **opts):
        people = {
            "asha": "Designer by day, baker by night.",
            "ravi": "Building small things with Python.",
            "meera": "Trains, tea and long walks.",
        }
        users = {}
        for name, bio in people.items():
            u, created = User.objects.get_or_create(username=name)
            if created:
                u.set_password("demo12345")
                u.save()
            u.profile.bio = bio
            u.profile.save()
            users[name] = u
        a, r, m = users["asha"], users["ravi"], users["meera"]
        for f, t in [(a, r), (r, a), (m, a), (m, r)]:
            Follow.objects.get_or_create(follower=f, following=t)
        if not Post.objects.exists():
            p1 = Post.objects.create(author=a, content="Sourdough finally worked. Crumb shot coming soon.")
            p2 = Post.objects.create(author=r, content="Django's ORM annotations make feeds so much simpler.")
            Post.objects.create(author=m, content="Morning train, window seat, chai. Perfect start.")
            Like.objects.get_or_create(user=r, post=p1)
            Like.objects.get_or_create(user=a, post=p2)
            Comment.objects.create(post=p1, author=r, content="Save me a slice!")
        self.stdout.write(self.style.SUCCESS("Demo data ready. Log in as asha / demo12345"))
