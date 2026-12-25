"""Database models for the blogs app."""

import math
import re

from django.conf import settings
from django.db import models
from django.urls import reverse


class BlogPost(models.Model):
    """A single article written by one registered user."""

    title = models.CharField("标题", max_length=200)
    text = models.TextField("正文")
    date_added = models.DateTimeField("发布时间", auto_now_add=True, db_index=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blog_posts",
        verbose_name="作者",
    )

    class Meta:
        ordering = ["-date_added", "-pk"]
        verbose_name = "文章"
        verbose_name_plural = "文章"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("blogs:post_detail", args=[self.pk])

    @property
    def owner_name(self):
        """Full name when available, otherwise the username."""
        return self.owner.get_full_name().strip() or self.owner.username

    @property
    def initials(self):
        """One-character avatar: last character for Chinese names, initials otherwise."""
        name = self.owner_name
        if re.search(r"[\u4e00-\u9fff]", name):
            return name[-1]
        parts = name.split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return name[:2].upper()

    @property
    def paragraphs(self):
        """Split the plain-text body into paragraphs.

        Blank lines separate paragraphs. If the author did not leave any blank
        line, each non-empty line becomes its own paragraph instead.
        """
        raw = self.text.replace("\r\n", "\n").replace("\r", "\n").strip()
        blocks = [b.strip() for b in re.split(r"\n\s*\n", raw) if b.strip()]
        if len(blocks) == 1 and "\n" in blocks[0]:
            blocks = [line.strip() for line in blocks[0].split("\n") if line.strip()]
        return blocks

    @property
    def excerpt(self):
        """A card teaser in Chinese, cut at 84 characters with an ellipsis."""
        flat = " ".join(self.text.split())
        limit = 84
        if len(flat) <= limit:
            return flat
        clipped = flat[:limit].rstrip("，。；：、,.;:!?—-")
        return clipped + "…"

    @property
    def reading_minutes(self):
        """Chinese reads ~300 characters a minute, Latin ~200 words a minute."""
        cjk = len(re.findall(r"[\u4e00-\u9fff]", self.text))
        latin_words = len(re.findall(r"[A-Za-z0-9]+", self.text))
        return max(1, math.ceil(cjk / 300 + latin_words / 200))

    @property
    def tag(self):
        """A light-weight label derived from the title and body (no extra column)."""
        haystack = f"{self.title} {self.text}".lower()
        groups = (
            ("Web 笔记", ("django", "表单", "视图", "模型", "属主", "所有权", "owner", "csrf", "权限")),
            ("Python 笔记", ("python", "散点图", "鸢尾花", "matplotlib", "坐标轴", "图表", "numpy")),
            ("校园生活", ("校园", "散步", "拍照", "图书馆", "教学楼", "宿舍", "湖边", "食堂")),
            ("读书随笔", ("读书", "阅读", "小说", "书单", "散文")),
        )
        for label, keywords in groups:
            if any(word in haystack for word in keywords):
                return label
        return "随笔"

    @property
    def cover_variant(self):
        """Which editorial illustration represents this post."""
        return {
            "Python 笔记": "chart",
            "校园生活": "campus",
        }.get(self.tag, "ink")
