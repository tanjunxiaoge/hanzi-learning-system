from django.db import models


class HanziLibrary(models.Model):
    class Level(models.IntegerChoices):
        KINDERGARTEN = 1, '幼儿园'
        GRADE_1 = 2, '一年级'
        GRADE_2 = 3, '二年级'

    character = models.CharField(max_length=1, unique=True, verbose_name='汉字')
    pinyin = models.CharField(max_length=64, verbose_name='拼音')
    level = models.PositiveSmallIntegerField(choices=Level.choices, verbose_name='级别')
    strokes = models.PositiveSmallIntegerField(default=1, verbose_name='笔画数')
    radical = models.CharField(max_length=8, blank=True, verbose_name='部首')
    image_url = models.URLField(blank=True, verbose_name='示意图片URL')
    audio_url = models.URLField(blank=True, verbose_name='标准读音URL')
    stroke_animation_url = models.URLField(blank=True, verbose_name='笔顺动画URL')
    example_words = models.JSONField(default=list, verbose_name='组词')
    example_sentence = models.TextField(blank=True, verbose_name='示例句子')
    is_custom = models.BooleanField(default=False, verbose_name='是否自定义')
    created_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='custom_hanzi', verbose_name='创建者'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'hanzi_library'
        verbose_name = '汉字库'
        verbose_name_plural = verbose_name
        ordering = ['level', 'strokes']

    def __str__(self):
        return f'{self.character} ({self.pinyin})'


class CustomContent(models.Model):
    """家长自定义的学习内容"""
    parent = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='custom_contents')
    character = models.CharField(max_length=1, verbose_name='汉字')
    image_url = models.URLField(blank=True, verbose_name='自定义图片URL')
    audio_url = models.URLField(blank=True, verbose_name='自定义读音URL')
    note = models.TextField(blank=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'custom_content'
        verbose_name = '自定义内容'
        verbose_name_plural = verbose_name
        unique_together = ['parent', 'character']
