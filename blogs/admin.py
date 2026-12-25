from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "owner_display", "date_added")
    list_filter = ("owner", "date_added")
    search_fields = ("title", "text", "owner__username", "owner__first_name")
    date_hierarchy = "date_added"
    ordering = ("-date_added",)
    list_per_page = 20
    readonly_fields = ("date_added",)
    fields = ("title", "owner", "text", "date_added")

    @admin.display(description="Owner", ordering="owner__username")
    def owner_display(self, obj):
        return obj.owner_name

    def get_changeform_initial_data(self, request):
        """Pre-select the signed-in administrator as the author of a new post."""
        initial = super().get_changeform_initial_data(request)
        initial.setdefault("owner", request.user.pk)
        return initial

    def save_model(self, request, obj, form, change):
        if not obj.owner_id:
            obj.owner = request.user
        super().save_model(request, obj, form, change)


admin.site.site_header = "Mina's Notebook · Administration"
admin.site.site_title = "Notebook Admin"
admin.site.index_title = "Posts, authors and site settings"
