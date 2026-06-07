"""
八字计算引擎 — 根据公历出生日期推算四柱八字
纯 Python 实现，无外部依赖
"""

from datetime import datetime, timedelta

# 十天干
TIAN_GAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]

# 十二地支
DI_ZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

# 生肖
SHENG_XIAO = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]

# 五行
WU_XING_MAP = {
    "甲": "木", "乙": "木",
    "丙": "火", "丁": "火",
    "戊": "土", "己": "土",
    "庚": "金", "辛": "金",
    "壬": "水", "癸": "水",
}

# 地支藏干
DI_ZHI_CANG_GAN = {
    "子": ["癸"],
    "丑": ["己", "癸", "辛"],
    "寅": ["甲", "丙", "戊"],
    "卯": ["乙"],
    "辰": ["戊", "乙", "癸"],
    "巳": ["丙", "庚", "戊"],
    "午": ["丁", "己"],
    "未": ["己", "丁", "乙"],
    "申": ["庚", "壬", "戊"],
    "酉": ["辛"],
    "戌": ["戊", "辛", "丁"],
    "亥": ["壬", "甲"],
}

# 十神名称
SHI_SHEN = {
    # key: (日干五行, 他干五行, 阴阳关系)
    # 阴阳: same=True 同阴阳, same=False 异阴阳
    # 五行关系: same 比劫, generate 生, generated 被生, overcome 克, overcome_by 被克
    ("same", True): "比肩",
    ("same", False): "劫财",
    ("generate", True): "食神",
    ("generate", False): "伤官",
    ("generated", True): "偏印",
    ("generated", False): "正印",
    ("overcome", True): "偏财",
    ("overcome", False): "正财",
    ("overcome_by", True): "七杀",
    ("overcome_by", False): "正官",
}


def _relationship(wu_xing_self, wu_xing_other):
    """判断五行生克关系"""
    order = ["木", "火", "土", "金", "水"]
    idx_self = order.index(wu_xing_self)
    idx_other = order.index(wu_xing_other)

    if wu_xing_self == wu_xing_other:
        return "same"
    # 我生者 (隔1位)
    if (idx_self + 1) % 5 == idx_other:
        return "generate"
    # 生我者 (隔1位反过来)
    if (idx_other + 1) % 5 == idx_self:
        return "generated"
    # 我克者 (隔2位)
    if (idx_self + 2) % 5 == idx_other:
        return "overcome"
    # 克我者 (隔2位反过来)
    return "overcome_by"


# ========== 二十四节气（近似日期，用于月柱计算） ==========
# 每个节气的大致公历日期（平年）
JIE_QI = [
    ("立春", 2, 4), ("雨水", 2, 19),
    ("惊蛰", 3, 6), ("春分", 3, 21),
    ("清明", 4, 5), ("谷雨", 4, 20),
    ("立夏", 5, 6), ("小满", 5, 21),
    ("芒种", 6, 6), ("夏至", 6, 21),
    ("小暑", 7, 7), ("大暑", 7, 23),
    ("立秋", 8, 7), ("处暑", 8, 23),
    ("白露", 9, 8), ("秋分", 9, 23),
    ("寒露", 10, 8), ("霜降", 10, 23),
    ("立冬", 11, 7), ("小雪", 11, 22),
    ("大雪", 12, 7), ("冬至", 12, 22),
    ("小寒", 1, 6), ("大寒", 1, 20),
]


def _get_month_branch(date: datetime) -> int:
    """根据日期获取月支索引（寅=0）"""
    month = date.month
    day = date.day

    # 节气分界点（月支从寅开始，立春为寅月=0）
    # 每个月的节气日期近似
    boundaries = [
        (2, 4),   # 寅月 立春
        (3, 6),   # 卯月 惊蛰
        (4, 5),   # 辰月 清明
        (5, 6),   # 巳月 立夏
        (6, 6),   # 午月 芒种
        (7, 7),   # 未月 小暑
        (8, 7),   # 申月 立秋
        (9, 8),   # 酉月 白露
        (10, 8),  # 戌月 寒露
        (11, 7),  # 亥月 立冬
        (12, 7),  # 子月 大雪
        (1, 6),   # 丑月 小寒
    ]

    for i, (bm, bd) in enumerate(boundaries):
        if month == bm and day >= bd:
            return i
        if month > bm or (month == 1 and bm == 1):
            continue

    # 默认返回当前月
    return (month + 10) % 12 if month <= 2 else (month - 3)


