"""Forms for creating and editing blog posts."""

from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import BlogPost


class StyledAuthenticationForm(AuthenticationForm):
    """Django's secure login form with our own input styling."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {
                "class": "field-input",
                "placeholder": "Your username",
                "autocomplete": "username",
                "autocapitalize": "none",
                "spellcheck": "false",
                "autofocus": True,
            }
        )
        self.fields["password"].widget.attrs.update(
            {
                "class": "field-input",
                "placeholder": "Your password",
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
            "title": "Title",
            "text": "Post text",
        }
        help_texts = {
            "title": "Keep it specific and honest — it is the first thing readers see.",
            "text": "Plain text. Leave a blank line between paragraphs; single line breaks are kept too.",
        }
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "field-input",
                    "placeholder": "e.g. Why my iris chart needed labels",
                    "autocomplete": "off",
                    "maxlength": 200,
                    "data-count-target": "title-counter",
                }
            ),
            "text": forms.Textarea(
                attrs={
                    "class": "field-input field-textarea",
                    "rows": 14,
                    "placeholder": "Start with the story…\n\nLeave a blank line between paragraphs.",
                    "spellcheck": "true",
                    "data-count-target": "text-counter",
                }
            ),
        }
        error_messages = {
            "title": {"required": "Please give this post a title."},
            "text": {"required": "Please write the post before saving."},
        }

    def clean_title(self):
        title = " ".join(self.cleaned_data["title"].split())
        if len(title) < 3:
            raise forms.ValidationError("The title needs at least 3 characters.")
        return title

    def clean_text(self):
        text = self.cleaned_data["text"].replace("\r\n", "\n").replace("\r", "\n").strip()
        if len(text) < 20:
            raise forms.ValidationError("Write at least 20 characters so readers have something to read.")
        return text
