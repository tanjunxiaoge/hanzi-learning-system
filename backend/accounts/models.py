from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid


class User(AbstractUser):
    class Role(models.TextChoices):
        PARENT = 'parent', '家长'
        CHILD = 'child', '孩子'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.CHILD)
    parent = models.ForeignKey(
        'self', on_delete=models.CASCADE, null=True, blank=True,
        related_name='children', limit_choices_to={'role': Role.PARENT}
    )
    age = models.PositiveSmallIntegerField(null=True, blank=True)
    grade = models.CharField(max_length=32, blank=True, verbose_name='年级')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    daily_word_limit = models.PositiveSmallIntegerField(default=5, verbose_name='每日学习字数上限')
    daily_test_limit = models.PositiveSmallIntegerField(default=10, verbose_name='每日测试题数上限')

    class Meta:
        db_table = 'users'
        verbose_name = '用户'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.get_role_display()}: {self.username}'
