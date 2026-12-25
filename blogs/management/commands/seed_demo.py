"""Create the two demo accounts and the two opening Chinese posts.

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
        "title": "第一次在校园里慢走拍照",
        "days_ago": 9,
        "hour": 16,
        "minute": 40,
        "text": (
            "下午四点，我从图书馆出来，天色像被水冲淡的橘子汽水，每一扇窗都让人想举起手机。"
            "我没有路线，也没有带相机，只有一部手机——后来发现，这已经是最好的装备。\n\n"
            "第一站是教学楼后面的小路。两排树的枝叶向中间靠拢，像在交换一个只有它们知道的秘密。"
            "我拍了地面上的光斑，拍了靠在墙边的自行车，也拍了夕阳落在台阶上留下的那块长方形暖色。"
            "它们都不重要，却都值得留下。\n\n"
            "绕过操场，我又沿着湖边慢慢走了一圈。亭子里有人排练节目，有人蹲在岸边喂鱼。"
            "我没有上前打扰，只在备忘录里写了一行字，然后继续往前走。\n\n"
            "回到宿舍时，天已经变成粉色。我没有拍出一张了不起的照片，但带回了一个提醒："
            "不赶路的时候，校园会变得很不一样；而慢慢走过的一小时，本身也是一种记录。"
        ),
    },
    {
        "title": "鸢尾花散点图，为什么必须写坐标轴",
        "days_ago": 4,
        "hour": 10,
        "minute": 15,
        "text": (
            "我用两列数字做出了人生第一张鸢尾花散点图，配色也调得很满意。室友凑过来看了一眼，"
            "问了一个我一直回避的问题：“所以横轴和纵轴分别是什么？”\n\n"
            "我很诚实地回答：我知道，是花瓣长度和花瓣宽度，单位是厘米——只是忘了在图里写出来。"
            "于是我补上坐标轴标题，又给三个品种加了图例。原本左下角那团蓝色小点，突然不再只是"
            "“比较小的那些”，而是花瓣又短又窄的山鸢尾；右上方舒展的橙色与绿色，也各自有了名字。\n\n"
            "我原本还想靠颜色强调重叠区域，后来发现，横轴上的一个小刻度、单位括号里的一行字，"
            "比再调半小时配色更有用。图本身没有错，缺的是把话说清楚的文字。\n\n"
            "从那以后，我在笔记边角给自己留了一句话：图表是一句话，不是装饰；坐标轴、单位和图例"
            "是它的语法。如果读者还要追问“这画的是什么”，这张图就还没有画完。"
        ),
    },
]


class Command(BaseCommand):
    help = "创建演示账号 yuqi、lin 与两篇中文初始文章；可重复运行，不会产生重复数据。"

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()

        yuqi, _ = User.objects.get_or_create(username="yuqi")
        yuqi.first_name = "陈钰淇"
        yuqi.last_name = ""
        yuqi.email = "yuqi@example.com"
        yuqi.is_staff = True
        yuqi.is_superuser = True
        yuqi.set_password(DEMO_PASSWORD)
        yuqi.save()

        lin, _ = User.objects.get_or_create(username="lin")
        lin.first_name = "林晓"
        lin.last_name = ""
        lin.email = "lin@example.com"
        lin.is_staff = False
        lin.is_superuser = False
        lin.set_password(DEMO_PASSWORD)
        lin.save()

        now = timezone.now().replace(second=0, microsecond=0)
        created_count = 0
        for item in POSTS:
            post, created = BlogPost.objects.get_or_create(
                title=item["title"],
                defaults={"owner": yuqi, "text": item["text"]},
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
                f"演示数据已就绪：账号 yuqi（超级用户，陈钰淇）与 lin（林晓），密码 “{DEMO_PASSWORD}”。"
                f"本次新建 {created_count} 篇文章，当前共 {BlogPost.objects.count()} 篇。"
            )
        )
