from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from .models import Comment, Follow, Like, Post


class SocialTests(TestCase):
    def setUp(self):
        self.a = User.objects.create_user("alice", password="pw-12345-x")
        self.b = User.objects.create_user("bob", password="pw-12345-x")
        self.client.login(username="alice", password="pw-12345-x")

    def test_profile_autocreated(self):
        self.assertTrue(hasattr(self.a, "profile"))

    def test_register_and_redirect(self):
        self.client.logout()
        r = self.client.post(reverse("register"), {
            "username": "carol", "password1": "Str0ng-pass-99", "password2": "Str0ng-pass-99"})
        self.assertRedirects(r, reverse("edit_profile"))
        self.assertTrue(User.objects.filter(username="carol").exists())

    def test_login_required(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("feed")).status_code, 302)

    def test_create_post_and_feed_scope(self):
        self.client.post(reverse("create_post"), {"content": "hello world"})
        Post.objects.create(author=self.b, content="from bob")
        feed = self.client.get(reverse("feed")).content.decode()
        self.assertIn("hello world", feed)
        self.assertNotIn("from bob", feed)  # not following bob yet
        self.assertIn("from bob", self.client.get(reverse("feed") + "?scope=everyone").content.decode())

    def test_follow_toggle_and_feed(self):
        Post.objects.create(author=self.b, content="from bob")
        r = self.client.post(reverse("toggle_follow", args=["bob"]))
        self.assertEqual(r.json(), {"following": True, "followers": 1})
        self.assertIn("from bob", self.client.get(reverse("feed")).content.decode())
        r = self.client.post(reverse("toggle_follow", args=["bob"]))
        self.assertEqual(r.json(), {"following": False, "followers": 0})

    def test_cannot_follow_self(self):
        self.assertEqual(self.client.post(reverse("toggle_follow", args=["alice"])).status_code, 400)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Follow.objects.create(follower=self.a, following=self.a)

    def test_like_toggle(self):
        p = Post.objects.create(author=self.b, content="x")
        self.assertEqual(self.client.post(reverse("toggle_like", args=[p.pk])).json(), {"liked": True, "count": 1})
        self.assertEqual(self.client.post(reverse("toggle_like", args=[p.pk])).json(), {"liked": False, "count": 0})
        self.assertEqual(Like.objects.count(), 0)

    def test_comments(self):
        p = Post.objects.create(author=self.b, content="x")
        self.client.post(reverse("add_comment", args=[p.pk]), {"content": "nice"})
        self.assertEqual(Comment.objects.get().author, self.a)
        self.assertIn("nice", self.client.get(reverse("post_detail", args=[p.pk])).content.decode())

    def test_only_author_can_delete(self):
        p = Post.objects.create(author=self.b, content="x")
        self.assertEqual(self.client.post(reverse("delete_post", args=[p.pk])).status_code, 404)
        self.assertTrue(Post.objects.filter(pk=p.pk).exists())

    def test_profile_and_edit(self):
        self.assertEqual(self.client.get(reverse("profile", args=["bob"])).status_code, 200)
        self.client.post(reverse("edit_profile"), {"bio": "hi there", "location": "Ahmedabad"})
        self.a.profile.refresh_from_db()
        self.assertEqual(self.a.profile.bio, "hi there")

    def test_people_search(self):
        self.assertIn("bob", self.client.get(reverse("people") + "?q=bo").content.decode())
