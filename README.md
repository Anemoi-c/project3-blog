# Project 3 · Personal Blog (Django)

A public personal notebook — **Mina Lin · A student's notebook** — built with **Django 5.2** for the Python Programming course (Project 3: Web development).

Guests can read everything without an account. Signed-in authors can publish new posts and edit their own writing, and **only the owner** of a post may change it.

![Public homepage with dated posts](docs/screenshots/02-home-guest.png)

<p align="center"><em>The public homepage (signed out): author introduction, then every post newest first with its date.</em></p>

---

## What is implemented

| Assignment requirement | Where it lives |
| --- | --- |
| Django project **`Blog`**, app **`blogs`** | `Blog/`, `blogs/` |
| Model **`BlogPost`** with `title`, `text`, `date_added`, `owner` | `blogs/models.py` |
| Public homepage: author intro, all posts by date, titles + dates, full text easy to find | `blogs/views.py` → `home`, `blogs/templates/blogs/home.html` |
| Public full-text post page | `post_detail`, `post_detail.html` |
| Start with two posts added through Django admin | `docs/screenshots/01-admin-two-posts.png`, `blogs/management/commands/seed_demo.py` |
| **New post** form: title + text; owner set to the signed-in user | `post_create`, `BlogPostForm` |
| **Edit post** form: loads the existing title and text; updates the same record | `post_edit`, `BlogPostForm` |
| Guest can read, but adding/editing requires sign-in | `@login_required` on every write view |
| A different signed-in account is refused before the form is processed | ownership check at the top of `post_edit` → HTTP 403 page |
| Source, dependencies, README with local run instructions | this repository |
| Tests | `blogs/tests.py` — **43 tests, all passing** |

Small additions beyond the brief: owner-only delete with a confirmation page, a custom 403/404 design, responsive layout, accessible forms, and inline SVG cover art (no external image or font requests at runtime).

---

## Evidence from the working site

All screenshots in `docs/screenshots/` were captured from the running Django server with a real Chrome browser (`1440×1000`, mobile `390×844`).

<table>
<tr>
<td width="50%" valign="top">
<img src="docs/screenshots/09-edit-saved.png" alt="Mina signed in, success message after saving an edited post">
<p align="center"><strong>Author saves an edit.</strong> Mina changes the title of her new post, saves, and the same post shows “Changes saved. This is the updated post.”</p>
</td>
<td width="50%" valign="top">
<img src="docs/screenshots/10-kai-refused-card.png" alt="403 page shown to Kai when trying to edit Mina's post">
<p align="center"><strong>Another account is refused.</strong> Kai opens Mina's edit URL and receives HTTP 403 before any form is shown or processed.</p>
</td>
</tr>
</table>

More evidence:

| Screenshot | What it shows |
| --- | --- |
| `01-admin-two-posts.png` | The two opening posts listed in Django admin, both owned by Mina Lin |
| `02-home-guest.png` | Full public homepage after Mina published and edited a third post (signed out) |
| `03-home-posts.png` | Close-up of all three posts, newest first, each with date, tag and “Read the full post” |
| `04-post-detail-guest.png` | Full text of the edited post, readable by a signed-out visitor |
| `05-login-required.png` / `05-login-required-card.png` | A guest visiting `/posts/new/` is redirected to sign in with `?next=/posts/new/` |
| `06-new-post-form.png` | Mina filling the New post form (only title and text) |
| `07-published.png` | After publishing: success message, new post, author Mina Lin |
| `08-edit-form.png` | Edit form pre-filled with the existing title and text |
| `09-edit-saved.png` / `09-edit-saved-full.png` | After saving: banner “Changes saved”, same URL, new title |
| `10-kai-refused.png` / `10-kai-refused-card.png` | Kai's view of Mina's edit URL: HTTP 403 “This post belongs to Mina Lin.” |
| `11-mobile-home.png` / `12-mobile-post.png` | Mobile layout (390 px wide), signed out |

### The access rules in one table

| Who | Action | Result |
| --- | --- | --- |
| Guest | Open `/` and read any post | ✅ All posts are public; no sign-in link is required to read |
| Guest | Visit `/posts/new/`, `/posts/<id>/edit/` or `/posts/<id>/delete/` | ↪️ Redirected to `/accounts/login/?next=…`; nothing is created or changed |
| Mina, signed in | Publish a post | ✅ New record, `owner = Mina`, shown at the top of the homepage |
| Mina, signed in (owner) | Edit the title of her post | ✅ Same primary key is updated; date and URL stay the same |
| Kai, signed in | Open or POST to the edit URL of Mina's post | ⛔ HTTP 403, page explains who owns the post; record untouched |
| Any signed-in author | Edit or delete their own post | ✅ Allowed |

The browser demonstration also checked a **crafted POST** from Kai (not just the hidden button): it returned 403 with the message that the submitted title was rejected before the form was processed, and the post still had Mina's title. The automated tests cover the same rule.

---

## Page flow

