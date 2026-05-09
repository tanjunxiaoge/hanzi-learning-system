from django.db import models


class TestRecord(models.Model):
    class TestType(models.TextChoices):
        LISTEN = 'listen', '听音选字'
        PICTURE = 'picture', '看图选字'
        SPELL = 'spell', '拼字游戏'
        FILL_BLANK = 'fill_blank', '填空测验'

    child = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='test_records')
    test_type = models.CharField(max_length=16, choices=TestType.choices, verbose_name='测试类型')
    total_questions = models.PositiveSmallIntegerField(default=0, verbose_name='题目总数')
    correct_count = models.PositiveSmallIntegerField(default=0, verbose_name='正确数')
    total_score = models.PositiveSmallIntegerField(default=0, verbose_name='总分(百分比)')
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'test_records'
        verbose_name = '测试记录'
        verbose_name_plural = verbose_name
        ordering = ['-started_at']

    @property
    def accuracy(self):
        if self.total_questions == 0:
            return 0
        return round(self.correct_count / self.total_questions * 100)


class TestDetail(models.Model):
    test = models.ForeignKey(TestRecord, on_delete=models.CASCADE, related_name='details')
    hanzi = models.ForeignKey('hanzi_library.HanziLibrary', on_delete=models.CASCADE)
    question_type = models.CharField(max_length=16, verbose_name='题目类型')
    correct_answer = models.CharField(max_length=64, verbose_name='正确答案')
    user_answer = models.CharField(max_length=64, blank=True, verbose_name='用户答案')
    is_correct = models.BooleanField(default=False, verbose_name='是否答对')
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'test_details'
        verbose_name = '测试详情'
        verbose_name_plural = verbose_name
