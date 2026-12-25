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


def make_post(owner, title="一篇测试文章", text=None, minutes_ago=0):
    text = text or (
        "这是测试文章的第一段，用来验证公开阅读与属主权限逻辑。\n\n"
        "这是第二段，字数足够通过至少二十个字符的表单校验。"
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
        cls.yuqi = User.objects.create_user("yuqi", password="pw-yuqi-123", first_name="陈钰淇")
        cls.lin = User.objects.create_user("lin", password="pw-lin-123", first_name="林晓")

    def test_str_and_absolute_url(self):
        post = make_post(self.yuqi, "你好，博客")
        self.assertEqual(str(post), "你好，博客")
        self.assertEqual(post.get_absolute_url(), f"/posts/{post.pk}/")

    def test_fields_and_owner_are_saved(self):
        post = make_post(self.yuqi)
        post.refresh_from_db()
        self.assertEqual(post.owner, self.yuqi)
        self.assertIsNotNone(post.date_added)
        self.assertEqual(post.owner_name, "陈钰淇")

    def test_owner_name_falls_back_to_username(self):
        plain = User.objects.create_user("plain_writer", password="pw-plain-123")
        post = make_post(plain)
        self.assertEqual(post.owner_name, "plain_writer")

    def test_default_ordering_is_newest_first(self):
        older = make_post(self.yuqi, "较早的一篇", minutes_ago=120)
        newer = make_post(self.lin, "较新的一篇", minutes_ago=10)
        self.assertEqual(list(BlogPost.objects.all()), [newer, older])

    def test_paragraphs_split_on_blank_lines(self):
        post = BlogPost(
            owner=self.yuqi,
            title="分段测试",
            text="第一段文字。\n\n第二段文字。\n\n\n第三段文字。",
        )
        self.assertEqual(post.paragraphs, ["第一段文字。", "第二段文字。", "第三段文字。"])

    def test_single_newlines_become_paragraphs_when_no_blank_line(self):
        post = BlogPost(owner=self.yuqi, title="换行测试", text="第一行。\n第二行。\n\n")
        self.assertEqual(post.paragraphs, ["第一行。", "第二行。"])

    def test_excerpt_collapses_whitespace_and_truncates(self):
        post = BlogPost(owner=self.yuqi, title="长文测试", text="第一段  有空格\n\n" + "字" * 120)
        self.assertLessEqual(len(post.excerpt), 86)
        self.assertNotIn("\n", post.excerpt)
        self.assertTrue(post.excerpt.endswith("…"))

    def test_tag_and_cover_are_derived_from_content(self):
        chart = BlogPost(owner=self.yuqi, title="鸢尾花散点图，为什么必须写坐标轴", text="用 matplotlib 画花瓣长度。")
        campus = BlogPost(owner=self.yuqi, title="第一次在校园里慢走拍照", text="傍晚从图书馆出发，在湖边散步。")
        web = BlogPost(owner=self.yuqi, title="把话写下来：Django 教我的三堂所有权课", text="编辑前先核对属主，再谈表单与视图。")
        self.assertEqual((chart.tag, chart.cover_variant), ("Python 笔记", "chart"))
        self.assertEqual((campus.tag, campus.cover_variant), ("校园生活", "campus"))
        self.assertEqual((web.tag, web.cover_variant), ("Web 笔记", "ink"))

    def test_reading_minutes_counts_chinese_characters(self):
        short = BlogPost(owner=self.yuqi, title="短句", text="很短的一句话。")
        long_post = BlogPost(owner=self.yuqi, title="长文", text="字" * 340)
        self.assertEqual(short.reading_minutes, 1)
        self.assertEqual(long_post.reading_minutes, 2)

    def test_admin_registers_blog_post(self):
        self.assertIn(BlogPost, admin.site._registry)

    def test_deleting_owner_deletes_posts(self):
        temp = User.objects.create_user("temp_writer", password="pw-temp-123")
        make_post(temp, "临时作者的文章")
        temp.delete()
        self.assertEqual(BlogPost.objects.count(), 0)


class PublicPagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.yuqi = User.objects.create_user("yuqi", password="pw-yuqi-123", first_name="陈钰淇")
        cls.lin = User.objects.create_user("lin", password="pw-lin-123", first_name="林晓")
        cls.older = make_post(
            cls.yuqi,
            "第一次在校园里慢走拍照",
            "下午四点从图书馆出来，天色很好看。\n\n沿着湖边慢慢走了一圈，带回很多照片。",
            minutes_ago=240,
        )
        cls.newer = make_post(
            cls.lin,
            "鸢尾花散点图，为什么必须写坐标轴",
            "横轴和纵轴分别是什么？\n\n补上坐标轴标题和图例之后，图终于会说话了。",
            minutes_ago=10,
        )

    def test_homepage_is_public_and_shows_intro(self):
        response = self.client.get(reverse("blogs:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "你好")
        self.assertContains(response, "陈钰淇")
        self.assertContains(response, "人工智能")
        self.assertContains(response, "Python")
        self.assertTemplateUsed(response, "blogs/home.html")

    def test_homepage_lists_every_post_with_title_date_and_full_text_link(self):
        response = self.client.get(reverse("blogs:home"))
        self.assertContains(response, self.newer.title)
        self.assertContains(response, self.older.title)
        self.assertContains(response, timezone.localtime(self.newer.date_added).strftime("%Y.%m.%d"))
        self.assertContains(response, timezone.localtime(self.older.date_added).strftime("%Y.%m.%d"))
        self.assertContains(response, f'href="{self.newer.get_absolute_url()}"')
        self.assertContains(response, f'href="{self.older.get_absolute_url()}"')
        self.assertContains(response, "阅读全文", count=2)

    def test_homepage_orders_newest_first(self):
        response = self.client.get(reverse("blogs:home"))
        body = response.content.decode()
        self.assertLess(body.index(self.newer.title), body.index(self.older.title))
        self.assertEqual(list(response.context["posts"]), [self.newer, self.older])

    def test_guest_sees_sign_in_not_writer_controls(self):
        response = self.client.get(reverse("blogs:home"))
        self.assertContains(response, "登录")
        self.assertNotContains(response, "写文章")
        self.assertNotContains(response, ">退出<")

    def test_post_detail_is_public_and_shows_full_text(self):
        response = self.client.get(self.older.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "第一次在校园里慢走拍照")
        self.assertContains(response, "下午四点从图书馆出来，天色很好看。")
        self.assertContains(response, "沿着湖边慢慢走了一圈，带回很多照片。")
        self.assertContains(response, "陈钰淇")
        self.assertNotContains(response, "编辑文章")
        self.assertTemplateUsed(response, "blogs/post_detail.html")

    def test_missing_post_returns_404(self):
        response = self.client.get("/posts/99999/")
        self.assertEqual(response.status_code, 404)


class WriteAndPermissionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.yuqi = User.objects.create_user("yuqi", password="pw-yuqi-123", first_name="陈钰淇")
        cls.lin = User.objects.create_user("lin", password="pw-lin-123", first_name="林晓")
        cls.yuqi_post = make_post(
            cls.yuqi,
            "鸢尾花散点图，为什么必须写坐标轴",
            "这是原文的第一段内容，用来验证编辑表单的预填。\n\n这是原文的第二段内容，字数足够通过校验。",
        )

    def login_as(self, user):
        self.assertTrue(self.client.login(username=user.username, password=f"pw-{user.username}-123"))

    # ---- authentication -------------------------------------------------
    def test_login_page_renders(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "登录你的写作间")
        self.assertTemplateUsed(response, "registration/login.html")

    def test_login_with_next_redirects_back(self):
        response = self.client.post(
            reverse("login") + "?next=/posts/new/",
            {"username": "yuqi", "password": "pw-yuqi-123", "next": "/posts/new/"},
        )
        self.assertRedirects(response, "/posts/new/")

    def test_login_with_wrong_password_shows_error(self):
        response = self.client.post(reverse("login"), {"username": "yuqi", "password": "wrong"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "正确的用户名和密码")

    def test_logout_is_post_only_and_redirects_home(self):
        self.login_as(self.yuqi)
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
        response = self.client.post(url, {"title": "偷偷发布", "text": "这是一段访客不该成功写入的正文内容，长度足够。"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(urlparse(response.url).path, reverse("login"))
        self.assertFalse(BlogPost.objects.filter(title="偷偷发布").exists())

    def test_guest_cannot_open_edit_form(self):
        self.assert_login_redirect(reverse("blogs:post_edit", args=[self.yuqi_post.pk]))

    def test_guest_cannot_edit_with_post_request(self):
        url = reverse("blogs:post_edit", args=[self.yuqi_post.pk])
        response = self.client.post(url, {"title": "被访客改掉的标题", "text": "这是访客伪造的正文内容，长度足够但不应生效。"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(urlparse(response.url).path, reverse("login"))
        self.yuqi_post.refresh_from_db()
        self.assertEqual(self.yuqi_post.title, "鸢尾花散点图，为什么必须写坐标轴")

    def test_guest_cannot_delete(self):
        url = reverse("blogs:post_delete", args=[self.yuqi_post.pk])
        self.assert_login_redirect(url)
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(BlogPost.objects.filter(pk=self.yuqi_post.pk).exists())

    def test_signed_in_user_sees_writer_controls(self):
        self.login_as(self.yuqi)
        response = self.client.get(reverse("blogs:home"))
        self.assertContains(response, "写文章")
        self.assertContains(response, "退出")
        self.assertContains(response, "陈钰淇")

    # ---- creating posts ---------------------------------------------------
    def test_new_post_form_has_only_title_and_text(self):
        self.login_as(self.yuqi)
        response = self.client.get(reverse("blogs:post_create"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="title"', count=1)
        self.assertContains(response, 'name="text"', count=1)
        self.assertNotContains(response, 'name="owner"')
        self.assertContains(response, "发布文章")

    def test_owner_publishes_post_and_becomes_owner(self):
        self.login_as(self.yuqi)
        before = BlogPost.objects.count()
        payload = {
            "title": "  写给自己的第一篇博客  ",
            "text": "  第一段内容，用来测试新文章是否保存成功。\n\n第二段内容，字数足够通过校验。  ",
        }
        response = self.client.post(reverse("blogs:post_create"), payload)
        self.assertEqual(BlogPost.objects.count(), before + 1)
        post = BlogPost.objects.exclude(pk=self.yuqi_post.pk).get()
        self.assertRedirects(response, post.get_absolute_url())
        self.assertEqual(post.title, "写给自己的第一篇博客")
        self.assertEqual(post.owner, self.yuqi)
        self.assertTrue(post.text.startswith("第一段内容"))
        self.assertIsNotNone(post.date_added)

    def test_forged_owner_in_post_data_is_ignored(self):
        self.login_as(self.yuqi)
        response = self.client.post(
            reverse("blogs:post_create"),
            {
                "title": "伪造作者的文章",
                "text": "这是一段足够长的正文，用来测试批量赋值是否被阻止。",
                "owner": self.lin.pk,
                "date_added": "2001-01-01 00:00:00",
            },
        )
        self.assertEqual(response.status_code, 302)
        post = BlogPost.objects.get(title="伪造作者的文章")
        self.assertEqual(post.owner, self.yuqi)
        self.assertNotEqual(post.date_added.year, 2001)

    def test_invalid_new_post_shows_errors_and_saves_nothing(self):
        self.login_as(self.yuqi)
        before = BlogPost.objects.count()
        response = self.client.post(reverse("blogs:post_create"), {"title": "短", "text": "太短了"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(BlogPost.objects.count(), before)
        self.assertContains(response, "标题至少需要 2 个字符。")
        self.assertContains(response, "正文至少写 20 个字符")

    # ---- editing posts ----------------------------------------------------
    def test_owner_edit_form_loads_existing_title_and_text(self):
        self.login_as(self.yuqi)
        response = self.client.get(reverse("blogs:post_edit", args=[self.yuqi_post.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "鸢尾花散点图，为什么必须写坐标轴")
        self.assertContains(response, "这是原文的第一段内容")
        self.assertContains(response, "保存修改")
        self.assertTemplateUsed(response, "blogs/post_form.html")

    def test_owner_edit_updates_same_post_only(self):
        self.login_as(self.yuqi)
        original = BlogPost.objects.get(pk=self.yuqi_post.pk)
        before = BlogPost.objects.count()
        new_text = "修改后的第一段内容。\n\n修改后的第二段内容，依然足够长以通过校验。"
        response = self.client.post(
            reverse("blogs:post_edit", args=[self.yuqi_post.pk]),
            {"title": "鸢尾花散点图，后来我终于懂了", "text": new_text},
        )
        self.assertRedirects(response, self.yuqi_post.get_absolute_url())
        self.assertEqual(BlogPost.objects.count(), before)
        updated = BlogPost.objects.get(pk=self.yuqi_post.pk)
        self.assertEqual(updated.title, "鸢尾花散点图，后来我终于懂了")
        self.assertEqual(updated.text, new_text)
        self.assertEqual(updated.owner, self.yuqi)
        self.assertEqual(updated.date_added, original.date_added)

    def test_invalid_edit_keeps_original_post(self):
        self.login_as(self.yuqi)
        response = self.client.post(
            reverse("blogs:post_edit", args=[self.yuqi_post.pk]),
            {"title": "", "text": ""},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "请给这篇文章起个标题。")
        self.assertContains(response, "保存前请先写正文。")
        self.yuqi_post.refresh_from_db()
        self.assertEqual(self.yuqi_post.title, "鸢尾花散点图，为什么必须写坐标轴")
        self.assertTrue(self.yuqi_post.text.startswith("这是原文的第一段内容"))

    def test_owner_sees_edit_link_on_detail_page(self):
        self.login_as(self.yuqi)
        response = self.client.get(self.yuqi_post.get_absolute_url())
        self.assertContains(response, "编辑文章")
        self.assertContains(response, reverse("blogs:post_edit", args=[self.yuqi_post.pk]))

    # ---- another signed-in account is refused ------------------------------
    def test_other_user_get_edit_is_refused_with_403(self):
        self.login_as(self.lin)
        response = self.client.get(reverse("blogs:post_edit", args=[self.yuqi_post.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTemplateUsed(response, "blogs/403.html")
        self.assertContains(response, "这篇文章属于 陈钰淇。", status_code=403)
        self.assertContains(response, "不是作者", status_code=403)
        self.assertNotContains(response, "保存修改", status_code=403)

    def test_other_user_post_edit_is_refused_and_changes_nothing(self):
        self.login_as(self.lin)
        response = self.client.post(
            reverse("blogs:post_edit", args=[self.yuqi_post.pk]),
            {"title": "林晓来过", "text": "这次修改绝不应该进入数据库，一个字也不行，长度足够。"},
        )
        self.assertEqual(response.status_code, 403)
        self.assertContains(response, "林晓来过", status_code=403)
        self.assertContains(response, "已在表单处理前被拒绝", status_code=403)
        self.assertContains(response, "本次没有任何内容被修改", status_code=403)
        self.yuqi_post.refresh_from_db()
        self.assertEqual(self.yuqi_post.title, "鸢尾花散点图，为什么必须写坐标轴")
        self.assertEqual(self.yuqi_post.owner, self.yuqi)
        self.assertEqual(BlogPost.objects.count(), 1)

    def test_other_user_does_not_see_edit_link_on_detail_page(self):
        self.login_as(self.lin)
        response = self.client.get(self.yuqi_post.get_absolute_url())
        self.assertNotContains(response, "编辑文章")

    def test_signed_in_user_can_edit_their_own_post(self):
        lin_post = make_post(self.lin, "林晓的随笔", "林晓自己写的第一段内容，字数足够通过校验。")
        self.login_as(self.lin)
        response = self.client.post(
            reverse("blogs:post_edit", args=[lin_post.pk]),
            {"title": "林晓的随笔（修订）", "text": "林晓修改后的正文内容，长度也足够通过校验。"},
        )
        self.assertRedirects(response, lin_post.get_absolute_url())
        lin_post.refresh_from_db()
        self.assertEqual(lin_post.title, "林晓的随笔（修订）")

    # ---- deleting posts ----------------------------------------------------
    def test_owner_can_delete_own_post_via_post(self):
        self.login_as(self.yuqi)
        url = reverse("blogs:post_delete", args=[self.yuqi_post.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(url)
        self.assertRedirects(response, reverse("blogs:home"))
        self.assertFalse(BlogPost.objects.filter(pk=self.yuqi_post.pk).exists())

    def test_other_user_cannot_delete_post(self):
        self.login_as(self.lin)
        url = reverse("blogs:post_delete", args=[self.yuqi_post.pk])
        self.assertEqual(self.client.get(url).status_code, 403)
        response = self.client.post(url)
        self.assertEqual(response.status_code, 403)
        self.assertTrue(BlogPost.objects.filter(pk=self.yuqi_post.pk).exists())

    # ---- admin -------------------------------------------------------------
    def test_admin_changelist_lists_posts_for_staff(self):
        staff = User.objects.create_superuser("admin", "admin@example.com", "pw-admin-123")
        self.assertTrue(self.client.login(username=staff.username, password="pw-admin-123"))
        response = self.client.get(reverse("admin:blogs_blogpost_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "鸢尾花散点图，为什么必须写坐标轴")
        self.assertContains(response, "陈钰淇")

    def test_admin_add_form_preselects_signed_in_user_as_owner(self):
        staff = User.objects.create_superuser("admin2", "admin2@example.com", "pw-admin2-123")
        self.assertTrue(self.client.login(username=staff.username, password="pw-admin2-123"))
        response = self.client.get(reverse("admin:blogs_blogpost_add"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'<option value="{staff.pk}" selected>')