```
Homepage  /                         (public)
  ├─ hero + author intro
  ├─ newest post → featured card ─┐
  ├─ remaining posts → cards ─────┼─► Post detail  /posts/<id>/   (public, full text)
  └─ about section                │       ├─ owner signed in → Edit / Delete buttons
                                  │       └─ anyone else → no edit controls
                                  │
          Sign in  /accounts/login/?next=…   (only needed to write)
             ├─ new user with no account? → accounts are created by the owner in /admin/
             └─ success → redirected to `next` (or homepage)
                                  │
       ┌──────────────────────────┴───────────────────────────┐
       ▼                                                     ▼
New post  /posts/new/   (login required)          Edit post  /posts/<id>/edit/   (login required)
  form: title + text                                ┌─ owner?  ─yes─► form pre-filled with title + text
  on save: owner = request.user                     └─ not owner ──► 403 refusal, before the form is bound
  redirect → new post detail                        on save: updates the same row, redirect → same post
```

URL map:

| URL | View | Access |
| --- | --- | --- |
| `/` | `blogs.views.home` | Public |
| `/posts/<int:pk>/` | `blogs.views.post_detail` | Public |
| `/posts/new/` | `blogs.views.post_create` | Signed-in only |
| `/posts/<int:pk>/edit/` | `blogs.views.post_edit` | Signed-in **and** owner |
| `/posts/<int:pk>/delete/` | `blogs.views.post_delete` | Signed-in **and** owner |
| `/accounts/login/`, `/accounts/logout/` | Django auth views (custom login template) | Public / POST only for logout |
| `/admin/` | Django admin (`BlogPost` registered) | Staff |

---

## How it works

### Model (`blogs/models.py`)

```python
class BlogPost(models.Model):
    title = models.CharField("title", max_length=200)
    text = models.TextField("text")
    date_added = models.DateTimeField("date added", auto_now_add=True, db_index=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name="blog_posts", verbose_name="owner")

    class Meta:
        ordering = ["-date_added", "-pk"]
```

`date_added` is set automatically when a row is created and `owner` links each post to a Django user. The homepage queries `BlogPost.objects.select_related("owner")`, so all posts load in one query, newest first. Helper properties (`owner_name`, `paragraphs`, `excerpt`, `reading_minutes`, `tag`, `cover_variant`) are derived from those four stored fields — no extra columns are needed for presentation.

### Forms (`blogs/forms.py`)

`BlogPostForm` is a `ModelForm` with **only** `title` and `text`. `owner` and `date_added` are excluded on purpose, so a forged `owner=2` or `date_added=2001-01-01` in the POST body is ignored. The title is whitespace-normalised; text must be at least 20 characters. A second form, `StyledAuthenticationForm`, adds styling to Django's built-in `AuthenticationForm` without changing its security behaviour.

### The owner check (`blogs/views.py`)

```python
@login_required
def post_edit(request, pk):
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=pk)

    # Ownership is checked BEFORE the form is created:
    # another account cannot read the form or change the record.
    if post.owner_id != request.user.pk:
        return _refuse_change(request, post, "edit")

    if request.method == "POST":
        form = BlogPostForm(request.POST, instance=post)
        if form.is_valid():
            updated = form.save()          # updates the same row
            messages.success(request, "Changes saved. This is the updated post.")
            return redirect(updated)
    else:
        form = BlogPostForm(instance=post)
    return render(request, "blogs/post_form.html", {"form": form, "mode": "edit", "post": post})
```

A guest is stopped first by `@login_required`. A signed-in visitor who is not the owner gets a **403 page rendered by the view** (`blogs/templates/blogs/403.html`), which compares “Signed in as” with “Post owner” and confirms that nothing was changed. The check is server-side, so hiding the edit button in a template is never relied on. Creating a post uses `form.save(commit=False)` followed by `post.owner = request.user; post.save()`.

Hiding the edit/delete controls from non-owners in `post_detail.html` is only a convenience; the view is the enforcement point.

### Templates and styling

- `blogs/templates/blogs/base.html` — shared header, flash messages, footer, inline SVG icon sprite.
- `home.html` — hero with author introduction, featured newest post, grid of remaining posts, about section.
- `post_detail.html` — full article, author card, “More notes”, owner-only Edit/Delete buttons.
- `post_form.html` — one template for both **New post** and **Edit post**; button text, title and action URL change with `mode`.
- `403.html`, `404.html`, `post_confirm_delete.html`, `registration/login.html`.
- `blogs/static/blogs/css/site.css` — a self-contained editorial theme (warm paper, forest green, terracotta accents), responsive down to 390 px, with reduced-motion and print rules.
- `blogs/static/blogs/js/site.js` — small progressive enhancements: dismiss flash messages, live word/character counters, and an auto-growing textarea. **The site works with JavaScript disabled.**
- Fonts (Fraunces, Inter, JetBrains Mono) are self-hosted in `blogs/static/blogs/fonts/`, so the site needs no CDN or internet connection at runtime. Cover illustrations are inline SVG (`_cover.html`, `_hero_art.html`).