def calc_bazi(birth_date: datetime) -> dict:
    """
    计算四柱八字

    参数:
        birth_date: 公历出生日期时间

    返回:
        {
            "year": {"stem": "甲", "branch": "子", "ganzhi": "甲子"},
            "month": {...},
            "day": {...},
            "hour": {...},
            "shengxiao": "鼠",
            "day_master_wuxing": "木",
            "shishen": {...},
        }
    """
    year = birth_date.year
    month = birth_date.month
    day = birth_date.day
    hour = birth_date.hour

    # ── 年柱 ──
    # 年干: (year - 4) % 10
    year_stem_idx = (year - 4) % 10
    year_branch_idx = (year - 4) % 12
    year_stem = TIAN_GAN[year_stem_idx]
    year_branch = DI_ZHI[year_branch_idx]

    # ── 月柱 ──
    month_branch_idx = _get_month_birth(birth_date)
    # 月干: 根据年干推算（五虎遁）
    # 甲己之年丙作首 (年干0,5 → 月干从丙(2)开始)
    month_stem_base = (year_stem_idx % 5) * 2 + 2
    month_stem_idx = (month_stem_base + month_branch_idx) % 10
    month_stem = TIAN_GAN[month_stem_idx]
    month_branch = DI_ZHI[(month_branch_idx + 2) % 12]  # +2因为寅=地支index2

    # ── 日柱 ──
    # 以 1900-01-01 = 甲戌日 为基准
    base_date = datetime(1900, 1, 1)
    base_day_stem = 0   # 甲
    base_day_branch = 10  # 戌

    days_diff = (birth_date.date() - base_date.date()).days
    day_stem_idx = (base_day_stem + days_diff) % 10
    day_branch_idx = (base_day_branch + days_diff) % 12
    day_stem = TIAN_GAN[day_stem_idx]
    day_branch = DI_ZHI[day_branch_idx]

    # ── 时柱 ──
    # 时辰: 23-1子时, 1-3丑时, ...
    hour_branch_idx = ((hour + 1) // 2) % 12
    # 时干: 根据日干推算（五鼠遁）
    # 甲己还加甲 (日干0,5 → 时干从甲(0)开始)
    hour_stem_base = (day_stem_idx % 5) * 2
    hour_stem_idx = (hour_stem_base + hour_branch_idx) % 10
    hour_stem = TIAN_GAN[hour_stem_idx]
    hour_branch = DI_ZHI[hour_branch_idx]

    # ── 生肖 ──
    shengxiao = SHENG_XIAO[year_branch_idx]

    # ── 日主五行 ──
    day_wuxing = WU_XING_MAP[day_stem]

    # ── 十神 ──
    def get_shishen(stem):
        """计算某天干相对于日干的十神"""
        wu_self = day_wuxing
        wu_other = WU_XING_MAP[stem]
        rel = _relationship(wu_self, wu_other)
        same_yin_yang = (day_stem_idx % 2) == (TIAN_GAN.index(stem) % 2)
        return SHI_SHEN.get((rel, same_yin_yang), "?")

    shishen = {
        "年干": get_shishen(year_stem),
        "月干": get_shishen(month_stem),
        "日干": "日主",
        "时干": get_shishen(hour_stem),
    }

    # ── 空亡 ──
    def get_kongwang(branch_idx):
        """计算空亡地支"""
        # 旬空: 每10天一旬，空亡是每旬中缺少的两个地支
        xun_idx = branch_idx // 10 * 10
        kong1 = (xun_idx + 10) % 12
        kong2 = (xun_idx + 11) % 12
        return DI_ZHI[kong1], DI_ZHI[kong2]

    # ── 纳音 ──
    NA_YIN = [
        # 甲子, 乙丑 → 海中金
        "海中金", "炉中火", "大林木", "路旁土", "剑锋金", "山头火",
        "涧下水", "城头土", "白蜡金", "杨柳木", "泉中水", "屋上土",
        "霹雳火", "松柏木", "流年水", "砂中金", "山下火", "平地木",
        "壁上土", "金箔金", "覆灯火", "天河水", "大驿土", "钗钏金",
        "桑柘木", "柘榴木", "大海水", "石榴木", "大海水",
    ]
    nayin_idx = (year_stem_idx // 2) * 2 + year_branch_idx // 2
    nayin = NA_YIN[nayin_idx % len(NA_YIN)] if nayin_idx < len(NA_YIN) else "未知"

    return {
        "公历": birth_date.strftime("%Y年%m月%d日 %H时"),
        "八字": {
            "年柱": f"{year_stem}{year_branch}",
            "月柱": f"{month_stem}{month_branch}",
            "日柱": f"{day_stem}{day_branch}",
            "时柱": f"{hour_stem}{hour_branch}",
        },
        "天干": [year_stem, month_stem, day_stem, hour_stem],
        "地支": [year_branch, month_branch, day_branch, hour_branch],
        "日主": day_stem,
        "日主五行": day_wuxing,
        "生肖": shengxiao,
        "十神": shishen,
        "纳音": nayin,
        "藏干": {
            f"{year_stem}{year_branch}": DI_ZHI_CANG_GAN[year_branch],
            f"{month_stem}{month_branch}": DI_ZHI_CANG_GAN[month_branch],
            f"{day_stem}{day_branch}": DI_ZHI_CANG_GAN[day_branch],
            f"{hour_stem}{hour_branch}": DI_ZHI_CANG_GAN[hour_branch],
        },
    }


def _get_month_birth(date: datetime) -> int:
    """返回月支索引（从寅=0开始），基于节气"""
    m, d = date.month, date.day
    # 节气分界 (月份, 日期) → 进入该月
    if (m == 2 and d >= 4) or (m > 2 and (m != 1)):
        # 往后推
        boundaries = [(2,4),(3,6),(4,5),(5,6),(6,6),(7,7),(8,7),(9,8),(10,8),(11,7),(12,7),(1,6)]
        for i, (bm, bd) in enumerate(boundaries):
            if m == bm and d >= bd:
                return i
        # 还没到第一个节气
        return 11  # 丑月
    else:
        return 11  # 丑月（1月1日~立春前）


if __name__ == "__main__":
    # 测试
    import json
    dt = datetime(1990, 5, 15, 10, 0)
    result = calc_bazi(dt)
    print(json.dumps(result, ensure_ascii=False, indent=2))
