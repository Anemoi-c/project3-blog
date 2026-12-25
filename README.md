# 项目三 · 个人博客（陈钰淇）

> 深圳大学人工智能学院 · Python 程序设计课程项目三
> **陈钰淇的数字手记** —— 一个公开阅读、只允许作者本人修改的 Django 个人博客。

![Django](https://img.shields.io/badge/Django-5.2.20-111217?style=flat-square&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10%2B-2B4BFF?style=flat-square&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/tests-43%20passing-DFFF4F?style=flat-square&labelColor=111217)
![Style](https://img.shields.io/badge/theme-Cobalt%20Pop%20neo--brutalist-FF7A45?style=flat-square)

![陈钰淇的个人博客首页](docs/screenshots/02-home-guest.png)

<p align="center"><em>未登录访客看到的公开首页：作者介绍、按时间倒序排列的全部文章、关于我与页脚。</em></p>

---

## 这个博客是什么

这是**陈钰淇**的个人博客：首页介绍作者与写作主题，按日期倒序列出全部文章；所有访客无需登录即可阅读全文。登录后的作者可以发布新文章，并修改自己写下的文章；**只有文章的作者本人**可以编辑或删除，其他已登录账号会被服务端拒绝。

| 作业要求 | 实现位置 |
| --- | --- |
| Django 工程 **`Blog`**、应用 **`blogs`** | `Blog/`、`blogs/` |
| 模型 **`BlogPost`**：`title`、`text`、`date_added`、`owner` | `blogs/models.py` |
| 公开首页：作者介绍、按日期倒序列出全部文章（标题 + 日期）、全文入口 | `blogs/views.py` → `home`，`blogs/templates/blogs/home.html` |
| 公开全文页 | `post_detail`，`post_detail.html` |
| 初始两篇文章由后台录入 | Django Admin 注册 + `seed_demo` 可复现数据 |
| **新建文章**表单：只填标题和正文；保存时作者自动为当前登录用户 | `post_create`，`BlogPostForm` |
| **编辑文章**表单：预填原标题和正文；保存时更新同一篇文章 | `post_edit`，`BlogPostForm` |
| 访客可读，但新建 / 编辑需要登录 | 所有写操作视图均有 `@login_required` |
| 其他账号编辑作者文章被拒绝，且不处理表单 | 视图在绑定表单**之前**校验属主，返回 403 页面 |
| 源码、依赖、本地运行说明 | 本仓库 + `requirements.txt` + 本 README |
| 自动化测试 | `blogs/tests.py` —— **43 项全部通过** |

超出要求的小补充：仅作者可用的删除功能（确认页 + 仅接受 POST）、自定义 403 / 404 页面、响应式布局、可访问性细节，以及三套手绘内联 SVG 封面（不依赖外部图片）。

---

## 原创视觉：Cobalt Pop（与课程 PPT 示例完全不同）

课程 PPT 的参考图是暖米色底、森林绿、衬线字体的杂志风。本项目没有沿用，而是从零设计了一套 **新粗野主义（neo-brutalist）** 主题：

- **冷调网格纸底** `#EEF0F6`，钴蓝 `#2B4BFF`、荧光黄 `#DFFF4F`、橘橙 `#FF7A45`、粉 `#FFB6D9` 的高饱和撞色；
- **2px 纯黑描边 + 硬投影**、切角卡片与按键按压位移，不用柔和阴影和圆润药丸按钮；
- **粗黑体中文 + Space Grotesk（英文/数字）+ JetBrains Mono（日期、标签、代码）**，完全不用衬线字体；
- 首页主视觉是 **`whoami.json` 代码卡片 + "CYQ" 钴蓝名牌 + 荧光黄圆形徽章**，而不是 PPT 里的拱形插画和便签纸；
- 滚动关键词条、`NOW / 近况` 蓝色卡片、黑色关于区与巨型描边“陈钰淇”字样；
- 三套重新绘制的粗描边 SVG 封面（鸢尾花散点图、校园小屋、终端写作窗口），风格统一在 Cobalt Pop 里；
- 全站中文界面与中文示例文章，字体文件（Space Grotesk、JetBrains Mono）自托管；中文字体使用系统黑体回退（PingFang SC / Microsoft YaHei / Noto Sans SC），运行时不请求任何 CDN。

样式集中在 `blogs/static/blogs/css/site.css`，模板在 `blogs/templates/`，封面 SVG 在 `blogs/templates/blogs/_cover.html`。

---

## 运行证据

所有截图均由真实 Django 服务 + Chrome（Playwright 驱动）采集，保存在 `docs/screenshots/`。

<table>
<tr>
<td width="50%" valign="top">
<img src="docs/screenshots/09-edit-saved.png" alt="陈钰淇登录后保存文章修改的页面">
<p align="center"><strong>作者保存修改。</strong> 陈钰淇把标题改为《把话写下来：Django 教我的三堂所有权课》，页面提示“修改已保存”，链接与发布日期保持不变。</p>
</td>
<td width="50%" valign="top">
<img src="docs/screenshots/10-lin-refused-card.png" alt="林晓尝试编辑陈钰淇文章时的 403 拒绝页">
<p align="center"><strong>另一账号被拒绝。</strong> 林晓打开陈钰淇文章的编辑地址，服务端返回 HTTP 403：当前登录 @lin ≠ 文章作者 @yuqi，数据未改。</p>
</td>
</tr>
</table>

| 截图 | 内容 |
| --- | --- |
| `01-admin-posts.png` | Django Admin 中文后台的文章列表（作者均显示“陈钰淇”） |
| `02-home-guest.png` | 未登录访客看到的完整公开首页（发布并编辑第三篇后的最终状态） |
| `02b-home-hero.png` | 首页主视觉区域：`你好，我是陈钰淇。` 与 `whoami.json` 卡片 |
| `03-home-posts.png` | 首页文章区特写：3 篇文章按日期倒序，含标题、日期、标签与“阅读全文” |
| `04-post-detail-guest.png` | 访客视角的文章全文页（无需登录，不显示编辑按钮） |
| `05-login-required.png` / `05-login-required-card.png` | 访客访问 `/posts/new/` 被重定向到登录页并提示需要作者身份 |
| `06-new-post-form.png` | 陈钰淇填写“写文章”表单（只有标题和正文两个字段） |
| `07-published.png` / `07-published-full.png` | 发布成功后的文章页：提示“发布成功！”，作者自动为陈钰淇 |
| `08-edit-form.png` | 编辑表单预填原标题《Django 教我的三件事：写给自己的网站》与正文 |
| `09-edit-saved.png` / `09-edit-saved-full.png` | 保存后：提示“修改已保存”，标题已更新为《把话写下来：Django 教我的三堂所有权课》 |
| `10-lin-refused.png` / `10-lin-refused-card.png` | 林晓视角的 403 页面（顶栏显示“林晓”，卡片显示 @lin ≠ @yuqi） |
| `11-mobile-home.png` / `12-mobile-post.png` | 390px 宽度下的移动端首页与文章页，无横向滚动 |

### 访问规则

| 谁 | 操作 | 结果 |
| --- | --- | --- |
| 访客（未登录） | 打开 `/`、阅读任意文章 | ✅ 全部公开；右上角只显示“登录” |
| 访客 | 访问 `/posts/new/`、`/posts/<id>/edit/`、`/posts/<id>/delete/` | ↪️ 重定向到登录页并带 `?next=…`，不产生任何修改 |
| 陈钰淇（`yuqi`，作者） | 发布新文章 | ✅ 新记录，`owner = 陈钰淇`，显示在首页最前 |
| 陈钰淇（`yuqi`，作者） | 修改自己文章的标题 | ✅ 更新同一条记录；发布日期与 URL 不变 |
| 林晓（`lin`，另一账号） | 打开或 POST 陈钰淇文章的编辑地址 | ⛔ HTTP 403，提示“这篇文章属于 陈钰淇。”；数据库不变 |
| 任一已登录作者 | 编辑 / 删除自己写的文章 | ✅ 允许 |

浏览器演示还验证了**伪造 POST**：林晓在已登录状态下直接向编辑地址提交 `title=林晓来过`，同样返回 403，页面显示提交的标题“已在表单处理前被拒绝”，文章标题保持为陈钰淇修改后的版本。自动化测试中也包含这一用例。

---

## 页面流程

```
首页  /                                  （公开）
  ├─ 主视觉：你好，我是陈钰淇。 + whoami.json 卡片
  ├─ 关键词滚动条
  ├─ 最新文章：最新一篇精选卡 + 其余文章卡片（奇数篇补 NOW / 近况卡）
  ├─ 阅读全文 ─────────────────────────► 文章全文  /posts/<id>/      （公开）
  └─ 关于我（黑色区块）                         ├─ 作者登录后：显示“编辑文章 / 删除”
                                               └─ 其他人：不显示编辑入口
登录  /accounts/login/?next=…                （只有写操作才需要）
  ├─ 没有账号的访客：不开放注册，账号由作者在 /admin/ 创建
  └─ 登录成功：跳回 next 指定的页面（或首页）
                                               │
新建  /posts/new/        （需登录）             │ 编辑  /posts/<id>/edit/   （需登录）
  只填：标题 + 正文                              ├─ 先比较 post.owner_id 与 request.user.pk
  保存：owner = 当前登录用户                      ├─ 不是作者 → 403 拒绝页（表单不绑定、不保存）
  跳转到新文章页                                  └─ 是作者 → 预填标题/正文 → 更新同一行 → 跳回原文章
```

| URL | 视图 | 访问要求 |
| --- | --- | --- |
| `/` | `blogs.views.home` | 公开 |
| `/posts/<int:pk>/` | `blogs.views.post_detail` | 公开 |
| `/posts/new/` | `blogs.views.post_create` | 需登录 |
| `/posts/<int:pk>/edit/` | `blogs.views.post_edit` | 需登录 **且是文章作者** |
| `/posts/<int:pk>/delete/` | `blogs.views.post_delete` | 需登录 **且是文章作者** |
| `/accounts/login/`、`/accounts/logout/` | Django 认证视图（自定义登录模板与样式） | 公开 / 登出仅接受 POST |
| `/admin/` | Django Admin（已注册 `BlogPost`，中文界面） | 工作人员 |

---

## 关键实现

### 模型（`blogs/models.py`）

```python
class BlogPost(models.Model):
    title = models.CharField("标题", max_length=200)
    text = models.TextField("正文")
    date_added = models.DateTimeField("发布时间", auto_now_add=True, db_index=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name="blog_posts", verbose_name="作者")

    class Meta:
        ordering = ["-date_added", "-pk"]   # 最新文章在最前
```

- `date_added` 在创建时自动写入，编辑不会改变它；`owner` 关联 Django 用户。
- 摘要 `excerpt`（84 字截断）、段落 `paragraphs`、阅读时长 `reading_minutes`（按中文 300 字/分钟估算）、标签 `tag` 与封面变体 `cover_variant` 都由这四个存储字段派生，不额外占用数据库列。
- 标签规则（中英文关键词）：`Web 笔记`、`Python 笔记`、`校园生活`、`读书随笔`。

### 表单只接受标题和正文（`blogs/forms.py`）

```python
class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ["title", "text"]          # 不包含 owner、date_added
```

标题去空白后至少 2 个字符，正文至少 20 个字符。即使有人手动在 POST 里加入 `owner=2` 或 `date_added=2001-01-01`，也不会生效——这一点有专门的自动化测试。

### 新建：作者由服务端指定（`blogs/views.py`）

```python
@login_required
def post_create(request):
    if request.method == "POST":
        form = BlogPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user     # 作者由服务器写入，不来自表单
            post.save()
            messages.success(request, "发布成功！文章已出现在首页，所有访客都能阅读。")
            return redirect(post)
    else:
        form = BlogPostForm()
    return render(request, "blogs/post_form.html", {"form": form, "mode": "create", "post": None})
```

### 编辑：先校验属主，再绑定表单（`blogs/views.py`）

```python
@login_required
def post_edit(request, pk):
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=pk)

    # 关键：在创建/绑定表单之前校验，非作者既看不到表单也无法通过 POST 修改
    if post.owner_id != request.user.pk:
        return _refuse_change(request, post, "edit")   # 渲染 403 页面，status=403

    if request.method == "POST":
        form = BlogPostForm(request.POST, instance=post)
        if form.is_valid():
            updated = form.save()                      # 更新同一主键，日期与 URL 不变
            messages.success(request, "修改已保存。访客看到的已经是更新后的版本。")
            return redirect(updated)
    else:
        form = BlogPostForm(instance=post)
    return render(request, "blogs/post_form.html", {"form": form, "mode": "edit", "post": post})
```

`blogs/templates/blogs/403.html` 会把“当前登录账号”与“文章作者”并排对比，并明确告知“本次没有任何内容被修改”。模板里隐藏“编辑文章”按钮只是体验优化，真正的权限控制始终在视图里。

### 模板与前端

- `base.html`：粘性导航、消息提示、页脚、内联 SVG 图标。
- `home.html`：主视觉、关键词条、精选卡 + 文章网格 + NOW 卡片、黑色关于区。
- `post_detail.html`：全文、作者名片、更多文章、访客/作者不同的侧栏提示。
- `post_form.html`：新建与编辑共用；按钮文字与提示随 `mode` 切换。
- `403.html` / `404.html` / `post_confirm_delete.html` / `registration/login.html`。
- `site.css`：完整 Cobalt Pop 主题；断点 1080 / 920 / 780 / 600 px；尊重 `prefers-reduced-motion`。
- `site.js`：关闭提示条、标题字数统计、正文中文字数统计、文本框随内容自动增高、`aria-invalid`。**禁用 JavaScript 时站点仍可正常阅读和提交。**

---

## 目录结构

```
project3-blog/
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── .gitattributes
├── Blog/                            # Django 工程
│   ├── settings.py                  # LANGUAGE_CODE="zh-hans"，TIME_ZONE="Asia/Shanghai"
│   ├── urls.py
│   ├── asgi.py / wsgi.py
├── blogs/                           # 博客应用
│   ├── models.py                    # BlogPost + 派生属性
│   ├── forms.py                     # BlogPostForm、StyledAuthenticationForm
│   ├── views.py                     # 首页、详情、新建、编辑、删除、403/404
│   ├── urls.py
│   ├── admin.py                     # 中文后台，新增时作者预选为当前管理员
│   ├── apps.py
│   ├── tests.py                     # 43 项自动化测试
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   └── 0002_alter_blogpost_options_alter_blogpost_date_added_and_more.py
│   ├── management/commands/seed_demo.py
│   ├── templates/
│   │   ├── blogs/                   # base, home, post_detail, post_form, 403, 404...
│   │   └── registration/login.html
│   └── static/blogs/
│       ├── css/site.css
│       ├── js/site.js
│       ├── img/favicon.svg
│       └── fonts/                   # Space Grotesk + JetBrains Mono（自托管）
└── docs/screenshots/                # 17 张运行截图
```

---

## 本地运行

环境要求：**Python 3.10+**（开发与测试使用 Python 3.13.14）与 **Django 5.2.20**；数据库为 SQLite，无需安装数据库服务。

```bash
git clone https://github.com/Anemoi-c/project3-blog.git
cd project3-blog

# 1. 创建并激活虚拟环境
python -m venv .venv
# Windows PowerShell:  .venv\Scripts\Activate.ps1
# Windows Git Bash:    source .venv/Scripts/activate
# macOS / Linux:       source .venv/bin/activate

# 2. 安装依赖
python -m pip install -r requirements.txt

# 3. 建库并迁移
python manage.py migrate

# 4. 创建演示账号与两篇中文初始文章（可重复运行，不会重复创建）
python manage.py seed_demo

# 5. 启动开发服务器
python manage.py runserver
```

打开 **<http://127.0.0.1:8000/>** 即可。

### 演示账号

`seed_demo` 创建以下两个账号（密码相同，仅用于本地演示与批改，请勿用于真实账号）：

| 用户名 | 密码 | 姓名 | 角色 |
| --- | --- | --- | --- |
| `yuqi` | `notebook123` | 陈钰淇 | 超级用户 / 博客作者；可登录后台、发布和编辑自己的文章 |
| `lin` | `notebook123` | 林晓 | 普通注册用户；用来演示“另一账号编辑陈钰淇的文章被 403 拒绝” |

`seed_demo` 生成的两篇初始文章：

1. 《鸢尾花散点图，为什么必须写坐标轴》（Python 笔记，约 4 天前，10:15）
2. 《第一次在校园里慢走拍照》（校园生活，约 9 天前，16:40）

两篇文章的日期按运行命令的当天往前推算，因此首页会显示两个不同日期；登录 `yuqi` 后再发布一篇，就能看到最新的第 3 篇排在最前。

### 手工创建（不运行 `seed_demo` 时）

```bash
python manage.py migrate
python manage.py createsuperuser        # 创建 yuqi，姓名填“陈钰淇”
python manage.py runserver
```

1. 打开 <http://127.0.0.1:8000/admin/>，以 `yuqi` 登录；
2. 在“认证和授权 → 用户 → 增加”中创建普通用户 `lin`（姓名“林晓”，可不给任何权限）；
3. 在“博客文章 → 文章 → 增加文章”中录入两篇文章。**作者**字段会自动预选当前登录的陈钰淇，填写标题与正文后保存即可；
4. 退出后打开 <http://127.0.0.1:8000/>，无需登录即可看到两篇文章及其日期。

### 可选环境变量

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | `settings.py` 中的开发密钥 | 生产环境务必替换 |
| `DJANGO_DEBUG` | `1` | 设为 `0` 关闭调试（同时启用自定义 403/404） |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1],testserver` | 逗号分隔的额外主机名 |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | 空 | 逗号分隔的可信来源，如 `https://example.com` |

---

## 自动化测试

```bash
python manage.py test
```

```
Found 43 test(s).
System check identified no issues (0 silenced).
Ran 43 tests in ~9s
OK
```

| 测试类 | 数量 | 覆盖内容 |
| --- | --- | --- |
| `BlogPostModelTests` | 11 | 字段保存、`owner_name` 回退、按时间倒序、段落切分、摘要截断、中文标签与封面、阅读时长、Admin 注册、级联删除 |
| `PublicPagesTests` | 6 | 首页公开与作者介绍、全部文章标题/日期/链接、排序、访客不出现写文章控件、全文页公开、404 |
| `WriteAndPermissionTests` | 26 | 登录/登出、`next` 跳转、错误密码提示、访客新建/编辑/删除拦截（GET+POST）、作者发布、伪造 `owner`/`date_added` 被忽略、表单校验、编辑预填、同一记录更新、非法编辑不破坏原文、**林晓对陈钰淇文章的 GET 与伪造 POST 均返回 403 且数据不变**、作者编辑/删除自己的文章、Admin 列表与作者预选 |

---

## 说明与局限

- 使用 **SQLite + Django 开发服务器**，面向课程作业的本地运行与批改，不是生产部署；
- **不开放注册**：账号由作者在 Django Admin 创建，与“用两个账号和一个未登录会话验证规则”的作业设定一致；
- 正文为**纯文本**（自动转义 + 保留换行），不支持富文本/HTML，避免不必要的安全风险；
- 标签和封面由标题、正文关键词派生，因此 `BlogPost` 的数据表结构严格保持 `title / text / date_added / owner` 四列；
- 演示密码 `notebook123` 写在 README 中仅为方便批改，请勿复用；
- 视觉主题、示例文章、文案与截图均为本项目原创，未复用课程 PPT 的版式、配色或人物设定。
