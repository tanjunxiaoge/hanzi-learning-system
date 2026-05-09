from django.contrib import admin
from .models import LearningRecord


@admin.register(LearningRecord)
class LearningRecordAdmin(admin.ModelAdmin):
    list_display = ['child', 'hanzi', 'mastery_score', 'status',
                    'study_count', 'wrong_count', 'next_review_at']
    list_filter = ['status']
    search_fields = ['child__username', 'hanzi__character']
