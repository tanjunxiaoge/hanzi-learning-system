"""
简化版 SM-2 间隔重复算法实现。

基于 SuperMemo SM-2 算法:
- 新字学习后间隔: 1天, 2天, 4天, 7天, 15天, 30天...
- 根据测试得分调整 ease_factor 和间隔
- 答错时重置间隔为1天
"""
from datetime import datetime, timedelta
from django.utils import timezone


def calculate_next_review(record, quality: int):
    """
    根据 SM-2 算法计算下次复习时间和更新参数。

    quality: 0-5 评分
      5 = 完美回答(快速且正确)
      4 = 正确但犹豫
      3 = 正确但有困难
      2 = 错误,但看到答案后能想起
      1 = 错误,看到答案后仍觉陌生
      0 = 完全忘记
    """
    if quality >= 3:
        if record.consecutive_correct == 0:
            interval = 1
        elif record.consecutive_correct == 1:
            interval = 2
        elif record.consecutive_correct == 2:
            interval = 4
        else:
            interval = int(record.last_review_interval * record.ease_factor)

        record.consecutive_correct += 1
    else:
        record.consecutive_correct = 0
        interval = 1

    # 更新 ease_factor (SM-2 公式)
    ef = record.ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    record.ease_factor = max(1.3, ef)

    # 确保最小间隔为1天
    interval = max(1, interval)
    record.last_review_interval = interval
    record.next_review_at = timezone.now() + timedelta(days=interval)

    return record


def update_mastery_score(record, is_correct: bool, quality: int = 0):
    """
    根据答题结果更新掌握度分数。

    - 正确: mastery_score 增加 (quality * 3), 最高100
    - 错误: mastery_score 减少 (10 + wrong_count * 2), 最低0
    """
    if is_correct:
        gain = quality * 3 if quality >= 3 else 5
        record.mastery_score = min(100, record.mastery_score + gain)
    else:
        record.wrong_count += 1
        penalty = 10 + record.wrong_count * 2
        record.mastery_score = max(0, record.mastery_score - penalty)

    record.study_count += 1
    record.last_tested_at = timezone.now()

    # 自动更新状态
    if record.mastery_score >= 85:
        record.status = 'mastered'
    elif record.mastery_score < 60:
        record.status = 'review'
    else:
        record.status = 'learning'

    calculate_next_review(record, quality)
    return record


def get_due_reviews(child_id, limit=5):
    """获取到期待复习的字"""
    from .models import LearningRecord

    now = timezone.now()
    return LearningRecord.objects.filter(
        child_id=child_id,
        status__in=['learning', 'review'],
        next_review_at__lte=now,
    ).order_by('next_review_at')[:limit]


def get_new_chars_for_child(child, limit=5):
    """为孩子推荐新字(尚未学习过的字)"""
    from .models import LearningRecord
    from hanzi_library.models import HanziLibrary

    learned_ids = LearningRecord.objects.filter(
        child=child
    ).values_list('hanzi_id', flat=True)

    # 根据年龄确定级别
    if child.age and child.age <= 5:
        level = 1  # 幼儿园
    elif child.age and child.age <= 7:
        level = 2  # 一年级
    else:
        level = 3  # 二年级

    return HanziLibrary.objects.filter(
        level__lte=level
    ).exclude(
        id__in=learned_ids
    ).order_by('?')[:limit]
