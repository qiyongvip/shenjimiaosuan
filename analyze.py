"""
AI 命理分析模块
使用 Ollama 对八字进行专业解读
"""

import subprocess
import json
from bazi_engine import calc_bazi, WU_XING_MAP
from datetime import datetime


def call_ollama(prompt: str, model: str = "qwen3:8b") -> str:
    """调用 Ollama 生成解读"""
    result = subprocess.run(
        ["ollama", "run", model],
        input=prompt,
        capture_output=True,
        text=True,
        timeout=180,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Ollama 调用失败: {result.stderr}")

    text = result.stdout.strip()
    # 过滤思考过程
    if "Thinking..." in text and "done thinking." in text:
        end_idx = text.rfind("done thinking.")
        text = text[end_idx + len("done thinking."):].strip()
    return text


def analyze_bazi(birth_date: datetime, gender: str = "男") -> str:
    """
    对八字进行 AI 命理分析

    参数:
        birth_date: 出生日期时间
        gender: 性别 男/女

    返回:
        AI 解读文本
    """
    bazi = calc_bazi(birth_date)

    # 格式化为提示词
    prompt = f"""你是一位精通中国传统命理学的大师，擅长四柱八字、五行生克、十神分析。

请为以下命盘做一次详细的八字分析：

【基本信息】
性别：{gender}
公历生日：{bazi['公历']}
生肖：{bazi['生肖']}

【四柱八字】
年柱：{bazi['八字']['年柱']}（{bazi['天干'][0]}{bazi['地支'][0]}）
月柱：{bazi['八字']['月柱']}（{bazi['天干'][1]}{bazi['地支'][1]}）
日柱：{bazi['八字']['日柱']}（{bazi['天干'][2]}{bazi['地支'][2]}）
时柱：{bazi['八字']['时柱']}（{bazi['天干'][3]}{bazi['地支'][3]}）

日主：{bazi['日主']}（{bazi['日主五行']}命）
纳音：{bazi['纳音']}

【十神】
年干：{bazi['十神']['年干']}
月干：{bazi['十神']['月干']}
日干：日主
时干：{bazi['十神']['时干']}

【地支藏干】
{json.dumps(bazi['藏干'], ensure_ascii=False, indent=2)}

请按以下结构分析：

## 一、日主强弱
分析{bazi['日主']}{bazi['日主五行']}命在四柱中的旺衰，判断身强还是身弱。

## 二、五行格局
分析八字中五行分布（{' '.join(bazi['天干'])} {' '.join(bazi['地支'])}），是否平衡，缺什么、多什么。

## 三、十神解读
重点解读十神分布的含义，以及与日主的关系。

## 四、性格特点
根据日主五行和十神，推演命主的性格特征。

## 五、大运趋势
简要说明当前所处的大运阶段和人生趋势。

## 六、事业财运
结合十神和五行，分析事业方向和财运特点。

## 七、感情婚姻
分析夫妻宫（日支）和配偶星。

## 八、健康提示
从五行角度提示需要注意的身体方面。

要求：专业但不玄乎，朴实中肯。总字数控制在800字以内。"""

    return call_ollama(prompt)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("用法: python3 analyze.py YYYY-MM-DD HH:MM [性别]")
        print("示例: python3 analyze.py 1990-05-15 10:00 男")
        sys.exit(1)

    date_str = sys.argv[1]
    time_str = sys.argv[2] if len(sys.argv) > 2 else "12:00"
    gender = sys.argv[3] if len(sys.argv) > 3 else "男"

    dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
    print(f"🪷 分析命盘: {date_str} {time_str} {gender}")
    print("=" * 50)

    try:
        result = analyze_bazi(dt, gender)
        print(result)
    except Exception as e:
        print(f"❌ 分析失败: {e}")
