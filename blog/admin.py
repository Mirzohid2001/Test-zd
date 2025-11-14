from django.contrib import admin
from blog.models import Post

# Register your models here.
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "status", "created_at", "updated_at")
    list_filter = ("status",)
    search_fields = ("title", "author__email", "author__first_name", "author__last_name")
    list_editable = ("status",)
    list_per_page = 10
    list_max_show_all = 100
    list_max_show_all = 100