---

## Project structure

```
project3-blog/
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── Blog/                        # project package (settings, root URLs, WSGI/ASGI)
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── blogs/                       # the single Django app
│   ├── models.py                # BlogPost
│   ├── forms.py                 # BlogPostForm, StyledAuthenticationForm
│   ├── views.py                 # home, detail, create, edit, delete, 403/404
│   ├── urls.py
│   ├── admin.py                 # BlogPost admin (owner defaults to request.user)
│   ├── tests.py                 # 43 automated tests
│   ├── migrations/0001_initial.py
│   ├── management/commands/seed_demo.py
│   ├── templates/blogs/         # base, home, detail, form, 403, 404, confirm delete
│   ├── templates/registration/login.html
│   └── static/blogs/            # css, js, fonts, favicon
└── docs/screenshots/            # evidence captured from the running site
```

---

## Run locally

Requirements: **Python 3.10+** (developed and tested on Python 3.13) and Django 5.2.20. SQLite is used, so there is no database server to install.

```bash
git clone https://github.com/Anemoi-c/project3-blog.git
cd project3-blog

# 1. Create and activate a virtual environment
python -m venv .venv
# Windows (PowerShell):  .venv\Scripts\Activate.ps1
# Windows (Git Bash):    source .venv/Scripts/activate
# macOS / Linux:         source .venv/bin/activate

# 2. Install dependencies
python -m pip install -r requirements.txt

# 3. Create the database
python manage.py migrate

# 4. Create demo accounts + the two opening posts
python manage.py seed_demo

# 5. Start the development server
python manage.py runserver
```

Open **<http://127.0.0.1:8000/>**.

### Demo accounts

`seed_demo` is idempotent — running it again will not duplicate users or posts.

| Username | Password | Role | Purpose |
| --- | --- | --- | --- |
| `mina` | `notebook123` | Superuser / site owner / author | Sign in to publish and edit her own posts; access `/admin/` |
| `kai` | `notebook123` | Regular user | Second account used to demonstrate that another signed-in user cannot edit Mina's post |

> These are local demo credentials only. Change them (and set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS`) before deploying anywhere public.

### Manual setup (the way a marker might do it)

If you prefer to follow the assignment literally instead of using `seed_demo`:

```bash
python manage.py migrate
python manage.py createsuperuser      # create "mina"; fill in first name Mina, last name Lin
python manage.py runserver
```

1. Open <http://127.0.0.1:8000/admin/> and sign in as `mina`.
2. Under **Authentication and Authorization → Users → Add**, create a second account **`kai`** (give it a password; no special permissions needed).
3. Under **Blog → Blog posts → Add blog post**, add two short posts. The **Owner** field is pre-selected to the signed-in administrator (`Mina Lin`) — just give each post a title and text and save.
4. Open <http://127.0.0.1:8000/> signed out: both posts are public, with dates and “Read the full post” links.

`seed_demo` creates the same two posts with staggered dates (relative to the day it runs) so the homepage shows more than one day.

### Optional: environment variables

| Variable | Default | Meaning |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | development key in `settings.py` | Set a unique secret in production |
| `DJANGO_DEBUG` | `1` | `0` turns debug off (also serves the custom 404/403 pages) |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1],testserver` | Comma-separated extra hosts |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | empty | Comma-separated origins, e.g. `https://example.com` |

---

## Tests

```bash
python manage.py test
```

```
Found 43 test(s).
System check identified no issues (0 silenced).
Ran 43 tests in ~8s
OK
```

The suite covers:

- model fields, ordering (newest first), paragraph splitting, excerpt, tags/covers, admin registration;
- public homepage and detail page for guests, ordering, dates and links;
- login/logout flow, redirects with `next`, wrong-password message;
- guest blocked from create/edit/delete (GET **and** POST);
- creating a post assigns `request.user` as owner and ignores a forged `owner`/`date_added`;
- editing loads the existing values and updates the **same** row (count, owner and `date_added` unchanged);
- validation errors keep the original record intact;
- **Kai receives 403 on GET and POST to Mina's edit/delete URLs**, with the post unchanged;
- owner can edit/delete their own post; admin preselects the signed-in user as owner.

---

## Notes and limitations

- **SQLite + Django development server** are used for the course project; this is not a production deployment.
- **No public sign-up.** Accounts are created by the site owner in the admin, matching the assignment's two-author demonstration; visitors only read.
- **Post text is plain text**, rendered with auto-escaping and preserved line breaks. There is no rich-text/HTML editor, by design (it keeps the form to two fields and avoids unsafe HTML).
- **Cover art and tags are derived from the title/text** (keyword groups) instead of separate database fields, so the `BlogPost` schema stays exactly `title`, `text`, `date_added`, `owner`.
- **Demo password** `notebook123` is committed only for easy marking; never reuse it for a real account.
