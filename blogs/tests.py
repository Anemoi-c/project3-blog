"""Automated checks for the blog: public reading, writing and ownership rules."""

from datetime import timedelta
from urllib.parse import parse_qs, urlparse

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost

User = get_user_model()


def make_post(owner, title="A first note", text=None, minutes_ago=0):
    text = text or (
        "This is the opening paragraph of a test post.\n\n"
        "And this is the second paragraph, with enough words to read."
    )
    post = BlogPost.objects.create(owner=owner, title=title, text=text)
    if minutes_ago:
        BlogPost.objects.filter(pk=post.pk).update(
            date_added=timezone.now() - timedelta(minutes=minutes_ago)
        )
    return post


class BlogPostModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.mina = User.objects.create_user(
            "mina", password="pw-mina-123", first_name="Mina", last_name="Lin"
        )
        cls.kai = User.objects.create_user("kai", password="pw-kai-123", first_name="Kai")

    def test_str_and_absolute_url(self):
        post = make_post(self.mina, "Hello notebook")
        self.assertEqual(str(post), "Hello notebook")
        self.assertEqual(post.get_absolute_url(), f"/posts/{post.pk}/")

    def test_fields_and_owner_are_saved(self):
        post = make_post(self.mina)
        post.refresh_from_db()
        self.assertEqual(post.owner, self.mina)
        self.assertIsNotNone(post.date_added)
        self.assertEqual(post.owner_name, "Mina Lin")

    def test_owner_name_falls_back_to_username(self):
        post = make_post(self.kai)
        self.assertEqual(post.owner_name, "Kai")

    def test_default_ordering_is_newest_first(self):
        older = make_post(self.mina, "Older", minutes_ago=120)
        newer = make_post(self.kai, "Newer", minutes_ago=10)
        self.assertEqual(list(BlogPost.objects.all()), [newer, older])

    def test_paragraphs_split_on_blank_lines(self):
        post = BlogPost(
            owner=self.mina,
            title="Paragraphs",
            text="First paragraph.\n\nSecond paragraph.\n\n\nThird one.",
        )
        self.assertEqual(post.paragraphs, ["First paragraph.", "Second paragraph.", "Third one."])

    def test_single_newlines_become_paragraphs_when_no_blank_line(self):
        post = BlogPost(owner=self.mina, title="Lines", text="Line one.\nLine two.\n\n")
        self.assertEqual(post.paragraphs, ["Line one.", "Line two."])

    def test_excerpt_collapses_whitespace_and_truncates(self):
        post = BlogPost(owner=self.mina, title="Long", text="word " * 120)
        self.assertLessEqual(len(post.excerpt), 166)
        self.assertNotIn("\n", post.excerpt)
        self.assertTrue(post.excerpt.endswith("…"))

    def test_tag_and_cover_are_derived_from_content(self):
        chart = BlogPost(owner=self.mina, title="Why my iris chart needed labels", text="matplotlib")
        campus = BlogPost(owner=self.mina, title="A campus walk", text="Trees and sunlight.")
        web = BlogPost(owner=self.mina, title="Saving a Django form", text="The owner check runs first.")
        self.assertEqual((chart.tag, chart.cover_variant), ("Python notes", "chart"))
        self.assertEqual((campus.tag, campus.cover_variant), ("Campus life", "campus"))
        self.assertEqual((web.tag, web.cover_variant), ("Web notes", "ink"))

    def test_reading_minutes_is_at_least_one(self):
        post = BlogPost(owner=self.mina, title="Short", text="Tiny.")
        self.assertEqual(post.reading_minutes, 1)

    def test_admin_registers_blog_post(self):
        self.assertIn(BlogPost, admin.site._registry)

    def test_deleting_owner_deletes_posts(self):
        make_post(self.kai, "Kai's post")
        self.kai.delete()
        self.assertEqual(BlogPost.objects.count(), 0)


class PublicPagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.mina = User.objects.create_user(
            "mina", password="pw-mina-123", first_name="Mina", last_name="Lin"
        )
        cls.kai = User.objects.create_user("kai", password="pw-kai-123", first_name="Kai")
        cls.older = make_post(
            cls.mina,
            "My first campus photo walk",
            "A slow walk around campus with no destination.\n\nSecond paragraph about light.",
            minutes_ago=240,
        )
        cls.newer = make_post(
            cls.kai,
            "Why my iris chart needed labels",
            "Axes, units and a legend make a chart readable.\n\nA second paragraph about plots.",
            minutes_ago=10,
        )

    def test_homepage_is_public_and_shows_intro(self):
        response = self.client.get(reverse("blogs:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hi, I'm")
        self.assertContains(response, "Mina")
        self.assertContains(response, "Python")
        self.assertTemplateUsed(response, "blogs/home.html")

    def test_homepage_lists_every_post_with_title_date_and_full_text_link(self):
        response = self.client.get(reverse("blogs:home"))
        self.assertContains(response, self.newer.title)
        self.assertContains(response, self.older.title)
        self.assertContains(response, self.newer.date_added.strftime("%d %b %Y"))
        self.assertContains(response, self.older.date_added.strftime("%d %b %Y"))
        self.assertContains(response, f'href="{self.newer.get_absolute_url()}"')
        self.assertContains(response, f'href="{self.older.get_absolute_url()}"')
        self.assertContains(response, "Read the full post", count=2)

    def test_homepage_orders_newest_first(self):
        response = self.client.get(reverse("blogs:home"))
        body = response.content.decode()
        self.assertLess(body.index(self.newer.title), body.index(self.older.title))
        self.assertEqual(list(response.context["posts"]), [self.newer, self.older])

    def test_guest_sees_sign_in_not_writer_controls(self):
        response = self.client.get(reverse("blogs:home"))
        self.assertContains(response, "Sign in")
        self.assertNotContains(response, "Write a post")
        self.assertNotContains(response, "Sign out")

    def test_post_detail_is_public_and_shows_full_text(self):
        response = self.client.get(self.older.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "My first campus photo walk")
        self.assertContains(response, "A slow walk around campus with no destination.")
        self.assertContains(response, "Second paragraph about light.")
        self.assertContains(response, "Mina Lin")
        self.assertNotContains(response, "Edit this post")
        self.assertTemplateUsed(response, "blogs/post_detail.html")

    def test_missing_post_returns_404(self):
        response = self.client.get("/posts/99999/")
        self.assertEqual(response.status_code, 404)


class WriteAndPermissionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.mina = User.objects.create_user(
            "mina", password="pw-mina-123", first_name="Mina", last_name="Lin"
        )
        cls.kai = User.objects.create_user("kai", password="pw-kai-123", first_name="Kai")
        cls.mina_post = make_post(
            cls.mina,
            "Why my iris chart needed labels",
            "Original first paragraph.\n\nOriginal second paragraph.",
        )

    def login_as(self, user):
        self.assertTrue(self.client.login(username=user.username, password=f"pw-{user.username}-123"))

    # ---- authentication -------------------------------------------------
    def test_login_page_renders(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sign in to your notebook")
        self.assertTemplateUsed(response, "registration/login.html")

    def test_login_with_next_redirects_back(self):
        response = self.client.post(
            reverse("login") + "?next=/posts/new/",
            {"username": "mina", "password": "pw-mina-123", "next": "/posts/new/"},
        )
        self.assertRedirects(response, "/posts/new/")

    def test_login_with_wrong_password_shows_error(self):
        response = self.client.post(reverse("login"), {"username": "mina", "password": "wrong"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please enter a correct username and password")

    def test_logout_is_post_only_and_redirects_home(self):
        self.login_as(self.mina)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("blogs:home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    # ---- guests are sent to sign in --------------------------------------
    def assert_login_redirect(self, url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        parsed = urlparse(response.url)
        self.assertEqual(parsed.path, reverse("login"))
        self.assertEqual(parse_qs(parsed.query).get("next"), [url])

    def test_guest_cannot_open_new_post_form(self):
        self.assert_login_redirect(reverse("blogs:post_create"))

    def test_guest_cannot_create_post_with_post_request(self):
        url = reverse("blogs:post_create")
        response = self.client.post(url, {"title": "Sneaky", "text": "This should never be saved at all."})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(urlparse(response.url).path, reverse("login"))
        self.assertFalse(BlogPost.objects.filter(title="Sneaky").exists())

    def test_guest_cannot_open_edit_form(self):
        self.assert_login_redirect(reverse("blogs:post_edit", args=[self.mina_post.pk]))

    def test_guest_cannot_edit_with_post_request(self):
        url = reverse("blogs:post_edit", args=[self.mina_post.pk])
        response = self.client.post(url, {"title": "Hacked", "text": "Changed by a guest who is not signed in."})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(urlparse(response.url).path, reverse("login"))
        self.mina_post.refresh_from_db()
        self.assertEqual(self.mina_post.title, "Why my iris chart needed labels")

    def test_guest_cannot_delete(self):
        url = reverse("blogs:post_delete", args=[self.mina_post.pk])
        self.assert_login_redirect(url)
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(BlogPost.objects.filter(pk=self.mina_post.pk).exists())

    def test_signed_in_user_sees_writer_controls(self):
        self.login_as(self.mina)
        response = self.client.get(reverse("blogs:home"))
        self.assertContains(response, "Write a post")
        self.assertContains(response, "Sign out")
        self.assertContains(response, "Mina Lin")

    # ---- creating posts ---------------------------------------------------
    def test_new_post_form_has_only_title_and_text(self):
        self.login_as(self.mina)
        response = self.client.get(reverse("blogs:post_create"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="title"', count=1)
        self.assertContains(response, 'name="text"', count=1)
        self.assertNotContains(response, 'name="owner"')
        self.assertContains(response, "Publish post")

    def test_owner_publishes_post_and_becomes_owner(self):
        self.login_as(self.mina)
        before = BlogPost.objects.count()
        payload = {
            "title": "  A note on writing every day  ",
            "text": "  First paragraph of the new post.\n\nSecond paragraph of the new post.  ",
        }
        response = self.client.post(reverse("blogs:post_create"), payload)
        self.assertEqual(BlogPost.objects.count(), before + 1)
        post = BlogPost.objects.exclude(pk=self.mina_post.pk).get()
        self.assertRedirects(response, post.get_absolute_url())
        self.assertEqual(post.title, "A note on writing every day")
        self.assertEqual(post.owner, self.mina)
        self.assertTrue(post.text.startswith("First paragraph"))
        self.assertIsNotNone(post.date_added)

    def test_forged_owner_in_post_data_is_ignored(self):
        self.login_as(self.mina)
        response = self.client.post(
            reverse("blogs:post_create"),
            {
                "title": "Trying to assign an owner",
                "text": "This is long enough to pass the validation rules.",
                "owner": self.kai.pk,
                "date_added": "2001-01-01 00:00:00",
            },
        )
        self.assertEqual(response.status_code, 302)
        post = BlogPost.objects.get(title="Trying to assign an owner")
        self.assertEqual(post.owner, self.mina)
        self.assertNotEqual(post.date_added.year, 2001)

    def test_invalid_new_post_shows_errors_and_saves_nothing(self):
        self.login_as(self.mina)
        before = BlogPost.objects.count()
        response = self.client.post(reverse("blogs:post_create"), {"title": "x", "text": "too short"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(BlogPost.objects.count(), before)
        self.assertContains(response, "The title needs at least 3 characters.")
        self.assertContains(response, "Write at least 20 characters")

    # ---- editing posts ----------------------------------------------------
    def test_owner_edit_form_loads_existing_title_and_text(self):
        self.login_as(self.mina)
        response = self.client.get(reverse("blogs:post_edit", args=[self.mina_post.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Why my iris chart needed labels")
        self.assertContains(response, "Original first paragraph.")
        self.assertContains(response, "Save changes")
        self.assertTemplateUsed(response, "blogs/post_form.html")

    def test_owner_edit_updates_same_post_only(self):
        self.login_as(self.mina)
        original = BlogPost.objects.get(pk=self.mina_post.pk)
        before = BlogPost.objects.count()
        new_text = "Revised first paragraph.\n\nRevised second paragraph with a little more detail."
        response = self.client.post(
            reverse("blogs:post_edit", args=[self.mina_post.pk]),
            {"title": "Why my iris chart finally made sense", "text": new_text},
        )
        self.assertRedirects(response, self.mina_post.get_absolute_url())
        self.assertEqual(BlogPost.objects.count(), before)
        updated = BlogPost.objects.get(pk=self.mina_post.pk)
        self.assertEqual(updated.title, "Why my iris chart finally made sense")
        self.assertEqual(updated.text, new_text)
        self.assertEqual(updated.owner, self.mina)
        self.assertEqual(updated.date_added, original.date_added)

    def test_invalid_edit_keeps_original_post(self):
        self.login_as(self.mina)
        response = self.client.post(
            reverse("blogs:post_edit", args=[self.mina_post.pk]),
            {"title": "", "text": ""},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please give this post a title.")
        self.mina_post.refresh_from_db()
        self.assertEqual(self.mina_post.title, "Why my iris chart needed labels")
        self.assertTrue(self.mina_post.text.startswith("Original first paragraph."))

    def test_owner_sees_edit_link_on_detail_page(self):
        self.login_as(self.mina)
        response = self.client.get(self.mina_post.get_absolute_url())
        self.assertContains(response, "Edit this post")
        self.assertContains(response, reverse("blogs:post_edit", args=[self.mina_post.pk]))

    # ---- another signed-in account is refused ------------------------------
    def test_other_user_get_edit_is_refused_with_403(self):
        self.login_as(self.kai)
        response = self.client.get(reverse("blogs:post_edit", args=[self.mina_post.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTemplateUsed(response, "blogs/403.html")
        self.assertContains(response, "This post belongs to Mina Lin.", status_code=403)
        self.assertContains(response, "Not the owner", status_code=403)
        self.assertNotContains(response, "Save changes", status_code=403)

    def test_other_user_post_edit_is_refused_and_changes_nothing(self):
        self.login_as(self.kai)
        response = self.client.post(
            reverse("blogs:post_edit", args=[self.mina_post.pk]),
            {"title": "Kai was here", "text": "This edit must never reach the database, not even a bit."},
        )
        self.assertEqual(response.status_code, 403)
        self.assertContains(response, "Kai was here", status_code=403)
        self.assertContains(response, "No changes were made.", status_code=403)
        self.mina_post.refresh_from_db()
        self.assertEqual(self.mina_post.title, "Why my iris chart needed labels")
        self.assertEqual(self.mina_post.owner, self.mina)
        self.assertEqual(BlogPost.objects.count(), 1)

    def test_other_user_does_not_see_edit_link_on_detail_page(self):
        self.login_as(self.kai)
        response = self.client.get(self.mina_post.get_absolute_url())
        self.assertNotContains(response, "Edit this post")

    def test_signed_in_user_can_edit_their_own_post(self):
        kai_post = make_post(self.kai, "Kai's own note", "Original text that Kai wrote himself.")
        self.login_as(self.kai)
        response = self.client.post(
            reverse("blogs:post_edit", args=[kai_post.pk]),
            {"title": "Kai's revised note", "text": "Revised text that Kai wrote himself."},
        )
        self.assertRedirects(response, kai_post.get_absolute_url())
        kai_post.refresh_from_db()
        self.assertEqual(kai_post.title, "Kai's revised note")

    # ---- deleting posts ----------------------------------------------------
    def test_owner_can_delete_own_post_via_post(self):
        self.login_as(self.mina)
        url = reverse("blogs:post_delete", args=[self.mina_post.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(url)
        self.assertRedirects(response, reverse("blogs:home"))
        self.assertFalse(BlogPost.objects.filter(pk=self.mina_post.pk).exists())

    def test_other_user_cannot_delete_post(self):
        self.login_as(self.kai)
        url = reverse("blogs:post_delete", args=[self.mina_post.pk])
        self.assertEqual(self.client.get(url).status_code, 403)
        response = self.client.post(url)
        self.assertEqual(response.status_code, 403)
        self.assertTrue(BlogPost.objects.filter(pk=self.mina_post.pk).exists())

    # ---- admin -------------------------------------------------------------
    def test_admin_changelist_lists_posts_for_staff(self):
        staff = User.objects.create_superuser("admin", "admin@example.com", "pw-admin-123")
        self.assertTrue(self.client.login(username=staff.username, password="pw-admin-123"))
        response = self.client.get(reverse("admin:blogs_blogpost_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Why my iris chart needed labels")
        self.assertContains(response, "Mina Lin")

    def test_admin_add_form_preselects_signed_in_user_as_owner(self):
        staff = User.objects.create_superuser("admin2", "admin2@example.com", "pw-admin2-123")
        self.assertTrue(self.client.login(username=staff.username, password="pw-admin2-123"))
        response = self.client.get(reverse("admin:blogs_blogpost_add"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'<option value="{staff.pk}" selected>')
