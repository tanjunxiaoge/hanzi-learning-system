from django.db import models


class RewardBadge(models.Model):
    """徽章定义"""
    name = models.CharField(max_length=64, unique=True, verbose_name='徽章名称')
    description = models.TextField(blank=True, verbose_name='描述')
    icon_url = models.URLField(blank=True, verbose_name='图标URL')
    required_points = models.PositiveIntegerField(default=0, verbose_name='所需积分')
    badge_type = models.CharField(max_length=32, default='general', verbose_name='类型')

    class Meta:
        db_table = 'reward_badges'
        verbose_name = '徽章'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name


class ChildReward(models.Model):
    """孩子获得的积分和徽章"""
    child = models.OneToOneField(
        'accounts.User', on_delete=models.CASCADE, related_name='reward_profile'
    )
    total_points = models.PositiveIntegerField(default=0, verbose_name='总积分')
    current_points = models.PositiveIntegerField(default=0, verbose_name='当前积分')
    badges = models.ManyToManyField(RewardBadge, blank=True, related_name='owners')
    consecutive_days = models.PositiveSmallIntegerField(default=0, verbose_name='连续签到天数')
    last_checkin_date = models.DateField(null=True, blank=True, verbose_name='最后签到日期')

    class Meta:
        db_table = 'child_rewards'
        verbose_name = '孩子奖励'
        verbose_name_plural = verbose_name


class PointRecord(models.Model):
    """积分记录"""
    child = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='point_records')
    points = models.IntegerField(verbose_name='积分变动')
    reason = models.CharField(max_length=128, verbose_name='原因')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'point_records'
        verbose_name = '积分记录'
        verbose_name_plural = verbose_name
