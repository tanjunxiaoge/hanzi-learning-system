from django.contrib import admin
from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'role', 'age', 'grade', 'parent', 'date_joined']
    list_filter = ['role', 'grade']
    search_fields = ['username']
