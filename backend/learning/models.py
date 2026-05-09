from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class LearningRecord(models.Model):
    class Status(models.TextChoices):
        LEARNING = 'learning', '学习中'
        REVIEW = 'review', '待复习'
        MASTERED = 'mastered', '已掌握'

    child = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='learning_records')
    hanzi = models.ForeignKey('hanzi_library.HanziLibrary', on_delete=models.CASCADE, related_name='learning_records')
    mastery_score = models.PositiveSmallIntegerField(
        default=0, validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name='掌握度'
    )
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.LEARNING, verbose_name='状态'
    )
    study_count = models.PositiveIntegerField(default=0, verbose_name='学习次数')
    wrong_count = models.PositiveIntegerField(default=0, verbose_name='错误次数')
    consecutive_correct = models.PositiveSmallIntegerField(default=0, verbose_name='连续正确次数')
    last_tested_at = models.DateTimeField(null=True, blank=True, verbose_name='最后测试时间')
    next_review_at = models.DateTimeField(null=True, blank=True, verbose_name='下次复习时间')
    last_review_interval = models.PositiveIntegerField(default=0, verbose_name='上次复习间隔(天)')
    ease_factor = models.FloatField(default=2.5, verbose_name='难度系数(SM-2)')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'learning_record'
        verbose_name = '学习台账'
        verbose_name_plural = verbose_name
        unique_together = ['child', 'hanzi']
        indexes = [
            models.Index(fields=['child', 'status']),
            models.Index(fields=['child', 'next_review_at']),
            models.Index(fields=['child', 'mastery_score']),
        ]

    def __str__(self):
        return f'{self.child.username} - {self.hanzi.character} [{self.get_status_display()}]'

    def update_status_by_score(self):
        """根据掌握度自动更新状态"""
        if self.mastery_score >= 85:
            self.status = self.Status.MASTERED
        elif self.mastery_score < 60:
            self.status = self.Status.REVIEW
        else:
            self.status = self.Status.LEARNING
        self.save(update_fields=['status'])
