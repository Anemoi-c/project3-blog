"""Forms for creating and editing blog posts."""

from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import BlogPost


class StyledAuthenticationForm(AuthenticationForm):
    """Django's secure login form with our own input styling."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "用户名"
        self.fields["password"].label = "密码"
        self.fields["username"].widget.attrs.update(
            {
                "class": "field-input",
                "placeholder": "输入用户名",
                "autocomplete": "username",
                "autocapitalize": "none",
                "spellcheck": "false",
                "autofocus": True,
            }
        )
        self.fields["password"].widget.attrs.update(
            {
                "class": "field-input",
                "placeholder": "输入密码",
                "autocomplete": "current-password",
            }
        )


class BlogPostForm(forms.ModelForm):
    """Only title and text are editable.

    `owner` and `date_added` are deliberately excluded so a visitor cannot
    assign a post to somebody else or back-date it through POST data.
    """

    class Meta:
        model = BlogPost
        fields = ["title", "text"]
        labels = {
            "title": "标题",
            "text": "正文",
        }
        help_texts = {
            "title": "具体一点、真诚一点——读者第一眼看到的就是它。",
            "text": "纯文本。段落之间空一行；单个换行也会保留。",
        }
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "field-input",
                    "placeholder": "例如：第一次在校园里慢走拍照",
                    "autocomplete": "off",
                    "maxlength": 200,
                    "data-count-target": "title-counter",
                }
            ),
            "text": forms.Textarea(
                attrs={
                    "class": "field-input field-textarea",
                    "rows": 14,
                    "placeholder": "从一个具体的瞬间开始写……\n\n段落之间空一行。",
                    "spellcheck": "true",
                    "data-count-target": "text-counter",
                }
            ),
        }
        error_messages = {
            "title": {"required": "请给这篇文章起个标题。"},
            "text": {"required": "保存前请先写正文。"},
        }

    def clean_title(self):
        title = " ".join(self.cleaned_data["title"].split())
        if len(title) < 2:
            raise forms.ValidationError("标题至少需要 2 个字符。")
        return title

    def clean_text(self):
        text = self.cleaned_data["text"].replace("\r\n", "\n").replace("\r", "\n").strip()
        if len(text) < 20:
            raise forms.ValidationError("正文至少写 20 个字符，让读者有内容可读。")
        return text
