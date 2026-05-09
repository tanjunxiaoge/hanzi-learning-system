from django.contrib import admin
from .models import HanziLibrary, CustomContent


@admin.register(HanziLibrary)
class HanziLibraryAdmin(admin.ModelAdmin):
    list_display = ['character', 'pinyin', 'level', 'strokes', 'is_custom']
    list_filter = ['level', 'is_custom']
    search_fields = ['character', 'pinyin']


@admin.register(CustomContent)
class CustomContentAdmin(admin.ModelAdmin):
    list_display = ['character', 'parent', 'created_at']
