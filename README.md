# Django Blog

A small blog for learning Django and Django REST Framework (DRF). Users sign
up, write posts, and each user gets their own blog page. The same posts are
available as web pages and as a JSON API.

## Run it

Needs Python 3.10 or newer.

```bash
pip install pipenv
pipenv install
pipenv run python manage.py migrate
pipenv run python manage.py runserver
```

Open http://127.0.0.1:8000/, sign up, log in, and click **New Post**.
Run the tests with `pipenv run python manage.py test`.

## Pages

| URL | What it does | Who can use it |
| --- | --- | --- |
| `/` | All posts | Everyone |
| `/user/<username>/` | One user's blog | Everyone |
| `/post/<id>/` | One post | Everyone |
| `/post/new/` | Write a post | Logged-in users |
| `/post/<id>/edit/`, `/post/<id>/delete/` | Change a post | Its author |
| `/accounts/signup/`, `/accounts/login/` | Accounts | Everyone |

## API

| Method and URL | What it does | Who can use it |
| --- | --- | --- |
| `GET /api/posts/` | List posts (`?author=<username>`, `?page=2`) | Everyone |
| `POST /api/posts/` | Create a post | Logged-in users |
| `GET /api/posts/<id>/` | Read a post | Everyone |
| `PUT` / `PATCH /api/posts/<id>/` | Update a post | Its author |
| `DELETE /api/posts/<id>/` | Delete a post | Its author |

Open http://127.0.0.1:8000/api/posts/ in a browser to try it with DRF's
built-in pages, or use curl:

```bash
curl http://127.0.0.1:8000/api/posts/

curl -u myname:mypassword -H "Content-Type: application/json" \
  -d '{"title": "Hello", "body": "My first API post"}' \
  http://127.0.0.1:8000/api/posts/
```

## How a request flows

Both sides share one model, `Post` in `blog/models.py`.

| Step | Web page | API |
| --- | --- | --- |
| 1. URL picks a view | `blog/urls.py` | `blog/api_urls.py` (a router generates the URLs) |
| 2. View does the work | `blog/views.py` | `blog/api_views.py` |
| 3. Is the user allowed? | `AuthorRequiredMixin` | `blog/permissions.py` |
| 4. Input is validated | A form, built from `fields` | `blog/serializers.py` |
| 5. Output is built | HTML from `templates/` | JSON from the serializer |

In both, the author is set from the logged-in user (`form_valid` in the page
view, `perform_create` in the API view), so nobody can post as someone else.

## Styling

The templates use [Tailwind CSS](https://tailwindcss.com/docs): you style an
element by adding small classes to it, such as `text-xl font-bold`.
`templates/base.html` loads Tailwind and defines the few styles shared between
pages (`btn`, `card`, `link`, `field`). `templates/_form_fields.html` draws the
fields of every form.

Tailwind is loaded from a CDN, so there is nothing to install or build. This
is meant for development. For a live site, generate a CSS file with the
[Tailwind CLI](https://tailwindcss.com/docs/installation/tailwind-cli).
