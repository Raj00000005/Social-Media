# Hubbub — a mini social media app

Django + SQLite backend, plain HTML/CSS/JavaScript frontend.

## Features
- **User profiles** — sign up, log in, bio and location, public profile pages with counts
- **Posts & comments** — 280-character posts, replies on a post page, delete your own
- **Like / follow system** — one-click like and follow (no page reload), Following and Everyone feeds
- Find people by username

## Run it
```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo        # optional: demo users, password demo12345
python manage.py runserver
```
Open http://127.0.0.1:8000/ and sign up (or log in as `asha` / `demo12345`).
Admin: `python manage.py createsuperuser`, then /admin/.

Run tests: `python manage.py test`

## Database schema
| Table | Key columns |
|---|---|
| `auth_user` | username, password (Django built-in) |
| `core_profile` | user (1-1), bio, location |
| `core_post` | author → user, content, created_at |
| `core_comment` | post → post, author → user, content, created_at |
| `core_like` | user → user, post → post (unique pair) |
| `core_follow` | follower → user, following → user (unique pair, no self-follow) |

## Project layout
```
config/            settings, root urls
core/models.py     Profile, Follow, Post, Comment, Like
core/views.py      feed, profile, post, like/follow endpoints (JSON)
core/templates/    HTML templates
core/static/core/  style.css, app.js
```
