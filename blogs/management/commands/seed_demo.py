"""Create the two demo accounts and the two opening posts.

Usage:  python manage.py seed_demo

The two posts are added the same way an administrator would add them in the
Django admin; this command only makes the starting state reproducible.
"""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from blogs.models import BlogPost

DEMO_PASSWORD = "notebook123"

POSTS = [
    {
        "title": "My first campus photo walk",
        "days_ago": 9,
        "hour": 16,
        "minute": 40,
        "text": (
            "I left the library at four, when the light turns the colour of weak tea and every window "
            "looks worth photographing. I had no plan and only my phone, which turned out to be the "
            "right amount of equipment.\n\n"
            "The first stop was the path behind the teaching building, where the trees lean towards "
            "each other like they are sharing a secret. I took a photograph of the pavement, of a "
            "bicycle leaning against a wall, and of the way the sun made a long rectangle on the steps. "
            "None of it was important, and all of it felt worth keeping.\n\n"
            "I walked past the sports field and then looped around the small lake. A group of students "
            "was rehearsing something in the gazebo, and someone was feeding the fish. I did not ask "
            "for a photograph; I just wrote a line in my notebook and kept walking.\n\n"
            "By the time I got back to my room, the sky had gone pink. I did not come home with a great "
            "photograph. I came home with the reminder that the campus is different when you walk it "
            "without a destination, and that a slow hour can be a kind of note-taking too."
        ),
    },
    {
        "title": "Why my iris chart needed labels",
        "days_ago": 4,
        "hour": 10,
        "minute": 15,
        "text": (
            "I made my first iris scatter plot with two columns of numbers and a lot of hope. The dots "
            "looked tidy, but a friend leaned in and asked the question I had been avoiding: “What does "
            "either axis actually measure?”\n\n"
            "The honest answer was that I knew — petal length and petal width, in centimetres — and I "
            "had simply forgotten that a chart has to say so out loud. I added the axis labels first, "
            "then a small legend for the three flower groups. Suddenly the blue cluster at the bottom "
            "left was not just “the small ones”; it was Setosa, with short, narrow petals.\n\n"
            "I also stopped trusting my eyes for the overlap. A tiny label on the x-axis, a unit in "
            "brackets, and one sentence under the figure did more for the story than another hour of "
            "colour tweaking. The plot was never the problem. The missing words were.\n\n"
            "The lesson I keep in the margin: a plot is a sentence, not a decoration. Axes, units and a "
            "legend are the grammar. If a reader has to ask what they are looking at, the chart is not "
            "finished yet."
        ),
    },
]


class Command(BaseCommand):
    help = "Create demo users (mina, kai) and two opening blog posts. Safe to run more than once."

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()

        mina, _ = User.objects.get_or_create(username="mina")
        mina.first_name = "Mina"
        mina.last_name = "Lin"
        mina.email = "mina@example.com"
        mina.is_staff = True
        mina.is_superuser = True
        mina.set_password(DEMO_PASSWORD)
        mina.save()

        kai, _ = User.objects.get_or_create(username="kai")
        kai.first_name = "Kai"
        kai.last_name = ""
        kai.email = "kai@example.com"
        kai.is_staff = False
        kai.is_superuser = False
        kai.set_password(DEMO_PASSWORD)
        kai.save()

        now = timezone.now().replace(second=0, microsecond=0)
        created_count = 0
        for item in POSTS:
            post, created = BlogPost.objects.get_or_create(
                title=item["title"],
                defaults={"owner": mina, "text": item["text"]},
            )
            if created:
                # auto_now_add ignores an explicit value on create, so the
                # display dates are set with a queryset update instead.
                stamp = timezone.localtime(now - timedelta(days=item["days_ago"]))
                stamp = stamp.replace(hour=item["hour"], minute=item["minute"], second=0, microsecond=0)
                BlogPost.objects.filter(pk=post.pk).update(date_added=stamp)
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo data ready: users mina (superuser) and kai, password “{DEMO_PASSWORD}”. "
                f"{created_count} new post(s) created; {BlogPost.objects.count()} post(s) in total."
            )
        )
