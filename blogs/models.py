"""Database models for the blogs app."""

import math
import re

from django.conf import settings
from django.db import models
from django.urls import reverse


class BlogPost(models.Model):
    """A single article written by one registered user."""

    title = models.CharField("title", max_length=200)
    text = models.TextField("text")
    date_added = models.DateTimeField("date added", auto_now_add=True, db_index=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blog_posts",
        verbose_name="owner",
    )

    class Meta:
        ordering = ["-date_added", "-pk"]
        verbose_name = "blog post"
        verbose_name_plural = "blog posts"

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
        name = self.owner_name.split()
        if len(name) >= 2:
            return (name[0][0] + name[-1][0]).upper()
        return self.owner_name[:2].upper()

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
        """A card teaser, cut at a word boundary rather than mid-word."""
        flat = " ".join(self.text.split())
        limit = 165
        if len(flat) <= limit:
            return flat
        clipped = flat[:limit].rsplit(" ", 1)[0].rstrip(" ,;:.!?—–-")
        return clipped + "…"

    @property
    def reading_minutes(self):
        words = len(re.findall(r"\S+", self.text))
        return max(1, math.ceil(words / 200))

    @property
    def tag(self):
        """A light-weight label derived from the content (no extra DB field)."""
        haystack = f"{self.title} {self.text}".lower()
        groups = (
            ("Web notes", ("django", "form", "forms", "view", "views", "model", "models", "owner", "login", "permission")),
            ("Python notes", ("python", "chart", "charts", "matplotlib", "iris", "plot", "plots", "numpy")),
            ("Campus life", ("campus", "walk", "library", "shenzhen", "photo", "classroom")),
            ("Reading", ("book", "books", "reading", "essay", "novel")),
        )
        for label, keywords in groups:
            pattern = r"\b(?:" + "|".join(keywords) + r")\b"
            if re.search(pattern, haystack):
                return label
        return "Field notes"

    @property
    def cover_variant(self):
        """Which editorial illustration represents this post."""
        return {
            "Python notes": "chart",
            "Campus life": "campus",
        }.get(self.tag, "ink")
