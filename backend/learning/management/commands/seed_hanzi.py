"""
Seed 数据管理命令:
  python manage.py seed_hanzi      - 导入幼儿园和小学常用汉字
  python manage.py seed_badges     - 导入徽章数据
  python manage.py seed_demo       - 创建演示用户和数据
"""
from django.core.management.base import BaseCommand
from hanzi_library.models import HanziLibrary

# 幼儿园常用300字（示例选取部分核心字）
KINDERGARTEN_CHARS = [
    ("一", "yī", 1, 1), ("二", "èr", 1, 2), ("三", "sān", 1, 3),
    ("大", "dà", 1, 3), ("小", "xiǎo", 1, 3), ("人", "rén", 1, 2),
    ("口", "kǒu", 1, 3), ("手", "shǒu", 1, 4), ("山", "shān", 1, 3),
    ("水", "shuǐ", 1, 4), ("火", "huǒ", 1, 4), ("日", "rì", 1, 4),
    ("月", "yuè", 1, 4), ("天", "tiān", 1, 4), ("花", "huā", 1, 7),
    ("草", "cǎo", 1, 9), ("树", "shù", 1, 9), ("鸟", "niǎo", 1, 5),
    ("鱼", "yú", 1, 8), ("虫", "chóng", 1, 6), ("牛", "niú", 1, 4),
    ("马", "mǎ", 1, 3), ("羊", "yáng", 1, 6), ("猫", "māo", 1, 11),
    ("狗", "gǒu", 1, 8), ("上", "shàng", 1, 3), ("下", "xià", 1, 3),
    ("左", "zuǒ", 1, 5), ("右", "yòu", 1, 5), ("中", "zhōng", 1, 4),
    ("多", "duō", 1, 6), ("少", "shǎo", 1, 4), ("太", "tài", 1, 4),
    ("白", "bái", 1, 5), ("好", "hǎo", 1, 6), ("子", "zǐ", 1, 3),
    ("女", "nǚ", 1, 3), ("儿", "ér", 1, 2), ("不", "bù", 1, 4),
    ("开", "kāi", 1, 4), ("心", "xīn", 1, 4), ("田", "tián", 1, 5),
    ("石", "shí", 1, 5), ("木", "mù", 1, 4), ("禾", "hé", 1, 5),
    ("米", "mǐ", 1, 6), ("瓜", "guā", 1, 5), ("果", "guǒ", 1, 8),
    ("云", "yún", 1, 4), ("风", "fēng", 1, 4), ("雨", "yǔ", 1, 8),
]

# 小学1-2年级部分字
PRIMARY_CHARS = [
    ("春", "chūn", 2, 9), ("夏", "xià", 2, 10), ("秋", "qiū", 2, 9),
    ("冬", "dōng", 2, 5), ("学", "xué", 2, 8), ("校", "xiào", 2, 10),
    ("读", "dú", 2, 10), ("写", "xiě", 2, 5), ("字", "zì", 2, 6),
    ("书", "shū", 2, 4), ("画", "huà", 2, 8), ("歌", "gē", 2, 14),
    ("跑", "pǎo", 2, 12), ("跳", "tiào", 2, 13), ("飞", "fēi", 2, 3),
    ("看", "kàn", 2, 9), ("听", "tīng", 2, 7), ("说", "shuō", 2, 9),
    ("吃", "chī", 2, 6), ("家", "jiā", 2, 10), ("爱", "ài", 2, 10),
    ("国", "guó", 2, 8), ("河", "hé", 2, 8), ("海", "hǎi", 2, 10),
    ("空", "kōng", 2, 8), ("星", "xīng", 2, 9), ("明", "míng", 2, 8),
    ("亮", "liàng", 2, 9), ("高", "gāo", 2, 10), ("长", "cháng", 2, 4),
    ("红", "hóng", 2, 6), ("绿", "lǜ", 2, 11), ("黄", "huáng", 2, 11),
    ("金", "jīn", 2, 8), ("年", "nián", 2, 6), ("前", "qián", 2, 9),
    ("后", "hòu", 2, 6), ("里", "lǐ", 2, 7), ("外", "wài", 2, 5),
    ("东", "dōng", 2, 5), ("西", "xī", 2, 6), ("南", "nán", 2, 9),
    ("北", "běi", 2, 5), ("早", "zǎo", 2, 6), ("晚", "wǎn", 2, 11),
    ("爸", "bà", 2, 8), ("妈", "mā", 2, 6), ("哥", "gē", 2, 10),
    ("弟", "dì", 2, 7), ("妹", "mèi", 2, 8), ("爷", "yé", 2, 6),
]

# 示例词语和句子
EXAMPLE_DATA = {
    "山": (["大山", "上山", "山峰"], "远处有一座高高的山。"),
    "水": (["河水", "水果", "水杯"], "我们要多喝水。"),
    "花": (["花朵", "花园", "开花"], "春天来了，花儿开了。"),
    "日": (["日子", "日出", "生日"], "今天是我的生日。"),
    "学": (["学习", "学校", "同学"], "我每天去学校学习。"),
    "家": (["家庭", "回家", "大家"], "我有一个幸福的家。"),
    "天": (["天空", "今天", "天气"], "今天的天气真好。"),
    "大": (["大人", "大小", "大家"], "大象是很大的动物。"),
    "小": (["小孩", "小鸟", "小心"], "小鸟在树上唱歌。"),
    "好": (["好人", "你好", "美好"], "你好，很高兴见到你。"),
}


class Command(BaseCommand):
    help = '导入汉字库种子数据'

    def handle(self, *args, **options):
        self._import_chars(KINDERGARTEN_CHARS, 1)
        self._import_chars(PRIMARY_CHARS, 2)
        self._import_chars(PRIMARY_CHARS, 3)  # 二年级也用这批字（作为扩展）

        # 更新示例数据
        for char, (words, sentence) in EXAMPLE_DATA.items():
            HanziLibrary.objects.filter(character=char).update(
                example_words=words,
                example_sentence=sentence,
            )

        self.stdout.write(self.style.SUCCESS(
            f'成功导入数据: 幼儿园{HanziLibrary.objects.filter(level=1).count()}字, '
            f'小学{HanziLibrary.objects.filter(level__gte=2).count()}字'
        ))

    def _import_chars(self, char_list, level):
        for char, pinyin, _, strokes in char_list:
            HanziLibrary.objects.get_or_create(
                character=char,
                defaults={
                    'pinyin': pinyin,
                    'level': level,
                    'strokes': strokes,
                }
            )
